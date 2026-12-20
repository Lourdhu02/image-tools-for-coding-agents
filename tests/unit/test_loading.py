from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode
from peekpx.core.loading import (
    DEFAULT_MAX_PIXELS,
    inspect_header,
    load_image,
    readable_formats,
    validate_max_pixels,
)

ImageFactory = Callable[..., str]


def test_load_reports_reference_fields(make_image: ImageFactory) -> None:
    path = make_image("plain.png", size=(20, 10))
    loaded = load_image(path)
    assert loaded.reference() == {
        "path": path,
        "format": "PNG",
        "width": 20,
        "height": 10,
        "orientation_applied": False,
    }
    assert loaded.warnings == []


def test_format_comes_from_content_not_extension(make_image: ImageFactory) -> None:
    path = make_image("really-a-png.jpg", size=(4, 4), format="PNG")
    assert load_image(path).header.format == "PNG"


def test_exif_orientation_is_applied_by_default(make_image: ImageFactory) -> None:
    path = make_image(
        "rotated.jpg",
        size=(40, 20),
        rectangles=[((0, 0, 9, 19), (255, 0, 0))],
        exif_orientation=6,
        quality=95,
    )
    loaded = load_image(path)
    assert (loaded.header.stored_width, loaded.header.stored_height) == (40, 20)
    assert (loaded.width, loaded.height) == (20, 40)
    assert loaded.header.exif_orientation == 6
    assert loaded.reference()["orientation_applied"] is True
    red, green, _ = loaded.image.convert("RGB").getpixel((10, 2))  # type: ignore[misc]
    assert red > 200
    assert green < 60


def test_no_orient_keeps_stored_pixels(make_image: ImageFactory) -> None:
    path = make_image("rotated.png", size=(40, 20), exif_orientation=6)
    loaded = load_image(path, orient=False)
    assert (loaded.width, loaded.height) == (40, 20)
    assert loaded.reference()["orientation_applied"] is False


def test_orientation_one_is_not_reported_as_applied(make_image: ImageFactory) -> None:
    path = make_image("upright.png", size=(4, 2), exif_orientation=1)
    header = inspect_header(path, DEFAULT_MAX_PIXELS)
    assert header.exif_orientation == 1
    assert header.orientation_applied is False


def test_animated_input_warns_that_only_the_first_frame_is_used(tmp_path: Path) -> None:
    from PIL import Image

    path = tmp_path / "anim.gif"
    first = Image.new("RGB", (8, 8), (255, 0, 0))
    second = Image.new("RGB", (8, 8), (0, 0, 255))
    first.save(path, save_all=True, append_images=[second], duration=100, loop=0)
    loaded = load_image(str(path))
    assert loaded.header.frames == 2
    assert [warning.code for warning in loaded.warnings] == [WarningCode.FIRST_FRAME_ONLY]


def test_accepted_formats_include_the_common_ones() -> None:
    assert {"PNG", "JPEG", "GIF", "TIFF", "BMP"} <= set(readable_formats())


@pytest.mark.parametrize("value", [0, 1_000_000_001])
def test_max_pixels_outside_range_is_a_usage_error(value: int) -> None:
    with pytest.raises(PeekpxError) as caught:
        validate_max_pixels(value)
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_memory_budget_is_enforced_before_decoding(make_image: ImageFactory) -> None:
    path = make_image(size=(100, 100))
    with pytest.raises(PeekpxError) as caught:
        load_image(path, memory_budget=1000)
    assert caught.value.error_code is ErrorCode.MEMORY_LIMIT_EXCEEDED
    assert caught.value.details == {"required_bytes": 80_000, "budget_bytes": 1000}
