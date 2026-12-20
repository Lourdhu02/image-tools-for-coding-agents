from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, ImageHeader, load_image
from peekpx.core.memory import default_memory_budget, estimate_decoded_bytes, require_memory
from peekpx.core.outputs import (
    LOSSLESS_FORMATS,
    check_format_dimensions,
    prepare_output,
    save_image,
)
from peekpx.core.regions import Region, place_region
from peekpx.render.colours import line_and_outline
from peekpx.render.grid_overlay import draw_grid
from peekpx.tiling.fit_profiles import check_fit, exceeds_fit_warnings, get_profile
from peekpx.tiling.grid_layout import grid_lines, validate_step

SMALLEST_SCALE = 1
LARGEST_SCALE = 8


@dataclass(frozen=True)
class ZoomOptions:
    image: str
    region: Region
    out: str
    scale: int = 1
    clip: bool = False
    fit: str | None = None
    grid: int | None = None
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def run(options: ZoomOptions) -> CommandOutcome:
    if not SMALLEST_SCALE <= options.scale <= LARGEST_SCALE:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--scale must be an integer from {SMALLEST_SCALE} to {LARGEST_SCALE}, "
            f"got {options.scale}",
        )
    if options.grid is not None:
        validate_step(options.grid)
    profile = get_profile(options.fit) if options.fit is not None else None
    target = prepare_output(options.out, LOSSLESS_FORMATS, options.force)
    budget = default_memory_budget() if options.memory_budget is None else options.memory_budget
    placed: list[Region] = []

    def check_before_decode(header: ImageHeader) -> None:
        region = place_region(options.region, header.width, header.height, options.clip)
        output_width = region.width * options.scale
        output_height = region.height * options.scale
        check_format_dimensions(target.format, output_width, output_height)
        require_memory(
            estimate_decoded_bytes(header.stored_width, header.stored_height, 2)
            + estimate_decoded_bytes(output_width, output_height, 2),
            budget,
            "zoom",
        )
        placed.append(region)

    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=budget,
        before_decode=check_before_decode,
    )
    region = placed[0]
    crop = loaded.image.crop(region.box())
    if options.scale > 1:
        crop = crop.resize(
            (region.width * options.scale, region.height * options.scale), Image.Resampling.NEAREST
        )
    if options.grid is not None:
        x_lines, y_lines = grid_lines(region, options.grid)
        line_colour, outline_colour = line_and_outline(crop, None)
        crop = draw_grid(
            crop,
            region,
            x_lines,
            y_lines,
            scale=options.scale,
            line_colour=line_colour,
            outline_colour=outline_colour,
            labels=True,
        )
    saved = save_image(crop, target)
    warnings = list(loaded.warnings)
    result = {
        "source": loaded.reference(),
        "region": region.to_json(),
        "clipped": region != options.region,
        "scale": options.scale,
        "output": saved.output,
    }
    if profile is not None:
        check = check_fit(
            profile, saved.output["width"], saved.output["height"], saved.output["bytes"]
        )
        result["fit"] = check.to_json()
        warnings.extend(exceeds_fit_warnings(check, "the crop"))
    return CommandOutcome(result, warnings)
