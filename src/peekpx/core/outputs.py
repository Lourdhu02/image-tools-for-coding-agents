from __future__ import annotations

import contextlib
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from peekpx.core.errors import CommandWarning, ErrorCode, PeekpxError, WarningCode

FORMATS_BY_SUFFIX = {".png": "PNG", ".webp": "WEBP", ".jpg": "JPEG", ".jpeg": "JPEG"}
SUFFIX_BY_FORMAT = {"PNG": "png", "WEBP": "webp", "JPEG": "jpg"}
FORMAT_DIMENSION_LIMITS = {"PNG": 2**31 - 1, "WEBP": 16_383, "JPEG": 65_535}
LOSSLESS_FORMATS = ("PNG", "WEBP")
ALL_OUTPUT_FORMATS = ("PNG", "WEBP", "JPEG")
PNG_MODES = frozenset({"1", "L", "LA", "RGB", "RGBA", "I;16"})
JPEG_BACKGROUND = (255, 255, 255)


@dataclass(frozen=True)
class OutputTarget:
    path: Path
    format: str


@dataclass(frozen=True)
class SavedImage:
    output: dict[str, Any]
    alpha_dropped: bool


def describe_suffixes(allowed_formats: tuple[str, ...]) -> str:
    suffixes = [suffix for suffix, name in FORMATS_BY_SUFFIX.items() if name in allowed_formats]
    return ", ".join(suffixes)


def output_format_for(path_text: str, allowed_formats: tuple[str, ...]) -> str:
    suffix = Path(path_text).suffix.lower()
    name = FORMATS_BY_SUFFIX.get(suffix)
    if name is None or name not in allowed_formats:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"output file must end in one of {describe_suffixes(allowed_formats)}: {path_text}",
        )
    return name


def check_target_free(path: Path, force: bool) -> None:
    if path.is_dir():
        raise PeekpxError(
            ErrorCode.OUTPUT_NOT_WRITABLE, f"output is a directory: {path}", {"path": str(path)}
        )
    if path.exists() and not force:
        raise PeekpxError(
            ErrorCode.OUTPUT_EXISTS,
            f"output exists: {path}; pass --force to overwrite it",
            {"path": str(path)},
        )


def prepare_output(path_text: str, allowed_formats: tuple[str, ...], force: bool) -> OutputTarget:
    if not path_text:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "output path is empty")
    output_format = output_format_for(path_text, allowed_formats)
    absolute = Path(os.path.abspath(path_text))
    check_target_free(absolute, force)
    if not absolute.parent.is_dir():
        raise PeekpxError(
            ErrorCode.OUTPUT_NOT_WRITABLE,
            f"output directory does not exist: {absolute.parent}",
            {"path": str(absolute)},
        )
    return OutputTarget(absolute, output_format)


def prepare_output_directory(directory_text: str) -> Path:
    if not directory_text:
        raise PeekpxError(ErrorCode.USAGE_ERROR, "output directory is empty")
    directory = Path(os.path.abspath(directory_text))
    if directory.exists() and not directory.is_dir():
        raise PeekpxError(
            ErrorCode.OUTPUT_NOT_WRITABLE,
            f"output directory is a file: {directory}",
            {"path": str(directory)},
        )
    try:
        directory.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise PeekpxError(
            ErrorCode.OUTPUT_NOT_WRITABLE,
            f"cannot create output directory {directory}: {error.strerror or error}",
            {"path": str(directory)},
        ) from None
    return directory


def target_in_directory(
    directory: Path, name: str, output_format: str, force: bool
) -> OutputTarget:
    candidate = directory / name
    real_directory = os.path.realpath(directory)
    real_parent = os.path.dirname(os.path.realpath(candidate))
    if os.path.normcase(real_parent) != os.path.normcase(real_directory):
        raise PeekpxError(
            ErrorCode.PATH_ESCAPE,
            f"generated name {name!r} would leave the output directory {directory}",
            {"name": name, "directory": str(directory)},
        )
    check_target_free(candidate, force)
    return OutputTarget(candidate, output_format)


def check_format_dimensions(output_format: str, width: int, height: int) -> None:
    limit = FORMAT_DIMENSION_LIMITS[output_format]
    if width > limit or height > limit:
        raise PeekpxError(
            ErrorCode.FORMAT_DIMENSION_LIMIT,
            f"{output_format} output is limited to {limit:,} px a side; "
            f"the output would be {width} x {height}",
            {"format": output_format, "width": width, "height": height, "limit": limit},
        )


def has_alpha(image: Image.Image) -> bool:
    return "A" in image.getbands() or "transparency" in image.info


def flatten_onto_background(image: Image.Image) -> Image.Image:
    rgba = image.convert("RGBA")
    background = Image.new("RGB", rgba.size, JPEG_BACKGROUND)
    background.paste(rgba, mask=rgba.getchannel("A"))
    return background


def prepare_for_format(image: Image.Image, output_format: str) -> tuple[Image.Image, bool]:
    alpha = has_alpha(image)
    if output_format == "JPEG":
        if alpha:
            return flatten_onto_background(image), True
        if image.mode in ("L", "RGB"):
            return image, False
        return image.convert("RGB"), False
    if output_format == "PNG" and image.mode in PNG_MODES:
        return image, False
    if image.mode in ("RGB", "RGBA"):
        return image, False
    return image.convert("RGBA" if alpha else "RGB"), False


def save_options(
    output_format: str,
    quality: int,
    lossless: bool,
    metadata: dict[str, Any] | None,
) -> dict[str, Any]:
    options: dict[str, Any] = {}
    if output_format == "WEBP":
        options["lossless"] = lossless
        options["quality"] = 100 if lossless else quality
        options["exact"] = lossless
    elif output_format == "JPEG":
        options["quality"] = quality
    if metadata:
        options.update({key: value for key, value in metadata.items() if value})
    return options


def save_image(
    image: Image.Image,
    target: OutputTarget,
    *,
    quality: int = 90,
    lossless: bool = True,
    metadata: dict[str, Any] | None = None,
) -> SavedImage:
    check_format_dimensions(target.format, image.width, image.height)
    image, alpha_dropped = prepare_for_format(image, target.format)
    image.info = {}
    options = save_options(target.format, quality, lossless, metadata)
    suffix = "." + SUFFIX_BY_FORMAT[target.format]
    temporary: str | None = None
    try:
        handle, temporary = tempfile.mkstemp(
            prefix=".peekpx-", suffix=suffix, dir=target.path.parent
        )
        os.close(handle)
        image.save(temporary, format=target.format, **options)
        os.replace(temporary, target.path)
        temporary = None
    except OSError as error:
        raise PeekpxError(
            ErrorCode.OUTPUT_NOT_WRITABLE,
            f"cannot write {target.path}: {error.strerror or error}",
            {"path": str(target.path)},
        ) from None
    finally:
        if temporary is not None:
            with contextlib.suppress(OSError):
                os.remove(temporary)
    output = {
        "path": str(target.path),
        "format": target.format,
        "width": image.width,
        "height": image.height,
        "bytes": target.path.stat().st_size,
    }
    return SavedImage(output, alpha_dropped)


def alpha_dropped_warning(path: str) -> CommandWarning:
    return CommandWarning(
        WarningCode.ALPHA_DROPPED,
        f"JPEG has no transparency; transparent pixels in {path} were placed on white",
    )
