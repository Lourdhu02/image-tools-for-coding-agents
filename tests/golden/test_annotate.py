from __future__ import annotations

import json
from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.annotate import (
    AnnotateOptions,
    parse_box_mark,
    parse_point_mark,
    run,
)
from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import Region
from peekpx.render.marks import BoxMark, PointMark


def white(tmp_path: Path, size: tuple[int, int] = (200, 120)) -> str:
    path = tmp_path / "white.png"
    Image.new("RGB", size, (255, 255, 255)).save(path)
    return str(path)


def read(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def test_parse_marks_with_and_without_labels() -> None:
    assert parse_box_mark("1,2,3,4:Save: now") == BoxMark(Region(1, 2, 3, 4), "Save: now")
    assert parse_box_mark("1,2,3,4") == BoxMark(Region(1, 2, 3, 4), None)
    assert parse_point_mark("5,6:here") == PointMark(5, 6, "here")


def test_long_label_is_a_usage_error() -> None:
    with pytest.raises(PeekpxError) as caught:
        parse_box_mark("1,2,3,4:" + "x" * 81)
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_box_is_drawn_outside_the_region(tmp_path: Path) -> None:
    out = tmp_path / "marked.png"
    outcome = run(
        AnnotateOptions(
            image=white(tmp_path),
            out=str(out),
            boxes=[BoxMark(Region(50, 50, 40, 20), None)],
            colour="#ff0000",
        )
    )
    drawn = read(out)
    assert drawn.getpixel((48, 60)) == (255, 0, 0)
    assert drawn.getpixel((50, 60)) == (255, 255, 255)
    assert drawn.getpixel((70, 60)) == (255, 255, 255)
    assert outcome.result["marks"] == [
        {"kind": "box", "region": {"x": 50, "y": 50, "width": 40, "height": 20}, "label": None}
    ]


def test_points_and_labels_are_reported_in_order(tmp_path: Path) -> None:
    result = run(
        AnnotateOptions(
            image=white(tmp_path),
            out=str(tmp_path / "m.png"),
            boxes=[BoxMark(Region(10, 30, 20, 20), "Save")],
            points=[PointMark(150, 60, "Here")],
        )
    ).result
    assert list(result) == ["source", "marks", "output"]
    assert result["marks"] == [
        {"kind": "box", "region": {"x": 10, "y": 30, "width": 20, "height": 20}, "label": "Save"},
        {"kind": "point", "x": 150, "y": 60, "label": "Here"},
    ]


def test_auto_colour_contrasts_with_the_image(tmp_path: Path) -> None:
    path = tmp_path / "red.png"
    Image.new("RGB", (100, 100), (255, 0, 0)).save(path)
    out = tmp_path / "m.png"
    run(AnnotateOptions(image=str(path), out=str(out), points=[PointMark(50, 50, None)]))
    marker = read(out).getpixel((50, 50))
    assert marker != (255, 0, 0)


def test_regions_from_a_saved_diff_result(tmp_path: Path) -> None:
    saved = tmp_path / "diff.json"
    saved.write_text(
        json.dumps(
            {
                "schema_version": "1",
                "command": "diff",
                "ok": True,
                "result": {
                    "regions": [
                        {"id": 1, "region": {"x": 5, "y": 5, "width": 10, "height": 10}},
                        {"id": 2, "region": {"x": 60, "y": 40, "width": 30, "height": 8}},
                    ]
                },
            }
        ),
        encoding="utf-8",
    )
    result = run(
        AnnotateOptions(image=white(tmp_path), out=str(tmp_path / "m.png"), regions_from=str(saved))
    ).result
    assert [mark["label"] for mark in result["marks"]] == ["1", "2"]


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        "[]",
        '{"command": "inspect", "ok": true, "result": {"regions": []}}',
        '{"regions": [{"id": 1, "region": {"x": 1}}]}',
        '{"regions": [{"region": {"x": 1, "y": 1, "width": 1, "height": 1}}]}',
    ],
)
def test_invalid_regions_file_is_a_usage_error(tmp_path: Path, content: str) -> None:
    saved = tmp_path / "bad.json"
    saved.write_text(content, encoding="utf-8")
    with pytest.raises(PeekpxError) as caught:
        run(
            AnnotateOptions(
                image=white(tmp_path), out=str(tmp_path / "m.png"), regions_from=str(saved)
            )
        )
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_no_marks_is_a_usage_error(tmp_path: Path) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(AnnotateOptions(image=white(tmp_path), out=str(tmp_path / "m.png")))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_marks_outside_the_image_are_refused(tmp_path: Path) -> None:
    for options in (
        {"boxes": [BoxMark(Region(190, 0, 20, 10), None)]},
        {"points": [PointMark(200, 10, None)]},
    ):
        with pytest.raises(PeekpxError) as caught:
            run(AnnotateOptions(image=white(tmp_path), out=str(tmp_path / "m.png"), **options))
        assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS


def test_too_many_marks_are_refused(tmp_path: Path) -> None:
    points = [PointMark(1, 1, None)] * 501
    with pytest.raises(PeekpxError) as caught:
        run(AnnotateOptions(image=white(tmp_path), out=str(tmp_path / "m.png"), points=points))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_label_near_the_top_goes_below_the_box(tmp_path: Path) -> None:
    out = tmp_path / "m.png"
    run(
        AnnotateOptions(
            image=white(tmp_path),
            out=str(out),
            boxes=[BoxMark(Region(20, 0, 40, 20), "Top")],
            colour="#0000ff",
        )
    )
    below = read(out).crop((20, 26, 60, 40))
    assert (0, 0, 255) in {below.getpixel((x, y)) for x in range(40) for y in range(14)}
