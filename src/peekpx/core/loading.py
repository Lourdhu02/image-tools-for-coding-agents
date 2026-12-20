from __future__ import annotations

import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from PIL import Image, ImageFile, ImageOps, UnidentifiedImageError, features

from peekpx.core.errors import CommandWarning, ErrorCode, PeekpxError, WarningCode
from peekpx.core.memory import default_memory_budget, estimate_decoded_bytes, require_memory

DEFAULT_MAX_PIXELS = 89_478_485
MAX_PIXELS_CEILING = 1_000_000_000
EXIF_ORIENTATION_TAG = 0x0112
ROTATED_ORIENTATIONS = frozenset({5, 6, 7, 8})

ACCEPTED_FORMATS = ("PNG", "JPEG", "MPO", "WEBP", "GIF", "TIFF", "BMP", "AVIF")
FORMAT_FEATURES = {"WEBP": "webp", "AVIF": "avif"}

FILE_SIGNATURES: tuple[tuple[int, bytes], ...] = (
    (0, b"\x89PNG\r\n\x1a\n"),
    (0, b"\xff\xd8\xff"),
    (0, b"GIF87a"),
    (0, b"GIF89a"),
    (0, b"II*\x00"),
    (0, b"MM\x00*"),
    (0, b"BM"),
    (8, b"WEBP"),
    (4, b"ftypavif"),
    (4, b"ftypavis"),
)


def readable_formats() -> tuple[str, ...]:
    Image.init()
    available: list[str] = []
    for name in ACCEPTED_FORMATS:
        feature = FORMAT_FEATURES.get(name)
        if feature is not None and not features.check(feature):
            continue
        if name in Image.OPEN:
            available.append(name)
    return tuple(available)


def writable_formats() -> tuple[str, ...]:
    Image.init()
    return tuple(name for name in readable_formats() if name in Image.SAVE)


def validate_max_pixels(max_pixels: int) -> int:
    if max_pixels < 1 or max_pixels > MAX_PIXELS_CEILING:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--max-pixels must be between 1 and {MAX_PIXELS_CEILING:,}, got {max_pixels:,}",
        )
    return max_pixels


def looks_like_accepted_format(path: Path) -> bool:
    try:
        with path.open("rb") as handle:
            head = handle.read(16)
    except OSError:
        return False
    return any(head[offset : offset + len(magic)] == magic for offset, magic in FILE_SIGNATURES)


def check_pixel_limit(width: int, height: int, max_pixels: int, frame: int) -> None:
    pixels = width * height
    if pixels > max_pixels:
        raise PeekpxError(
            ErrorCode.PIXEL_LIMIT_EXCEEDED,
            f"frame {frame} is {width} x {height} = {pixels:,} pixels, over the limit of "
            f"{max_pixels:,}; raise --max-pixels if the image is trusted",
            {
                "frame": frame,
                "width": width,
                "height": height,
                "pixels": pixels,
                "max_pixels": max_pixels,
            },
        )
    if width < 1 or height < 1:
        raise PeekpxError(
            ErrorCode.DECODE_FAILED, f"frame {frame} has an empty size of {width} x {height}"
        )


@contextmanager
def pillow_bomb_check_disabled() -> Iterator[None]:
    previous = Image.MAX_IMAGE_PIXELS
    Image.MAX_IMAGE_PIXELS = None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            yield
    finally:
        Image.MAX_IMAGE_PIXELS = previous


@dataclass
class ImageHeader:
    path: str
    format: str
    stored_width: int
    stored_height: int
    mode: str
    frames: int
    animated: bool
    file_bytes: int
    exif_orientation: int | None
    orient: bool
    info: dict[Any, Any]
    exif: Image.Exif

    @property
    def orientation_applied(self) -> bool:
        return self.orient and self.exif_orientation not in (None, 1)

    @property
    def width(self) -> int:
        if self.orientation_applied and self.exif_orientation in ROTATED_ORIENTATIONS:
            return self.stored_height
        return self.stored_width

    @property
    def height(self) -> int:
        if self.orientation_applied and self.exif_orientation in ROTATED_ORIENTATIONS:
            return self.stored_width
        return self.stored_height

    def reference(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "format": self.format,
            "width": self.width,
            "height": self.height,
            "orientation_applied": self.orientation_applied,
        }


@dataclass
class LoadedImage:
    header: ImageHeader
    image: Image.Image
    warnings: list[CommandWarning] = field(default_factory=list)

    @property
    def width(self) -> int:
        return self.image.width

    @property
    def height(self) -> int:
        return self.image.height

    def reference(self) -> dict[str, Any]:
        return self.header.reference()


def read_exif_orientation(exif: Image.Exif) -> int | None:
    value = exif.get(EXIF_ORIENTATION_TAG)
    if isinstance(value, int) and 1 <= value <= 8:
        return value
    return None


def read_exif(handle: ImageFile.ImageFile) -> Image.Exif:
    if handle.format != "PNG":
        return handle.getexif()
    exif = Image.Exif()
    data = handle.info.get("exif")
    if isinstance(data, bytes) and data:
        exif.load(data)
    return exif


def count_frames(handle: ImageFile.ImageFile) -> int:
    frames = getattr(handle, "n_frames", 1)
    return frames if isinstance(frames, int) and frames > 0 else 1


def check_every_frame(handle: ImageFile.ImageFile, frames: int, max_pixels: int) -> None:
    check_pixel_limit(handle.width, handle.height, max_pixels, 0)
    if frames == 1:
        return
    for frame in range(1, frames):
        handle.seek(frame)
        check_pixel_limit(handle.width, handle.height, max_pixels, frame)
    handle.seek(0)


@contextmanager
def open_image(path: str, max_pixels: int, orient: bool = True) -> Iterator[ImageFile.ImageFile]:
    validate_max_pixels(max_pixels)
    file_path = Path(path)
    if not file_path.exists():
        raise PeekpxError(ErrorCode.FILE_NOT_FOUND, f"file not found: {path}", {"path": path})
    if not file_path.is_file():
        raise PeekpxError(ErrorCode.FILE_NOT_FOUND, f"not a file: {path}", {"path": path})
    with pillow_bomb_check_disabled():
        try:
            handle = Image.open(file_path, formats=list(readable_formats()))
        except UnidentifiedImageError:
            if file_path.stat().st_size == 0 or looks_like_accepted_format(file_path):
                raise PeekpxError(
                    ErrorCode.DECODE_FAILED,
                    f"file is empty, truncated or malformed: {path}",
                    {"path": path},
                ) from None
            raise PeekpxError(
                ErrorCode.UNSUPPORTED_FORMAT,
                f"not an accepted image format: {path}; accepted: " + ", ".join(readable_formats()),
                {"path": path, "accepted": list(readable_formats())},
            ) from None
        except PermissionError:
            raise PeekpxError(
                ErrorCode.DECODE_FAILED, f"file cannot be read: {path}", {"path": path}
            ) from None
        except OSError as error:
            raise PeekpxError(
                ErrorCode.DECODE_FAILED, f"file cannot be read: {path}: {error}", {"path": path}
            ) from None
        try:
            yield handle
        finally:
            handle.close()


def read_header(
    handle: ImageFile.ImageFile, path: str, max_pixels: int, orient: bool
) -> ImageHeader:
    with pillow_bomb_check_disabled():
        try:
            frames = count_frames(handle)
            check_every_frame(handle, frames, max_pixels)
            exif = read_exif(handle)
        except PeekpxError:
            raise
        except MemoryError:
            raise PeekpxError(
                ErrorCode.MEMORY_LIMIT_EXCEEDED, f"ran out of memory reading {path}"
            ) from None
        except Exception as error:
            raise PeekpxError(
                ErrorCode.DECODE_FAILED,
                f"file is truncated or malformed: {path}: {error}",
                {"path": path},
            ) from None
    return ImageHeader(
        path=path,
        format=(handle.format or "UNKNOWN").upper(),
        stored_width=handle.width,
        stored_height=handle.height,
        mode=handle.mode,
        frames=frames,
        animated=bool(getattr(handle, "is_animated", False)),
        file_bytes=Path(path).stat().st_size,
        exif_orientation=read_exif_orientation(exif),
        orient=orient,
        info=dict(handle.info),
        exif=exif,
    )


def decode_first_frame(handle: ImageFile.ImageFile, header: ImageHeader) -> Image.Image:
    with pillow_bomb_check_disabled():
        try:
            handle.seek(0)
            handle.load()
            image: Image.Image = handle.copy()
        except MemoryError:
            raise PeekpxError(
                ErrorCode.MEMORY_LIMIT_EXCEEDED, f"ran out of memory decoding {header.path}"
            ) from None
        except Exception as error:
            raise PeekpxError(
                ErrorCode.DECODE_FAILED,
                f"file is truncated or malformed: {header.path}: {error}",
                {"path": header.path},
            ) from None
    if header.orientation_applied:
        image.info["exif"] = header.exif.tobytes()
        transposed = ImageOps.exif_transpose(image)
        if transposed is not None:
            image = transposed
    return image


def inspect_header(path: str, max_pixels: int, orient: bool = True) -> ImageHeader:
    with open_image(path, max_pixels, orient) as handle:
        return read_header(handle, path, max_pixels, orient)


def load_image(
    path: str,
    *,
    max_pixels: int = DEFAULT_MAX_PIXELS,
    orient: bool = True,
    memory_copies: int = 2,
    memory_budget: int | None = None,
    before_decode: Callable[[ImageHeader], None] | None = None,
) -> LoadedImage:
    budget = default_memory_budget() if memory_budget is None else memory_budget
    with open_image(path, max_pixels, orient) as handle:
        header = read_header(handle, path, max_pixels, orient)
        if before_decode is not None:
            before_decode(header)
        require_memory(
            estimate_decoded_bytes(header.stored_width, header.stored_height, memory_copies),
            budget,
            f"decoding {path}",
        )
        image = decode_first_frame(handle, header)
    loaded_warnings: list[CommandWarning] = []
    if header.frames > 1:
        loaded_warnings.append(
            CommandWarning(
                WarningCode.FIRST_FRAME_ONLY,
                f"{path} has {header.frames} frames; only the first is used",
            )
        )
    return LoadedImage(header=header, image=image, warnings=loaded_warnings)
