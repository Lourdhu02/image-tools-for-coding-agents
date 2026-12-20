from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

from peekpx.core.regions import Region
from peekpx.diff.cells import Cell
from peekpx.diff.mask import CHANGED


@dataclass(frozen=True)
class ChangedRegion:
    region: Region
    changed_pixels: int
    max_delta: int

    @property
    def density(self) -> float:
        return round(self.changed_pixels / self.region.area, 4)

    def to_json(self, identifier: int) -> dict[str, object]:
        return {
            "id": identifier,
            "region": self.region.to_json(),
            "changed_pixels": self.changed_pixels,
            "density": self.density,
            "max_delta": self.max_delta,
        }


@dataclass(frozen=True)
class RegionSelection:
    regions: list[ChangedRegion]
    truncated: bool


def cell_box(cell: Cell, size: int, width: int, height: int) -> tuple[int, int, int, int]:
    column, row = cell
    return (
        column * size,
        row * size,
        min((column + 1) * size, width),
        min((row + 1) * size, height),
    )


def measure_box(
    mask: Image.Image, largest_delta: Image.Image, box: tuple[int, int, int, int]
) -> tuple[tuple[int, int, int, int] | None, int, int]:
    part = mask.crop(box)
    inner = part.getbbox()
    if inner is None:
        return None, 0, 0
    left, top = box[0], box[1]
    exact = (left + inner[0], top + inner[1], left + inner[2], top + inner[3])
    count = mask.crop(exact).histogram()[CHANGED]
    extrema = largest_delta.crop(exact).getextrema()
    largest = extrema[1]
    assert isinstance(largest, int | float)
    return exact, count, int(largest)


def measure_group(
    group: list[Cell],
    owner: dict[Cell, int],
    group_index: int,
    cell: int,
    mask: Image.Image,
    largest_delta: Image.Image,
) -> ChangedRegion:
    width, height = mask.size
    first_column = min(column for column, _ in group)
    last_column = max(column for column, _ in group)
    first_row = min(row for _, row in group)
    last_row = max(row for _, row in group)
    shared = any(
        owner.get((column, row), group_index) != group_index
        for row in range(first_row, last_row + 1)
        for column in range(first_column, last_column + 1)
    )
    boxes = (
        [cell_box(member, cell, width, height) for member in group]
        if shared
        else [
            (
                first_column * cell,
                first_row * cell,
                min((last_column + 1) * cell, width),
                min((last_row + 1) * cell, height),
            )
        ]
    )
    left, top, right, bottom = width, height, 0, 0
    total = 0
    largest = 0
    for box in boxes:
        exact, count, delta = measure_box(mask, largest_delta, box)
        if exact is None:
            continue
        left, top = min(left, exact[0]), min(top, exact[1])
        right, bottom = max(right, exact[2]), max(bottom, exact[3])
        total += count
        largest = max(largest, delta)
    return ChangedRegion(Region(left, top, right - left, bottom - top), total, largest)


def find_regions(
    groups: list[list[Cell]], cell: int, mask: Image.Image, largest_delta: Image.Image
) -> list[ChangedRegion]:
    owner = {member: index for index, group in enumerate(groups) for member in group}
    return [
        measure_group(group, owner, index, cell, mask, largest_delta)
        for index, group in enumerate(groups)
    ]


def select_regions(
    regions: list[ChangedRegion], min_pixels: int, max_regions: int
) -> RegionSelection:
    kept = [region for region in regions if region.changed_pixels >= min_pixels]
    kept.sort(key=lambda item: (-item.changed_pixels, item.region.y, item.region.x))
    return RegionSelection(kept[:max_regions], len(kept) > max_regions)
