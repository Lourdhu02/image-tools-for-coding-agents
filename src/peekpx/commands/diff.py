from __future__ import annotations

from dataclasses import dataclass, field

from peekpx.core.errors import (
    EXIT_DIFFERENCES_FOUND,
    CommandOutcome,
    CommandWarning,
    ErrorCode,
    PeekpxError,
    WarningCode,
)
from peekpx.core.loading import DEFAULT_MAX_PIXELS, ImageHeader, load_image
from peekpx.core.memory import default_memory_budget
from peekpx.core.outputs import LOSSLESS_FORMATS, prepare_output, save_image
from peekpx.core.regions import Region
from peekpx.diff.cells import changed_cells, group_cells
from peekpx.diff.mask import compute_difference
from peekpx.diff.regions import find_regions, select_regions
from peekpx.render.diff_image import draw_diff_image

DEFAULT_THRESHOLD = 16
DEFAULT_CELL = 8
DEFAULT_MERGE_GAP = 1
DEFAULT_MIN_PIXELS = 4
DEFAULT_MAX_REGIONS = 50
LARGEST_CELL = 256
LARGEST_MERGE_GAP = 64
MEMORY_COPIES_PER_IMAGE = 4


@dataclass(frozen=True)
class DiffOptions:
    before: str
    after: str
    threshold: int = DEFAULT_THRESHOLD
    cell: int = DEFAULT_CELL
    merge_gap: int = DEFAULT_MERGE_GAP
    min_pixels: int = DEFAULT_MIN_PIXELS
    max_regions: int = DEFAULT_MAX_REGIONS
    ignore: list[Region] = field(default_factory=list)
    out: str | None = None
    exit_code: bool = False
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def require_range(name: str, value: int, smallest: int, largest: int | None) -> None:
    if value < smallest or (largest is not None and value > largest):
        bounds = f"from {smallest} to {largest}" if largest is not None else f"at least {smallest}"
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"{name} must be {bounds}, got {value}")


def validate(options: DiffOptions) -> None:
    require_range("--threshold", options.threshold, 0, 255)
    require_range("--cell", options.cell, 1, LARGEST_CELL)
    require_range("--merge-gap", options.merge_gap, 0, LARGEST_MERGE_GAP)
    require_range("--min-pixels", options.min_pixels, 0, None)
    require_range("--max-regions", options.max_regions, 1, None)


def clip_ignored(regions: list[Region], width: int, height: int) -> list[Region]:
    whole = Region(0, 0, width, height)
    clipped = [region.intersection(whole) for region in regions]
    return [region for region in clipped if region is not None]


def run(options: DiffOptions) -> CommandOutcome:
    validate(options)
    target = (
        prepare_output(options.out, LOSSLESS_FORMATS, options.force)
        if options.out is not None
        else None
    )
    budget = default_memory_budget() if options.memory_budget is None else options.memory_budget
    before = load_image(
        options.before,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_copies=MEMORY_COPIES_PER_IMAGE * 2,
        memory_budget=budget,
    )

    def check_same_size(header: ImageHeader) -> None:
        if (header.width, header.height) != (before.width, before.height):
            raise PeekpxError(
                ErrorCode.SIZE_MISMATCH,
                f"images differ in size: before is {before.width} x {before.height}, "
                f"after is {header.width} x {header.height}",
                {
                    "before": {"width": before.width, "height": before.height},
                    "after": {"width": header.width, "height": header.height},
                },
            )

    after = load_image(
        options.after,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_copies=MEMORY_COPIES_PER_IMAGE,
        memory_budget=budget,
        before_decode=check_same_size,
    )
    ignore = clip_ignored(options.ignore, after.width, after.height)
    maps = compute_difference(before.image, after.image, options.threshold, ignore)
    grid = changed_cells(maps.mask, options.cell)
    groups = group_cells(grid.changed, options.merge_gap)
    found = find_regions(groups, options.cell, maps.mask, maps.largest_delta)
    selection = select_regions(found, options.min_pixels, options.max_regions)
    warnings = before.warnings + after.warnings
    if selection.truncated:
        warnings.append(
            CommandWarning(
                WarningCode.REGIONS_TRUNCATED,
                f"kept the {options.max_regions} regions with most changed pixels; "
                "raise --max-regions to see more",
            )
        )
    ratio = round(maps.changed_pixels / maps.compared_pixels, 4) if maps.compared_pixels else 0.0
    result: dict[str, object] = {
        "before": before.reference(),
        "after": after.reference(),
        "identical": maps.identical,
        "changed_pixels": maps.changed_pixels,
        "changed_ratio": ratio,
        "settings": {
            "threshold": options.threshold,
            "cell": options.cell,
            "merge_gap": options.merge_gap,
            "min_pixels": options.min_pixels,
            "max_regions": options.max_regions,
            "ignore": [region.to_json() for region in ignore],
        },
        "regions": [
            region.to_json(identifier)
            for identifier, region in enumerate(selection.regions, start=1)
        ],
        "regions_truncated": selection.truncated,
    }
    if target is not None:
        drawn = draw_diff_image(after.image, maps.mask, selection.regions)
        result["output"] = save_image(drawn, target).output
    exit_code = EXIT_DIFFERENCES_FOUND if options.exit_code and selection.regions else 0
    return CommandOutcome(result, warnings, exit_code)
