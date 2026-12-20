from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

Cell = tuple[int, int]
ANY_SET = [0] + [255] * 255


@dataclass(frozen=True)
class CellGrid:
    cell: int
    columns: int
    rows: int
    changed: frozenset[Cell]


def changed_cells(mask: Image.Image, cell: int) -> CellGrid:
    width, height = mask.size
    columns = -(-width // cell)
    rows = -(-height // cell)
    padded = Image.new("L", (columns * cell, rows * cell), 0)
    padded.paste(mask, (0, 0))
    across = padded.reduce((cell, 1)).point(ANY_SET) if cell > 1 else padded
    reduced = across.reduce((1, cell)).point(ANY_SET) if cell > 1 else across
    data = reduced.tobytes()
    changed: set[Cell] = set()
    position = data.find(bytes([255]))
    while position != -1:
        changed.add((position % columns, position // columns))
        position = data.find(bytes([255]), position + 1)
    return CellGrid(cell, columns, rows, frozenset(changed))


def neighbour_offsets(merge_gap: int) -> list[Cell]:
    reach = merge_gap + 1
    return [
        (dx, dy) for dy in range(reach + 1) for dx in range(-reach, reach + 1) if dy > 0 or dx > 0
    ]


def group_cells(cells: frozenset[Cell], merge_gap: int) -> list[list[Cell]]:
    parent: dict[Cell, Cell] = {cell: cell for cell in cells}

    def root_of(cell: Cell) -> Cell:
        root = cell
        while parent[root] != root:
            root = parent[root]
        while parent[cell] != root:
            parent[cell], cell = root, parent[cell]
        return root

    offsets = neighbour_offsets(merge_gap)
    for column, row in cells:
        for dx, dy in offsets:
            neighbour = (column + dx, row + dy)
            if neighbour in parent:
                first, second = root_of((column, row)), root_of(neighbour)
                if first != second:
                    parent[max(first, second)] = min(first, second)
    groups: dict[Cell, list[Cell]] = {}
    for cell in sorted(cells, key=lambda item: (item[1], item[0])):
        groups.setdefault(root_of(cell), []).append(cell)
    return list(groups.values())
