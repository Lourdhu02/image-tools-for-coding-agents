from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.loading import DEFAULT_MAX_PIXELS, inspect_header, load_image


def test_huge_header_size_is_refused_without_decoding(
    make_png_header: Callable[[int, int], str],
) -> None:
    path = make_png_header(100_000, 100_000)
    with pytest.raises(PeekpxError) as caught:
        inspect_header(path, DEFAULT_MAX_PIXELS)
    assert caught.value.error_code is ErrorCode.PIXEL_LIMIT_EXCEEDED
    assert caught.value.details == {
        "frame": 0,
        "width": 100_000,
        "height": 100_000,
        "pixels": 10_000_000_000,
        "max_pixels": DEFAULT_MAX_PIXELS,
    }


def test_limit_applies_exactly_at_max_pixels(
    make_png_header: Callable[[int, int], str],
) -> None:
    path = make_png_header(10, 10)
    assert inspect_header(path, 100).stored_width == 10
    with pytest.raises(PeekpxError) as caught:
        inspect_header(path, 99)
    assert caught.value.error_code is ErrorCode.PIXEL_LIMIT_EXCEEDED


def test_later_frame_over_the_limit_is_refused(tmp_path: Path) -> None:
    path = tmp_path / "frames.tiff"
    small = Image.new("RGB", (10, 10))
    large = Image.new("RGB", (100, 100))
    small.save(path, save_all=True, append_images=[large])
    with pytest.raises(PeekpxError) as caught:
        load_image(str(path), max_pixels=1000)
    assert caught.value.error_code is ErrorCode.PIXEL_LIMIT_EXCEEDED
    assert caught.value.details is not None
    assert caught.value.details["frame"] == 1


def test_zero_size_header_is_a_decode_failure(
    make_png_header: Callable[[int, int], str],
) -> None:
    path = make_png_header(0, 10)
    with pytest.raises(PeekpxError) as caught:
        inspect_header(path, DEFAULT_MAX_PIXELS)
    assert caught.value.error_code is ErrorCode.DECODE_FAILED
