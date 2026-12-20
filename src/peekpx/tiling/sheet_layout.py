from __future__ import annotations

import math
from dataclasses import dataclass

from peekpx.core.regions import Region

SHEET_GAP = 16


@dataclass(frozen=True)
class SheetLayout:
    columns: int
    rows: int
    cell: int
    label_height: int
    gap: int
    width: int
    height: int

    def slot_origin(self, index: int) -> tuple[int, int]:
        row, column = divmod(index, self.columns)
        x = self.gap + column * (self.cell + self.gap)
        y = self.gap + row * (self.cell + self.label_height + self.gap)
        return x, y

    def place(self, index: int, width: int, height: int) -> Region:
        x, y = self.slot_origin(index)
        return Region(
            x + (self.cell - width) // 2,
            y + self.label_height + (self.cell - height) // 2,
            width,
            height,
        )

    def label_origin(self, index: int) -> tuple[int, int]:
        return self.slot_origin(index)


def auto_columns(count: int) -> int:
    return max(1, math.ceil(math.sqrt(count)))


def plan_sheet(
    count: int, columns: int | None, cell: int, label_height: int, gap: int = SHEET_GAP
) -> SheetLayout:
    chosen_columns = min(count, columns) if columns else auto_columns(count)
    rows = math.ceil(count / chosen_columns)
    width = gap + chosen_columns * (cell + gap)
    height = gap + rows * (cell + label_height + gap)
    return SheetLayout(chosen_columns, rows, cell, label_height, gap, width, height)


def shrink_to_cell(width: int, height: int, cell: int) -> tuple[int, int]:
    longest = max(width, height)
    if longest <= cell:
        return width, height
    if width >= height:
        return cell, max(1, round(height * cell / width))
    return max(1, round(width * cell / height)), cell
