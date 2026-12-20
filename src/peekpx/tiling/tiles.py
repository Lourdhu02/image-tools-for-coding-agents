from __future__ import annotations

from dataclasses import dataclass

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import Region


@dataclass(frozen=True)
class TilePlacement:
    index: int
    row: int
    column: int
    region: Region


@dataclass(frozen=True)
class TileLayout:
    tile_size: int
    overlap: int
    columns: int
    rows: int
    tiles: tuple[TilePlacement, ...]


def validate_tile_settings(tile_size: int, overlap: int) -> None:
    if tile_size < 1:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"--size must be at least 1, got {tile_size}")
    if overlap < 0:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"--overlap must not be negative, got {overlap}")
    if overlap * 2 >= tile_size:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--overlap must be less than half of the tile size: {overlap} with size {tile_size}",
            {"overlap": overlap, "tile_size": tile_size},
        )


def tile_starts(length: int, tile_size: int, overlap: int) -> list[int]:
    if length <= tile_size:
        return [0]
    stride = tile_size - overlap
    count = -(-(length - tile_size) // stride) + 1
    return [index * stride for index in range(count)]


def plan_tiles(width: int, height: int, tile_size: int, overlap: int) -> TileLayout:
    validate_tile_settings(tile_size, overlap)
    column_starts = tile_starts(width, tile_size, overlap)
    row_starts = tile_starts(height, tile_size, overlap)
    tiles: list[TilePlacement] = []
    for row, top in enumerate(row_starts):
        for column, left in enumerate(column_starts):
            region = Region(left, top, min(tile_size, width - left), min(tile_size, height - top))
            tiles.append(TilePlacement(len(tiles), row, column, region))
    return TileLayout(tile_size, overlap, len(column_starts), len(row_starts), tuple(tiles))


def tile_file_name(row: int, column: int, rows: int, columns: int, extension: str) -> str:
    row_digits = len(str(rows - 1))
    column_digits = len(str(columns - 1))
    return f"tile-r{row:0{row_digits}d}-c{column:0{column_digits}d}.{extension}"
