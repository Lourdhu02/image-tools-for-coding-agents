import pytest

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import (
    Region,
    parse_point,
    parse_region,
    place_region,
    split_label,
)


def test_parse_region_reads_four_integers() -> None:
    assert parse_region("10,20,30,40") == Region(10, 20, 30, 40)


def test_parse_region_allows_spaces() -> None:
    assert parse_region(" 1, 2 ,3,4 ") == Region(1, 2, 3, 4)


@pytest.mark.parametrize("text", ["1,2,3", "1,2,3,4,5", "a,2,3,4", "1.5,2,3,4", "", "-1,0,3,4"])
def test_parse_region_rejects_malformed_text(text: str) -> None:
    with pytest.raises(PeekpxError) as caught:
        parse_region(text)
    assert caught.value.error_code is ErrorCode.INVALID_REGION


@pytest.mark.parametrize("text", ["0,0,0,4", "0,0,4,0"])
def test_parse_region_rejects_zero_size(text: str) -> None:
    with pytest.raises(PeekpxError) as caught:
        parse_region(text)
    assert caught.value.error_code is ErrorCode.INVALID_REGION


def test_region_covers_inclusive_columns_and_rows() -> None:
    region = Region(2, 3, 4, 5)
    assert region.box() == (2, 3, 6, 8)
    assert region.right == 6
    assert region.bottom == 8
    assert region.area == 20
    assert region.to_json() == {"x": 2, "y": 3, "width": 4, "height": 5}


def test_parse_point_reads_two_integers() -> None:
    assert parse_point("7,9") == (7, 9)


def test_split_label_keeps_colons_inside_the_label() -> None:
    assert split_label("1,2,3,4:Save: now") == ("1,2,3,4", "Save: now")
    assert split_label("1,2") == ("1,2", None)
    assert split_label("1,2:") == ("1,2", "")


def test_place_region_inside_image_is_unchanged() -> None:
    region = Region(0, 0, 10, 10)
    assert place_region(region, 10, 10, clip=False) is region


def test_place_region_past_edge_fails_without_clip() -> None:
    with pytest.raises(PeekpxError) as caught:
        place_region(Region(5, 5, 10, 10), 10, 10, clip=False)
    assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS
    assert caught.value.details == {
        "region": {"x": 5, "y": 5, "width": 10, "height": 10},
        "image": {"width": 10, "height": 10},
    }


def test_place_region_past_edge_is_clipped_with_clip() -> None:
    assert place_region(Region(5, 5, 10, 10), 10, 8, clip=True) == Region(5, 5, 5, 3)


def test_place_region_wholly_outside_fails_even_with_clip() -> None:
    with pytest.raises(PeekpxError) as caught:
        place_region(Region(20, 20, 5, 5), 10, 10, clip=True)
    assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS


def test_intersection_of_disjoint_regions_is_none() -> None:
    assert Region(0, 0, 2, 2).intersection(Region(2, 0, 2, 2)) is None
    assert Region(0, 0, 4, 4).intersection(Region(2, 2, 4, 4)) == Region(2, 2, 2, 2)
