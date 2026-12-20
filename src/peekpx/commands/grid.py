from __future__ import annotations

from dataclasses import dataclass

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, load_image
from peekpx.core.outputs import LOSSLESS_FORMATS, prepare_output, save_image
from peekpx.core.regions import Region, place_region
from peekpx.render.colours import AUTO, line_and_outline, parse_colour
from peekpx.render.grid_overlay import draw_grid
from peekpx.tiling.grid_layout import choose_step, grid_lines, validate_step

LABEL_STYLES = ("edges", "none")


@dataclass(frozen=True)
class GridOptions:
    image: str
    out: str
    step: int | None = None
    region: Region | None = None
    labels: str = "edges"
    colour: str = AUTO
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def run(options: GridOptions) -> CommandOutcome:
    if options.labels not in LABEL_STYLES:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, f"--labels must be edges or none, got {options.labels!r}"
        )
    if options.step is not None:
        validate_step(options.step)
    chosen_colour = parse_colour(options.colour)
    target = prepare_output(options.out, LOSSLESS_FORMATS, options.force)
    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=options.memory_budget,
        memory_copies=3,
    )
    whole = Region(0, 0, loaded.width, loaded.height)
    region = (
        whole
        if options.region is None
        else place_region(options.region, loaded.width, loaded.height, clip=False)
    )
    step = options.step or choose_step(region.width, region.height)
    x_lines, y_lines = grid_lines(region, step)
    crop = loaded.image if region == whole else loaded.image.crop(region.box())
    line_colour, outline_colour = line_and_outline(crop, chosen_colour)
    drawn = draw_grid(
        crop,
        region,
        x_lines,
        y_lines,
        scale=1,
        line_colour=line_colour,
        outline_colour=outline_colour,
        labels=options.labels == "edges",
    )
    saved = save_image(drawn, target)
    result = {
        "source": loaded.reference(),
        "region": region.to_json(),
        "step": step,
        "x_lines": x_lines,
        "y_lines": y_lines,
        "output": saved.output,
    }
    return CommandOutcome(result, list(loaded.warnings))
