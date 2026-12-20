from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from peekpx.commands.diff import DiffOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode
from peekpx.core.regions import Region

WHITE = (255, 255, 255)


def screenshot_pair(
    tmp_path: Path,
    size: tuple[int, int] = (200, 120),
    changes: list[tuple[tuple[int, int, int, int], tuple[int, int, int]]] | None = None,
) -> tuple[str, str]:
    before = Image.new("RGB", size, WHITE)
    draw = ImageDraw.Draw(before)
    draw.rectangle((10, 10, 60, 30), fill=(30, 90, 200))
    before_path = tmp_path / "before.png"
    before.save(before_path)
    after = before.copy()
    draw_after = ImageDraw.Draw(after)
    for box, fill in changes or []:
        draw_after.rectangle(box, fill=fill)
    after_path = tmp_path / "after.png"
    after.save(after_path)
    return str(before_path), str(after_path)


def test_identical_screenshots(tmp_path: Path) -> None:
    before, after = screenshot_pair(tmp_path)
    outcome = run(DiffOptions(before=before, after=after))
    result = outcome.result
    assert list(result) == [
        "before",
        "after",
        "identical",
        "changed_pixels",
        "changed_ratio",
        "settings",
        "regions",
        "regions_truncated",
    ]
    assert result["identical"] is True
    assert result["changed_pixels"] == 0
    assert result["changed_ratio"] == 0.0
    assert result["regions"] == []
    assert result["settings"] == {
        "threshold": 16,
        "cell": 8,
        "merge_gap": 1,
        "min_pixels": 4,
        "max_regions": 50,
        "ignore": [],
    }
    assert outcome.exit_code == 0


def test_two_changed_buttons_give_two_regions_largest_first(tmp_path: Path) -> None:
    before, after = screenshot_pair(
        tmp_path,
        changes=[((150, 80, 159, 89), (200, 0, 0)), ((20, 60, 59, 79), (0, 150, 0))],
    )
    result = run(DiffOptions(before=before, after=after)).result
    assert result["identical"] is False
    assert result["changed_pixels"] == 100 + 800
    assert result["changed_ratio"] == round(900 / 24000, 4)
    assert result["regions"] == [
        {
            "id": 1,
            "region": {"x": 20, "y": 60, "width": 40, "height": 20},
            "changed_pixels": 800,
            "density": 1.0,
            "max_delta": 255,
        },
        {
            "id": 2,
            "region": {"x": 150, "y": 80, "width": 10, "height": 10},
            "changed_pixels": 100,
            "density": 1.0,
            "max_delta": 255,
        },
    ]
    assert result["regions_truncated"] is False


def test_nearby_changes_merge_into_one_region(tmp_path: Path) -> None:
    before, after = screenshot_pair(
        tmp_path,
        changes=[((100, 50, 103, 53), (0, 0, 0)), ((112, 50, 115, 53), (0, 0, 0))],
    )
    merged = run(DiffOptions(before=before, after=after)).result["regions"]
    assert [region["region"] for region in merged] == [
        {"x": 100, "y": 50, "width": 16, "height": 4}
    ]
    assert merged[0]["density"] == 0.5
    split = run(DiffOptions(before=before, after=after, merge_gap=0, cell=4)).result["regions"]
    assert len(split) == 2


def test_threshold_and_min_pixels_drop_noise(tmp_path: Path) -> None:
    before, after = screenshot_pair(
        tmp_path,
        changes=[((100, 100, 100, 100), (0, 0, 0)), ((150, 20, 170, 40), (250, 250, 250))],
    )
    result = run(DiffOptions(before=before, after=after)).result
    assert result["identical"] is False
    assert result["changed_pixels"] == 1
    assert result["regions"] == []
    loud = run(DiffOptions(before=before, after=after, threshold=2, min_pixels=1)).result
    assert len(loud["regions"]) == 2


def test_ignored_region_is_left_out(tmp_path: Path) -> None:
    before, after = screenshot_pair(tmp_path, changes=[((180, 0, 199, 10), (0, 0, 0))])
    result = run(DiffOptions(before=before, after=after, ignore=[Region(170, 0, 100, 20)])).result
    assert result["changed_pixels"] == 0
    assert result["regions"] == []
    assert result["settings"]["ignore"] == [{"x": 170, "y": 0, "width": 30, "height": 20}]
    assert result["changed_ratio"] == 0.0


def test_max_regions_truncates_with_a_warning(tmp_path: Path) -> None:
    changes = [((10 + 30 * index, 100, 14 + 30 * index, 104), (0, 0, 0)) for index in range(5)]
    before, after = screenshot_pair(tmp_path, changes=changes)
    outcome = run(DiffOptions(before=before, after=after, max_regions=3))
    assert len(outcome.result["regions"]) == 3
    assert outcome.result["regions_truncated"] is True
    assert [warning.code for warning in outcome.warnings] == [WarningCode.REGIONS_TRUNCATED]


def test_exit_code_option(tmp_path: Path) -> None:
    before, after = screenshot_pair(tmp_path, changes=[((0, 0, 9, 9), (0, 0, 0))])
    assert run(DiffOptions(before=before, after=after)).exit_code == 0
    assert run(DiffOptions(before=before, after=after, exit_code=True)).exit_code == 1
    assert run(DiffOptions(before=before, after=before, exit_code=True)).exit_code == 0


def test_size_mismatch_reports_both_sizes(tmp_path: Path) -> None:
    before = tmp_path / "a.png"
    after = tmp_path / "b.png"
    Image.new("RGB", (10, 10)).save(before)
    Image.new("RGB", (10, 11)).save(after)
    with pytest.raises(PeekpxError) as caught:
        run(DiffOptions(before=str(before), after=str(after)))
    assert caught.value.error_code is ErrorCode.SIZE_MISMATCH
    assert caught.value.details == {
        "before": {"width": 10, "height": 10},
        "after": {"width": 10, "height": 11},
    }


def test_diff_image_marks_changes(tmp_path: Path) -> None:
    before, after = screenshot_pair(tmp_path, changes=[((100, 60, 139, 79), (0, 0, 0))])
    out = tmp_path / "diff.png"
    result = run(DiffOptions(before=before, after=after, out=str(out))).result
    assert result["output"]["path"] == str(out)
    with Image.open(out) as image:
        drawn = image.convert("RGB")
        assert drawn.size == (200, 120)
        assert drawn.getpixel((120, 70)) == (255, 0, 0)
        assert drawn.getpixel((99, 70)) == (255, 0, 255)
        unchanged = drawn.getpixel((180, 110))
        assert isinstance(unchanged, tuple)
        assert unchanged[0] == unchanged[1] == unchanged[2]


@pytest.mark.parametrize(
    ("field", "value"),
    [("threshold", 256), ("cell", 0), ("cell", 257), ("merge_gap", -1), ("max_regions", 0)],
)
def test_settings_out_of_range_are_usage_errors(tmp_path: Path, field: str, value: int) -> None:
    before, after = screenshot_pair(tmp_path)
    options = DiffOptions(before=before, after=after, **{field: value})  # type: ignore[arg-type]
    with pytest.raises(PeekpxError) as caught:
        run(options)
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_regions_use_after_coordinates_with_orientation(tmp_path: Path) -> None:
    exif = Image.Exif()
    exif[0x0112] = 6
    before = Image.new("RGB", (40, 20), WHITE)
    after = before.copy()
    after.paste((0, 0, 0), (0, 0, 4, 4))
    before.save(tmp_path / "b.png", exif=exif)
    after.save(tmp_path / "a.png", exif=exif)
    result = run(DiffOptions(before=str(tmp_path / "b.png"), after=str(tmp_path / "a.png"))).result
    assert result["regions"][0]["region"] == {"x": 16, "y": 0, "width": 4, "height": 4}
