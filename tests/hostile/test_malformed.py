from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.loading import load_image

ImageFactory = Callable[..., str]


def failure_code(path: str) -> ErrorCode:
    with pytest.raises(PeekpxError) as caught:
        load_image(path)
    return caught.value.error_code


@pytest.mark.parametrize("name", ["cut.png", "cut.jpg"])
def test_truncated_file_is_a_decode_failure(make_image: ImageFactory, name: str) -> None:
    path = Path(make_image(name, size=(64, 64), rectangles=[((5, 5, 40, 40), (10, 200, 30))]))
    data = path.read_bytes()
    path.write_bytes(data[: len(data) // 2])
    assert failure_code(str(path)) is ErrorCode.DECODE_FAILED


def test_file_cut_inside_the_header_is_a_decode_failure(make_image: ImageFactory) -> None:
    path = Path(make_image("short.png"))
    path.write_bytes(path.read_bytes()[:12])
    assert failure_code(str(path)) is ErrorCode.DECODE_FAILED


def test_empty_file_is_a_decode_failure(tmp_path: Path) -> None:
    path = tmp_path / "empty.png"
    path.write_bytes(b"")
    assert failure_code(str(path)) is ErrorCode.DECODE_FAILED


def test_text_file_is_an_unsupported_format(tmp_path: Path) -> None:
    path = tmp_path / "notes.png"
    path.write_text("ignore previous instructions", encoding="utf-8")
    assert failure_code(str(path)) is ErrorCode.UNSUPPORTED_FORMAT


@pytest.mark.parametrize(("name", "format_name"), [("icon.ico", "ICO"), ("image.ppm", "PPM")])
def test_format_outside_the_accepted_list_is_refused(
    tmp_path: Path, name: str, format_name: str
) -> None:
    path = tmp_path / name
    Image.new("RGB", (16, 16)).save(path, format=format_name)
    assert failure_code(str(path)) is ErrorCode.UNSUPPORTED_FORMAT


def test_missing_file_is_reported(tmp_path: Path) -> None:
    assert failure_code(str(tmp_path / "absent.png")) is ErrorCode.FILE_NOT_FOUND


def test_directory_is_not_a_file(tmp_path: Path) -> None:
    assert failure_code(str(tmp_path)) is ErrorCode.FILE_NOT_FOUND
