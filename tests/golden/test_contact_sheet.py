from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.contact_sheet import ContactSheetOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode

COLOURS = [(200, 0, 0), (0, 160, 0), (0, 0, 220), (240, 200, 0), (120, 0, 120)]


def write_inputs(tmp_path: Path, sizes: list[tuple[int, int]]) -> list[str]:
    paths = []
    for index, size in enumerate(sizes):
        path = tmp_path / f"input-{index}.png"
        Image.new("RGB", size, COLOURS[index % len(COLOURS)]).save(path)
        paths.append(str(path))
    return paths


def test_sheet_places_each_image_in_its_cell(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(100, 50), (40, 80), (300, 300)])
    out = tmp_path / "sheet.png"
    result = run(ContactSheetOptions(images=inputs, out=str(out), cell=100)).result
    assert list(result) == ["output", "columns", "rows", "cells"]
    assert (result["columns"], result["rows"]) == (2, 2)
    cells = result["cells"]
    assert [cell["index"] for cell in cells] == [1, 2, 3]
    assert [cell["scale"] for cell in cells] == [1.0, 1.0, 0.3333]
    assert cells[2]["source"]["width"] == 300
    with Image.open(out) as image:
        sheet = image.convert("RGB")
        assert sheet.size == (result["output"]["width"], result["output"]["height"])
        for cell, colour in zip(cells, COLOURS, strict=False):
            region = cell["cell_region"]
            centre = (
                region["x"] + region["width"] // 2,
                region["y"] + region["height"] // 2,
            )
            assert sheet.getpixel(centre) == colour
    assert cells[0]["cell_region"]["width"] == 100
    assert cells[2]["cell_region"]["width"] == 100


def test_images_are_never_enlarged(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(10, 10), (20, 5)])
    cells = run(ContactSheetOptions(images=inputs, out=str(tmp_path / "s.png"))).result["cells"]
    assert [cell["cell_region"]["width"] for cell in cells] == [10, 20]


def test_columns_option_sets_the_layout(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(10, 10)] * 5)
    result = run(
        ContactSheetOptions(images=inputs, out=str(tmp_path / "s.png"), columns=5, cell=32)
    ).result
    assert (result["columns"], result["rows"]) == (5, 1)


def test_label_styles_change_the_label_strip(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(64, 64), (64, 64)])
    labelled = run(
        ContactSheetOptions(images=inputs, out=str(tmp_path / "a.png"), cell=64, labels="name")
    ).result
    bare = run(
        ContactSheetOptions(images=inputs, out=str(tmp_path / "b.png"), cell=64, labels="none")
    ).result
    assert labelled["output"]["height"] > bare["output"]["height"]
    with Image.open(tmp_path / "a.png") as image:
        strip = image.convert("L").crop((16, 16, 80, 36))
        darkest, _ = strip.getextrema()
        assert isinstance(darkest, int | float)
        assert darkest < 128


def test_fit_check_warns_for_a_large_sheet(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(600, 600)] * 9)
    outcome = run(
        ContactSheetOptions(
            images=inputs, out=str(tmp_path / "s.png"), fit="anthropic-standard", labels="none"
        )
    )
    assert outcome.result["fit"]["fits"] is False
    assert [warning.code for warning in outcome.warnings] == [WarningCode.EXCEEDS_FIT]


def test_one_image_is_a_usage_error(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(10, 10)])
    with pytest.raises(PeekpxError) as caught:
        run(ContactSheetOptions(images=inputs, out=str(tmp_path / "s.png")))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_too_many_images_are_refused(tmp_path: Path) -> None:
    inputs = write_inputs(tmp_path, [(10, 10)] * 3)
    with pytest.raises(PeekpxError) as caught:
        run(ContactSheetOptions(images=inputs, out=str(tmp_path / "s.png"), max_images=2))
    assert caught.value.error_code is ErrorCode.TOO_MANY_OUTPUTS


def test_missing_input_fails_without_writing(tmp_path: Path) -> None:
    inputs = [*write_inputs(tmp_path, [(10, 10)]), str(tmp_path / "absent.png")]
    out = tmp_path / "s.png"
    with pytest.raises(PeekpxError) as caught:
        run(ContactSheetOptions(images=inputs, out=str(out)))
    assert caught.value.error_code is ErrorCode.FILE_NOT_FOUND
    assert not out.exists()


def test_transparent_input_is_shown_on_white(tmp_path: Path) -> None:
    clear = tmp_path / "clear.png"
    Image.new("RGBA", (20, 20), (0, 0, 0, 0)).save(clear)
    inputs = [str(clear), *write_inputs(tmp_path, [(20, 20)])]
    cells = run(
        ContactSheetOptions(images=inputs, out=str(tmp_path / "s.png"), labels="none")
    ).result["cells"]
    region = cells[0]["cell_region"]
    with Image.open(tmp_path / "s.png") as image:
        assert image.convert("RGB").getpixel((region["x"] + 5, region["y"] + 5)) == (255, 255, 255)
