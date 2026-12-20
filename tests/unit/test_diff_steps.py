from __future__ import annotations

from PIL import Image

from peekpx.core.regions import Region
from peekpx.diff.cells import changed_cells, group_cells, neighbour_offsets
from peekpx.diff.mask import compute_difference
from peekpx.diff.regions import ChangedRegion, find_regions, select_regions


def pair(size: tuple[int, int]) -> tuple[Image.Image, Image.Image]:
    return Image.new("RGBA", size, (255, 255, 255, 255)), Image.new(
        "RGBA", size, (255, 255, 255, 255)
    )


def test_identical_images_have_no_changes() -> None:
    before, after = pair((6, 4))
    maps = compute_difference(before, after, 16, [])
    assert maps.identical is True
    assert maps.changed_pixels == 0
    assert maps.compared_pixels == 24


def test_threshold_keeps_small_differences_unchanged() -> None:
    before, after = pair((4, 4))
    after.putpixel((1, 1), (255, 255, 240, 255))
    after.putpixel((2, 2), (255, 255, 239, 255))
    maps = compute_difference(before, after, 15, [])
    assert maps.identical is False
    assert maps.changed_pixels == 1
    assert maps.mask.getpixel((2, 2)) == 255
    assert maps.mask.getpixel((1, 1)) == 0


def test_alpha_only_difference_counts_as_changed() -> None:
    before, after = pair((3, 3))
    after.putpixel((0, 0), (255, 255, 255, 0))
    assert compute_difference(before, after, 16, []).changed_pixels == 1


def test_ignored_regions_are_not_compared() -> None:
    before, after = pair((10, 10))
    after.putpixel((1, 1), (0, 0, 0, 255))
    after.putpixel((8, 8), (0, 0, 0, 255))
    maps = compute_difference(before, after, 16, [Region(0, 0, 4, 4)])
    assert maps.changed_pixels == 1
    assert maps.compared_pixels == 84


def test_cells_mark_any_changed_pixel() -> None:
    mask = Image.new("L", (20, 9), 0)
    mask.putpixel((0, 0), 255)
    mask.putpixel((19, 8), 255)
    mask.putpixel((9, 4), 255)
    grid = changed_cells(mask, 8)
    assert (grid.columns, grid.rows) == (3, 2)
    assert grid.changed == frozenset({(0, 0), (2, 1), (1, 0)})


def test_large_cells_still_see_one_pixel() -> None:
    mask = Image.new("L", (600, 600), 0)
    mask.putpixel((599, 599), 255)
    assert changed_cells(mask, 256).changed == frozenset({(2, 2)})


def test_cell_size_one_is_the_mask_itself() -> None:
    mask = Image.new("L", (3, 2), 0)
    mask.putpixel((2, 1), 255)
    assert changed_cells(mask, 1).changed == frozenset({(2, 1)})


def test_touching_cells_join_including_diagonals() -> None:
    groups = group_cells(frozenset({(0, 0), (1, 1), (5, 5)}), 0)
    assert sorted(sorted(group) for group in groups) == [[(0, 0), (1, 1)], [(5, 5)]]


def test_merge_gap_joins_cells_one_apart() -> None:
    cells = frozenset({(0, 0), (2, 0), (5, 0)})
    assert len(group_cells(cells, 0)) == 3
    assert sorted(len(group) for group in group_cells(cells, 1)) == [1, 2]
    assert len(group_cells(cells, 2)) == 1


def test_neighbour_offsets_cover_half_the_window() -> None:
    assert len(neighbour_offsets(0)) == 4
    assert len(neighbour_offsets(1)) == 12


def test_regions_have_exact_boxes_counts_and_deltas() -> None:
    before, after = pair((40, 20))
    for x in range(3, 7):
        after.putpixel((x, 2), (0, 0, 0, 255))
    after.putpixel((30, 15), (200, 255, 255, 255))
    maps = compute_difference(before, after, 16, [])
    grid = changed_cells(maps.mask, 8)
    groups = group_cells(grid.changed, 0)
    regions = find_regions(groups, 8, maps.mask, maps.largest_delta)
    by_size = sorted(regions, key=lambda item: -item.changed_pixels)
    assert by_size[0].region == Region(3, 2, 4, 1)
    assert by_size[0].changed_pixels == 4
    assert by_size[0].density == 1.0
    assert by_size[0].max_delta == 255
    assert by_size[1].region == Region(30, 15, 1, 1)
    assert by_size[1].max_delta == 55


def test_region_inside_another_groups_box_is_counted_once() -> None:
    before, after = pair((64, 64))
    for index in range(64):
        after.putpixel((index, 0), (0, 0, 0, 255))
        after.putpixel((0, index), (0, 0, 0, 255))
        after.putpixel((63, index), (0, 0, 0, 255))
    after.putpixel((32, 40), (0, 0, 0, 255))
    maps = compute_difference(before, after, 16, [])
    grid = changed_cells(maps.mask, 8)
    groups = group_cells(grid.changed, 0)
    regions = sorted(
        find_regions(groups, 8, maps.mask, maps.largest_delta),
        key=lambda item: -item.changed_pixels,
    )
    assert [region.changed_pixels for region in regions] == [190, 1]
    assert regions[0].region == Region(0, 0, 64, 64)
    assert regions[1].region == Region(32, 40, 1, 1)


def test_select_regions_filters_sorts_and_truncates() -> None:
    regions = [
        ChangedRegion(Region(0, 0, 1, 1), 1, 50),
        ChangedRegion(Region(5, 5, 4, 4), 16, 50),
        ChangedRegion(Region(1, 9, 3, 3), 9, 50),
        ChangedRegion(Region(0, 9, 3, 3), 9, 50),
    ]
    selection = select_regions(regions, 4, 2)
    assert [region.changed_pixels for region in selection.regions] == [16, 9]
    assert selection.regions[1].region.x == 0
    assert selection.truncated is True
    assert select_regions(regions, 4, 10).truncated is False
