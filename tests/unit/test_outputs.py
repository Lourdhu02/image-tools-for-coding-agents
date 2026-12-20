from __future__ import annotations

import os
from pathlib import Path

import pytest
from PIL import Image

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.outputs import (
    ALL_OUTPUT_FORMATS,
    LOSSLESS_FORMATS,
    OutputTarget,
    prepare_output,
    prepare_output_directory,
    save_image,
    target_in_directory,
)


def error_code_of(action: object) -> ErrorCode:
    assert callable(action)
    with pytest.raises(PeekpxError) as caught:
        action()
    return caught.value.error_code


def test_prepare_output_returns_absolute_path_and_format(tmp_path: Path) -> None:
    target = prepare_output(str(tmp_path / "crop.webp"), LOSSLESS_FORMATS, force=False)
    assert target.path.is_absolute()
    assert target.format == "WEBP"


def test_prepare_output_resolves_relative_paths(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    target = prepare_output("out.png", LOSSLESS_FORMATS, force=False)
    assert target.path == Path(os.path.abspath(tmp_path / "out.png"))


def test_unknown_suffix_is_a_usage_error(tmp_path: Path) -> None:
    code = error_code_of(lambda: prepare_output(str(tmp_path / "a.gif"), LOSSLESS_FORMATS, False))
    assert code is ErrorCode.USAGE_ERROR


def test_jpeg_is_refused_where_only_lossless_output_is_allowed(tmp_path: Path) -> None:
    code = error_code_of(lambda: prepare_output(str(tmp_path / "a.jpg"), LOSSLESS_FORMATS, False))
    assert code is ErrorCode.USAGE_ERROR


def test_existing_output_needs_force(tmp_path: Path) -> None:
    existing = tmp_path / "a.png"
    existing.write_bytes(b"x")
    code = error_code_of(lambda: prepare_output(str(existing), LOSSLESS_FORMATS, False))
    assert code is ErrorCode.OUTPUT_EXISTS
    assert prepare_output(str(existing), LOSSLESS_FORMATS, force=True).path == existing


def test_missing_parent_directory_is_not_writable(tmp_path: Path) -> None:
    path = tmp_path / "missing" / "a.png"
    code = error_code_of(lambda: prepare_output(str(path), LOSSLESS_FORMATS, False))
    assert code is ErrorCode.OUTPUT_NOT_WRITABLE


def test_directory_as_output_is_not_writable(tmp_path: Path) -> None:
    folder = tmp_path / "folder.png"
    folder.mkdir()
    code = error_code_of(lambda: prepare_output(str(folder), LOSSLESS_FORMATS, True))
    assert code is ErrorCode.OUTPUT_NOT_WRITABLE


def test_output_directory_is_created(tmp_path: Path) -> None:
    created = prepare_output_directory(str(tmp_path / "a" / "b"))
    assert created.is_dir()


def test_output_directory_that_is_a_file_is_refused(tmp_path: Path) -> None:
    file_path = tmp_path / "file"
    file_path.write_bytes(b"")
    code = error_code_of(lambda: prepare_output_directory(str(file_path)))
    assert code is ErrorCode.OUTPUT_NOT_WRITABLE


@pytest.mark.parametrize("name", ["../escape.png", "sub/../../escape.png"])
def test_generated_name_cannot_leave_the_directory(tmp_path: Path, name: str) -> None:
    code = error_code_of(lambda: target_in_directory(tmp_path, name, "PNG", False))
    assert code is ErrorCode.PATH_ESCAPE


def test_generated_name_inside_the_directory_is_accepted(tmp_path: Path) -> None:
    target = target_in_directory(tmp_path, "tile-r0-c0.png", "PNG", False)
    assert target.path == tmp_path / "tile-r0-c0.png"


def test_save_writes_lossless_png_and_reports_it(tmp_path: Path) -> None:
    image = Image.new("RGB", (3, 2), (1, 2, 3))
    target = OutputTarget(tmp_path / "out.png", "PNG")
    saved = save_image(image, target)
    assert saved.output == {
        "path": str(tmp_path / "out.png"),
        "format": "PNG",
        "width": 3,
        "height": 2,
        "bytes": (tmp_path / "out.png").stat().st_size,
    }
    assert saved.alpha_dropped is False
    with Image.open(tmp_path / "out.png") as written:
        assert written.getpixel((2, 1)) == (1, 2, 3)
    assert [p.name for p in tmp_path.iterdir()] == ["out.png"]


def test_save_strips_metadata(tmp_path: Path) -> None:
    image = Image.new("RGB", (2, 2))
    image.info["icc_profile"] = b"not a profile"
    image.info["dpi"] = (300, 300)
    save_image(image, OutputTarget(tmp_path / "out.png", "PNG"))
    with Image.open(tmp_path / "out.png") as written:
        assert "icc_profile" not in written.info
        assert "dpi" not in written.info


def test_lossless_webp_keeps_exact_pixels(tmp_path: Path) -> None:
    image = Image.new("RGBA", (5, 5), (10, 20, 30, 128))
    save_image(image, OutputTarget(tmp_path / "out.webp", "WEBP"))
    with Image.open(tmp_path / "out.webp") as written:
        assert written.convert("RGBA").getpixel((0, 0)) == (10, 20, 30, 128)


def test_jpeg_output_flattens_alpha_onto_white(tmp_path: Path) -> None:
    image = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    saved = save_image(image, OutputTarget(tmp_path / "out.jpg", "JPEG"))
    assert saved.alpha_dropped is True
    with Image.open(tmp_path / "out.jpg") as written:
        red, green, blue = written.getpixel((4, 4))  # type: ignore[misc]
        assert min(red, green, blue) > 245


def test_webp_dimension_limit_is_checked_before_writing(tmp_path: Path) -> None:
    image = Image.new("L", (16_384, 1))
    target = OutputTarget(tmp_path / "wide.webp", "WEBP")
    code = error_code_of(lambda: save_image(image, target))
    assert code is ErrorCode.FORMAT_DIMENSION_LIMIT
    assert not target.path.exists()


def test_every_output_format_has_a_suffix() -> None:
    assert set(ALL_OUTPUT_FORMATS) == {"PNG", "WEBP", "JPEG"}
