from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.convert import ConvertOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode

PatternFactory = Callable[..., str]


def test_tiff_to_png_is_lossless(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern("scan.tiff", size=(30, 20))
    out = tmp_path / "scan.png"
    outcome = run(ConvertOptions(image=source, out=str(out)))
    with Image.open(source) as original, Image.open(out) as written:
        assert written.format == "PNG"
        assert written.convert("RGB").tobytes() == original.convert("RGB").tobytes()
    result = outcome.result
    assert list(result) == ["source", "output", "resized", "metadata_stripped"]
    assert result["source"]["format"] == "TIFF"
    assert result["source"]["file_bytes"] == Path(source).stat().st_size
    assert result["resized"] is False
    assert result["metadata_stripped"] is True


def test_bmp_to_lossless_webp(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern("old.bmp", size=(25, 25))
    out = tmp_path / "old.webp"
    run(ConvertOptions(image=source, out=str(out)))
    with Image.open(source) as original, Image.open(out) as written:
        assert written.convert("RGB").tobytes() == original.convert("RGB").tobytes()


def test_lossy_webp_and_jpeg_are_smaller(tmp_path: Path) -> None:
    source = tmp_path / "noise.png"
    Image.effect_noise((128, 128), 50).convert("RGB").save(source)
    lossless = run(ConvertOptions(image=str(source), out=str(tmp_path / "a.webp"))).result
    lossy = run(
        ConvertOptions(image=str(source), out=str(tmp_path / "b.webp"), lossless=False, quality=40)
    ).result
    jpeg = run(ConvertOptions(image=str(source), out=str(tmp_path / "c.jpg"), quality=40)).result
    assert lossy["output"]["bytes"] < lossless["output"]["bytes"]
    assert jpeg["output"]["format"] == "JPEG"


def test_max_edge_shrinks_the_longest_side(make_pattern: PatternFactory, tmp_path: Path) -> None:
    result = run(
        ConvertOptions(
            image=make_pattern(size=(400, 100)), out=str(tmp_path / "s.png"), max_edge=100
        )
    ).result
    assert (result["output"]["width"], result["output"]["height"]) == (100, 25)
    assert result["resized"] is True


def test_fit_shrinks_to_the_profile(tmp_path: Path) -> None:
    source = tmp_path / "wide.png"
    Image.new("RGB", (1920, 1080), (10, 20, 30)).save(source)
    outcome = run(
        ConvertOptions(image=str(source), out=str(tmp_path / "f.png"), fit="anthropic-standard")
    )
    result = outcome.result
    assert (result["output"]["width"], result["output"]["height"]) == (1456, 819)
    assert result["fit"]["fits"] is True
    assert outcome.warnings == []


def test_metadata_is_stripped_unless_kept(tmp_path: Path) -> None:
    source = tmp_path / "camera.jpg"
    exif = Image.Exif()
    exif[0x010F] = "Maker"
    Image.new("RGB", (16, 16), (100, 100, 100)).save(source, exif=exif)
    stripped = tmp_path / "stripped.png"
    kept = tmp_path / "kept.jpg"
    run(ConvertOptions(image=str(source), out=str(stripped)))
    result = run(ConvertOptions(image=str(source), out=str(kept), keep_metadata=True)).result
    with Image.open(stripped) as image:
        assert len(image.getexif()) == 0
    with Image.open(kept) as image:
        assert image.getexif().get(0x010F) == "Maker"
    assert result["metadata_stripped"] is False


def test_orientation_is_applied_and_kept_metadata_is_upright(tmp_path: Path) -> None:
    source = tmp_path / "turned.jpg"
    exif = Image.Exif()
    exif[0x0112] = 6
    Image.new("RGB", (40, 20), (100, 100, 100)).save(source, exif=exif)
    out = tmp_path / "upright.jpg"
    result = run(ConvertOptions(image=str(source), out=str(out), keep_metadata=True)).result
    assert (result["output"]["width"], result["output"]["height"]) == (20, 40)
    with Image.open(out) as image:
        assert image.getexif().get(0x0112) in (None, 1)


def test_animated_input_keeps_the_first_frame_with_a_warning(tmp_path: Path) -> None:
    source = tmp_path / "anim.gif"
    first = Image.new("RGB", (8, 8), (255, 0, 0))
    second = Image.new("RGB", (8, 8), (0, 0, 255))
    first.save(source, save_all=True, append_images=[second], duration=100, loop=0)
    out = tmp_path / "still.png"
    outcome = run(ConvertOptions(image=str(source), out=str(out)))
    assert [warning.code for warning in outcome.warnings] == [WarningCode.FIRST_FRAME_ONLY]
    with Image.open(out) as image:
        assert image.convert("RGB").getpixel((4, 4)) == (255, 0, 0)


def test_jpeg_drops_alpha_with_a_warning(tmp_path: Path) -> None:
    source = tmp_path / "clear.png"
    Image.new("RGBA", (8, 8), (0, 0, 0, 0)).save(source)
    outcome = run(ConvertOptions(image=str(source), out=str(tmp_path / "o.jpg")))
    assert [warning.code for warning in outcome.warnings] == [WarningCode.ALPHA_DROPPED]


def test_webp_dimension_limit(tmp_path: Path) -> None:
    source = tmp_path / "long.png"
    Image.new("L", (17_000, 2)).save(source)
    with pytest.raises(PeekpxError) as caught:
        run(ConvertOptions(image=str(source), out=str(tmp_path / "o.webp")))
    assert caught.value.error_code is ErrorCode.FORMAT_DIMENSION_LIMIT
    assert (
        run(
            ConvertOptions(image=str(source), out=str(tmp_path / "o.webp"), max_edge=16_000)
        ).result["output"]["width"]
        == 16_000
    )


@pytest.mark.parametrize(
    ("out", "options"),
    [
        ("o.jpg", {"lossless": True}),
        ("o.png", {"lossless": False}),
        ("o.png", {"quality": 0}),
        ("o.png", {"max_edge": 0}),
        ("o.gif", {}),
    ],
)
def test_bad_options_are_usage_errors(
    make_pattern: PatternFactory, tmp_path: Path, out: str, options: dict[str, object]
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(ConvertOptions(image=make_pattern(), out=str(tmp_path / out), **options))  # type: ignore[arg-type]
    assert caught.value.error_code is ErrorCode.USAGE_ERROR
