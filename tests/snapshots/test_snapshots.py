from __future__ import annotations

import io
import json
import os
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator
from PIL import Image, ImageDraw
from referencing import Registry, Resource

from peekpx.cli.main import main
from peekpx.cli.options import COMMANDS
from peekpx.schemas import (
    COMMON_SCHEMA,
    load_schema,
    schema_file_name,
    schema_file_names,
)

SNAPSHOTS = Path(__file__).parent
UPDATE = os.environ.get("PEEKPX_UPDATE_SNAPSHOTS") == "1"
BYTE_FIELDS = frozenset({"bytes", "file_bytes"})


def registry() -> Registry[Any]:
    resources = [
        (schema["$id"], Resource.from_contents(schema))
        for schema in (load_schema(name) for name in schema_file_names())
    ]
    return Registry().with_resources(resources)


REGISTRY = registry()


def validate(document: dict[str, Any], command: str | None) -> None:
    name = COMMON_SCHEMA if command is None else schema_file_name(command)
    schema = load_schema(name)
    if command is None:
        schema = {"$ref": schema["$id"] + "#/$defs/envelope"}
    Draft202012Validator(schema, registry=REGISTRY).validate(document)


def normalise(value: Any, root: str, key: str | None = None) -> Any:
    if isinstance(value, dict):
        return {name: normalise(item, root, name) for name, item in value.items()}
    if isinstance(value, list):
        return [normalise(item, root) for item in value]
    if key in BYTE_FIELDS and isinstance(value, int):
        assert value > 0
        return "<bytes>"
    if key == "tool_version":
        return "<version>"
    if isinstance(value, str):
        unified = value.replace("\\", "/")
        prefix = root.replace("\\", "/")
        if unified.startswith(prefix):
            return "<tmp>" + unified[len(prefix) :]
        return re.sub(re.escape(prefix), "<tmp>", unified)
    return value


def write_screens(directory: Path) -> tuple[Path, Path]:
    before = Image.new("RGB", (320, 200), (245, 245, 245))
    draw = ImageDraw.Draw(before)
    draw.rectangle((20, 20, 140, 50), fill=(30, 90, 200))
    draw.rectangle((20, 80, 300, 90), fill=(60, 60, 60))
    after = before.copy()
    draw_after = ImageDraw.Draw(after)
    draw_after.rectangle((20, 20, 140, 50), fill=(200, 40, 40))
    draw_after.rectangle((250, 150, 259, 159), fill=(0, 0, 0))
    before_path = directory / "before.png"
    after_path = directory / "after.png"
    before.save(before_path)
    after.save(after_path)
    return before_path, after_path


def run_case(arguments: list[str]) -> tuple[int, dict[str, Any]]:
    stdout = io.StringIO()
    exit_code = main(arguments, stdout=stdout, stderr=io.StringIO())
    document: dict[str, Any] = json.loads(stdout.getvalue())
    return exit_code, document


CaseBuilder = Callable[[Path], list[str]]


def inspect_plain(directory: Path) -> list[str]:
    path = directory / "plain-1920x1080.png"
    Image.new("RGB", (1920, 1080), (255, 255, 255)).save(path)
    return ["inspect", str(path)]


def inspect_missing(directory: Path) -> list[str]:
    return ["inspect", str(directory / "missing.png")]


def zoom_scaled(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return [
        "zoom",
        str(before),
        "--region",
        "10,10,140,50",
        "--scale",
        "2",
        "--fit",
        "anthropic-standard",
        "--out",
        str(directory / "crop.png"),
    ]


def zoom_out_of_bounds(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return ["zoom", str(before), "--region", "300,10,40,10", "--out", str(directory / "crop.png")]


def tile_grid(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return [
        "tile",
        str(before),
        "--out-dir",
        str(directory / "tiles"),
        "--size",
        "128",
        "--overlap",
        "16",
    ]


def grid_auto(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return ["grid", str(before), "--out", str(directory / "grid.png")]


def diff_changed(directory: Path) -> list[str]:
    before, after = write_screens(directory)
    return ["diff", str(before), str(after), "--out", str(directory / "diff.png")]


def diff_size_mismatch(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    small = directory / "small.png"
    Image.new("RGB", (10, 10)).save(small)
    return ["diff", str(before), str(small)]


def contact_sheet_three(directory: Path) -> list[str]:
    before, after = write_screens(directory)
    square = directory / "square.png"
    Image.new("RGB", (64, 64), (0, 120, 0)).save(square)
    return [
        "contact-sheet",
        str(before),
        str(after),
        str(square),
        "--cell",
        "128",
        "--labels",
        "name",
        "--out",
        str(directory / "sheet.png"),
    ]


def annotate_marks(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return [
        "annotate",
        str(before),
        "--box",
        "20,20,121,31:Save",
        "--point",
        "250,150",
        "--out",
        str(directory / "marked.png"),
    ]


def blur_fill(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return ["blur", str(before), "--region", "20,80,281,11", "--out", str(directory / "safe.png")]


def convert_webp(directory: Path) -> list[str]:
    before, _ = write_screens(directory)
    return ["convert", str(before), "--max-edge", "160", "--out", str(directory / "small.webp")]


def no_command(directory: Path) -> list[str]:
    return []


CASES: dict[str, tuple[str | None, CaseBuilder, int]] = {
    "inspect/plain-1920x1080": ("inspect", inspect_plain, 0),
    "inspect/error-file-not-found": ("inspect", inspect_missing, 3),
    "zoom/scale-2-with-fit": ("zoom", zoom_scaled, 0),
    "zoom/error-region-out-of-bounds": ("zoom", zoom_out_of_bounds, 2),
    "tile/three-by-two": ("tile", tile_grid, 0),
    "grid/auto-step": ("grid", grid_auto, 0),
    "diff/two-changes": ("diff", diff_changed, 0),
    "diff/error-size-mismatch": ("diff", diff_size_mismatch, 3),
    "contact-sheet/three-images": ("contact-sheet", contact_sheet_three, 0),
    "annotate/box-and-point": ("annotate", annotate_marks, 0),
    "blur/fill": ("blur", blur_fill, 0),
    "convert/png-to-webp": ("convert", convert_webp, 0),
    "usage/error-no-command": (None, no_command, 2),
}


@pytest.mark.parametrize("case", sorted(CASES))
def test_snapshot(case: str, tmp_path: Path) -> None:
    command, builder, expected_exit = CASES[case]
    exit_code, document = run_case(builder(tmp_path))
    assert exit_code == expected_exit
    validate(document, command)
    normalised = normalise(document, str(tmp_path))
    snapshot = SNAPSHOTS / f"{case}.json"
    if UPDATE:
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        snapshot.write_text(json.dumps(normalised, indent=2) + "\n", encoding="utf-8", newline="\n")
    assert json.loads(snapshot.read_text(encoding="utf-8")) == normalised


def test_doctor_output_matches_its_schema() -> None:
    exit_code, document = run_case(["doctor"])
    assert exit_code == 0
    validate(document, "doctor")


def test_every_command_has_a_schema_and_every_schema_a_command() -> None:
    expected = {schema_file_name(name) for name in COMMANDS} | {COMMON_SCHEMA}
    assert set(schema_file_names()) == expected


def test_schema_version_in_schemas_matches_the_output() -> None:
    envelope = load_schema(COMMON_SCHEMA)["$defs"]["envelope"]
    assert envelope["properties"]["schema_version"] == {"const": "1"}
    for name in schema_file_names():
        Draft202012Validator.check_schema(load_schema(name))


def test_schema_rejects_a_missing_result_field(tmp_path: Path) -> None:
    _, document = run_case(grid_auto(tmp_path))
    del document["result"]["step"]
    with pytest.raises(Exception, match="step"):
        validate(document, "grid")
