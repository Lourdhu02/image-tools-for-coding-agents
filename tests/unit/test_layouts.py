from __future__ import annotations

import pytest

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import Region
from peekpx.tiling.grid_layout import choose_step, grid_lines
from peekpx.tiling.sheet_layout import auto_columns, plan_sheet, shrink_to_cell
from peekpx.tiling.tiles import plan_tiles, tile_file_name, tile_starts


def test_small_image_is_one_tile() -> None:
    layout = plan_tiles(500, 300, 1024, 64)
    assert (layout.columns, layout.rows) == (1, 1)
    assert layout.tiles[0].region == Region(0, 0, 500, 300)


def test_tiles_overlap_and_edge_tiles_are_smaller() -> None:
    layout = plan_tiles(1900, 1100, 1024, 64)
    assert (layout.columns, layout.rows) == (2, 2)
    regions = [tile.region for tile in layout.tiles]
    assert regions == [
        Region(0, 0, 1024, 1024),
        Region(960, 0, 940, 1024),
        Region(0, 960, 1024, 140),
        Region(960, 960, 940, 140),
    ]
    assert [(tile.index, tile.row, tile.column) for tile in layout.tiles] == [
        (0, 0, 0),
        (1, 0, 1),
        (2, 1, 0),
        (3, 1, 1),
    ]


def test_tiles_cover_every_pixel() -> None:
    width, height = 3001, 777
    layout = plan_tiles(width, height, 500, 50)
    covered_columns: set[int] = set()
    for tile in layout.tiles:
        covered_columns.update(range(tile.region.x, tile.region.right))
        assert tile.region.right <= width
        assert tile.region.bottom <= height
    assert covered_columns == set(range(width))


def test_tile_starts_without_overlap() -> None:
    assert tile_starts(30, 10, 0) == [0, 10, 20]
    assert tile_starts(31, 10, 0) == [0, 10, 20, 30]


@pytest.mark.parametrize(("size", "overlap"), [(100, 50), (100, -1), (0, 0)])
def test_invalid_tile_settings_are_usage_errors(size: int, overlap: int) -> None:
    with pytest.raises(PeekpxError) as caught:
        plan_tiles(10, 10, size, overlap)
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_tile_names_are_zero_padded_to_the_largest_index() -> None:
    assert tile_file_name(3, 7, 12, 8, "png") == "tile-r03-c7.png"
    assert tile_file_name(0, 0, 1, 1, "webp") == "tile-r0-c0.webp"


@pytest.mark.parametrize(
    ("width", "height", "step"),
    [(300, 200, 50), (1000, 400, 50), (1440, 900, 100), (3840, 2160, 200), (5000, 100, 250)],
)
def test_auto_step_keeps_at_most_twenty_lines(width: int, height: int, step: int) -> None:
    assert choose_step(width, height) == step
    assert max(width, height) // step <= 20


def test_auto_step_for_huge_images_is_the_largest() -> None:
    assert choose_step(40_000, 10) == 1000


def test_grid_lines_use_source_coordinates() -> None:
    x_lines, y_lines = grid_lines(Region(130, 0, 300, 120), 100)
    assert x_lines == [200, 300, 400]
    assert y_lines == [0, 100]


def test_sheet_auto_columns_are_most_square() -> None:
    assert [auto_columns(n) for n in (2, 3, 4, 5, 9, 10)] == [2, 2, 2, 3, 3, 4]


def test_sheet_layout_places_cells_in_rows() -> None:
    layout = plan_sheet(3, None, 100, 20, gap=10)
    assert (layout.columns, layout.rows) == (2, 2)
    assert (layout.width, layout.height) == (230, 270)
    assert layout.place(0, 100, 50) == Region(10, 55, 100, 50)
    assert layout.place(2, 50, 100) == Region(35, 160, 50, 100)


def test_sheet_columns_never_exceed_the_image_count() -> None:
    assert plan_sheet(2, 5, 10, 0).columns == 2


def test_shrink_to_cell_never_enlarges() -> None:
    assert shrink_to_cell(50, 20, 100) == (50, 20)
    assert shrink_to_cell(400, 100, 100) == (100, 25)
    assert shrink_to_cell(100, 400, 100) == (25, 100)
