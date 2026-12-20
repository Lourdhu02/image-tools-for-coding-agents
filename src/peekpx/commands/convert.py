from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from PIL import Image

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, LoadedImage, load_image
from peekpx.core.outputs import (
    ALL_OUTPUT_FORMATS,
    alpha_dropped_warning,
    prepare_output,
    save_image,
)
from peekpx.tiling.fit_profiles import (
    check_fit,
    exceeds_fit_warnings,
    get_profile,
    scaled_to_long_side,
)

DEFAULT_QUALITY = 90


@dataclass(frozen=True)
class ConvertOptions:
    image: str
    out: str
    quality: int = DEFAULT_QUALITY
    lossless: bool | None = None
    max_edge: int | None = None
    fit: str | None = None
    keep_metadata: bool = False
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def target_size(width: int, height: int, options: ConvertOptions) -> tuple[int, int]:
    size = (width, height)
    if options.max_edge is not None and max(size) > options.max_edge:
        size = scaled_to_long_side(width, height, options.max_edge)
    if options.fit is not None:
        check = check_fit(get_profile(options.fit), width, height)
        if check.resized_width < size[0]:
            size = (check.resized_width, check.resized_height)
    return size


def kept_metadata(loaded: LoadedImage) -> dict[str, Any]:
    exif = loaded.image.info.get("exif")
    if not exif and len(loaded.header.exif) > 0:
        exif = loaded.header.exif.tobytes()
    return {"exif": exif, "icc_profile": loaded.header.info.get("icc_profile")}


def validate(options: ConvertOptions, output_format: str) -> None:
    if not 1 <= options.quality <= 100:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, f"--quality must be from 1 to 100, got {options.quality}"
        )
    if options.max_edge is not None and options.max_edge < 1:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, f"--max-edge must be at least 1, got {options.max_edge}"
        )
    if options.lossless is True and output_format == "JPEG":
        raise PeekpxError(ErrorCode.USAGE_ERROR, "JPEG output cannot be lossless")
    if options.lossless is False and output_format == "PNG":
        raise PeekpxError(ErrorCode.USAGE_ERROR, "PNG output is always lossless")


def run(options: ConvertOptions) -> CommandOutcome:
    profile = get_profile(options.fit) if options.fit is not None else None
    target = prepare_output(options.out, ALL_OUTPUT_FORMATS, options.force)
    validate(options, target.format)
    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=options.memory_budget,
    )
    metadata = kept_metadata(loaded) if options.keep_metadata else None
    width, height = target_size(loaded.width, loaded.height, options)
    resized = (width, height) != (loaded.width, loaded.height)
    image = (
        loaded.image.resize((width, height), Image.Resampling.LANCZOS, reducing_gap=3.0)
        if resized
        else loaded.image
    )
    saved = save_image(
        image,
        target,
        quality=options.quality,
        lossless=options.lossless is not False,
        metadata=metadata,
    )
    warnings = list(loaded.warnings)
    if saved.alpha_dropped:
        warnings.append(alpha_dropped_warning(options.out))
    source = loaded.reference()
    source["file_bytes"] = loaded.header.file_bytes
    result: dict[str, Any] = {
        "source": source,
        "output": saved.output,
        "resized": resized,
        "metadata_stripped": not options.keep_metadata,
    }
    if profile is not None:
        check = check_fit(
            profile, saved.output["width"], saved.output["height"], saved.output["bytes"]
        )
        result["fit"] = check.to_json()
        warnings.extend(exceeds_fit_warnings(check, "the converted image"))
    return CommandOutcome(result, warnings)
