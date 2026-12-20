from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from peekpx.core.errors import CommandOutcome, ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, load_image
from peekpx.core.outputs import LOSSLESS_FORMATS, prepare_output, save_image
from peekpx.core.regions import Region, parse_point, parse_region, place_region, split_label
from peekpx.render.colours import AUTO, contrasting_mark_colour, parse_colour
from peekpx.render.marks import BoxMark, Mark, PointMark, draw_marks

LABEL_LIMIT = 80
MARK_LIMIT = 500
DEFAULT_LINE_WIDTH = 3
LARGEST_LINE_WIDTH = 50
REGIONS_FILE_LIMIT = 10 * 1024 * 1024


@dataclass(frozen=True)
class AnnotateOptions:
    image: str
    out: str
    boxes: list[BoxMark] = field(default_factory=list)
    points: list[PointMark] = field(default_factory=list)
    regions_from: str | None = None
    colour: str = AUTO
    line_width: int = DEFAULT_LINE_WIDTH
    force: bool = False
    max_pixels: int = DEFAULT_MAX_PIXELS
    orient: bool = True
    memory_budget: int | None = None


def checked_label(label: str | None) -> str | None:
    if label is not None and len(label) > LABEL_LIMIT:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"labels are limited to {LABEL_LIMIT} characters, got {len(label)}",
        )
    return label or None


def parse_box_mark(text: str) -> BoxMark:
    region_text, label = split_label(text)
    return BoxMark(parse_region(region_text), checked_label(label))


def parse_point_mark(text: str) -> PointMark:
    point_text, label = split_label(text)
    x, y = parse_point(point_text)
    return PointMark(x, y, checked_label(label))


def not_a_diff_result(path: str, reason: str) -> PeekpxError:
    return PeekpxError(
        ErrorCode.USAGE_ERROR, f"--regions-from {path} is not a diff result: {reason}"
    )


def region_from_json(value: Any, path: str) -> Region:
    if not isinstance(value, dict):
        raise not_a_diff_result(path, "a region is not an object")
    numbers = [value.get(key) for key in ("x", "y", "width", "height")]
    if not all(isinstance(number, int) and not isinstance(number, bool) for number in numbers):
        raise not_a_diff_result(path, "a region needs integer x, y, width and height")
    x, y, width, height = (int(number) for number in numbers if isinstance(number, int))
    if x < 0 or y < 0 or width < 1 or height < 1:
        raise not_a_diff_result(path, "a region has a negative position or an empty size")
    return Region(x, y, width, height)


def read_regions_file(path: str) -> list[BoxMark]:
    file_path = Path(path)
    if not file_path.is_file():
        raise PeekpxError(ErrorCode.FILE_NOT_FOUND, f"file not found: {path}", {"path": path})
    if file_path.stat().st_size > REGIONS_FILE_LIMIT:
        raise not_a_diff_result(path, "the file is larger than 10 MiB")
    try:
        document = json.loads(file_path.read_text(encoding="utf-8-sig"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise not_a_diff_result(path, "the file is not JSON") from None
    if not isinstance(document, dict):
        raise not_a_diff_result(path, "the document is not an object")
    if "result" in document:
        if document.get("command") != "diff" or document.get("ok") is not True:
            raise not_a_diff_result(path, "the envelope is not a successful diff")
        document = document["result"]
    regions = document.get("regions") if isinstance(document, dict) else None
    if not isinstance(regions, list):
        raise not_a_diff_result(path, "there is no regions list")
    marks: list[BoxMark] = []
    for entry in regions:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), int):
            raise not_a_diff_result(path, "a region has no integer id")
        marks.append(BoxMark(region_from_json(entry.get("region"), path), str(entry["id"])))
    return marks


def mark_to_json(mark: Mark) -> dict[str, Any]:
    if isinstance(mark, BoxMark):
        return {"kind": "box", "region": mark.region.to_json(), "label": mark.label}
    return {"kind": "point", "x": mark.x, "y": mark.y, "label": mark.label}


def placed_mark(mark: Mark, width: int, height: int) -> Mark:
    if isinstance(mark, BoxMark):
        place_region(mark.region, width, height, clip=False)
        return mark
    if mark.x >= width or mark.y >= height:
        raise PeekpxError(
            ErrorCode.REGION_OUT_OF_BOUNDS,
            f"point {mark.x},{mark.y} is outside the {width} x {height} image",
            {"point": {"x": mark.x, "y": mark.y}, "image": {"width": width, "height": height}},
        )
    return mark


def run(options: AnnotateOptions) -> CommandOutcome:
    if not 1 <= options.line_width <= LARGEST_LINE_WIDTH:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"--line-width must be from 1 to {LARGEST_LINE_WIDTH}, got {options.line_width}",
        )
    chosen_colour = parse_colour(options.colour)
    marks: list[Mark] = [*options.boxes, *options.points]
    if options.regions_from is not None:
        marks.extend(read_regions_file(options.regions_from))
    if not marks:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR, "give at least one --box, --point or --regions-from"
        )
    if len(marks) > MARK_LIMIT:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"at most {MARK_LIMIT} marks, got {len(marks)}")
    target = prepare_output(options.out, LOSSLESS_FORMATS, options.force)
    loaded = load_image(
        options.image,
        max_pixels=options.max_pixels,
        orient=options.orient,
        memory_budget=options.memory_budget,
    )
    placed = [placed_mark(mark, loaded.width, loaded.height) for mark in marks]
    colour = chosen_colour or contrasting_mark_colour(loaded.image)
    drawn = draw_marks(loaded.image, placed, colour, options.line_width)
    saved = save_image(drawn, target)
    result = {
        "source": loaded.reference(),
        "marks": [mark_to_json(mark) for mark in placed],
        "output": saved.output,
    }
    return CommandOutcome(result, list(loaded.warnings))
