from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.zoom import ZoomOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode
from peekpx.core.regions import Region

PatternFactory = Callable[..., str]


def crop_of(path: str, box: tuple[int, int, int, int]) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").crop(box)


def written(path: str | Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def test_zoom_copies_the_region_exactly(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(64, 48))
    out = tmp_path / "crop.png"
    outcome = run(ZoomOptions(image=source, region=Region(10, 5, 20, 12), out=str(out)))
    assert written(out).tobytes() == crop_of(source, (10, 5, 30, 17)).tobytes()
    result = outcome.result
    assert list(result) == ["source", "region", "clipped", "scale", "output"]
    assert result["region"] == {"x": 10, "y": 5, "width": 20, "height": 12}
    assert result["clipped"] is False
    assert result["scale"] == 1
    assert result["output"]["path"] == str(out)
    assert (result["output"]["width"], result["output"]["height"]) == (20, 12)
    assert outcome.warnings == []


def test_zoom_scales_with_nearest_neighbour(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(16, 16))
    out = tmp_path / "big.png"
    run(ZoomOptions(image=source, region=Region(2, 3, 4, 5), out=str(out), scale=3))
    enlarged = written(out)
    original = crop_of(source, (2, 3, 6, 8))
    assert enlarged.size == (12, 15)
    for output_y in range(15):
        for output_x in range(12):
            assert enlarged.getpixel((output_x, output_y)) == original.getpixel(
                (output_x // 3, output_y // 3)
            )


def test_zoom_writes_lossless_webp(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(32, 32))
    out = tmp_path / "crop.webp"
    outcome = run(ZoomOptions(image=source, region=Region(0, 0, 32, 32), out=str(out)))
    assert outcome.result["output"]["format"] == "WEBP"
    assert written(out).tobytes() == crop_of(source, (0, 0, 32, 32)).tobytes()


def test_zoom_clips_when_asked(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(20, 20))
    outcome = run(
        ZoomOptions(
            image=source, region=Region(15, 15, 10, 10), out=str(tmp_path / "c.png"), clip=True
        )
    )
    assert outcome.result["region"] == {"x": 15, "y": 15, "width": 5, "height": 5}
    assert outcome.result["clipped"] is True


def test_zoom_refuses_region_past_edge(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(20, 20))
    with pytest.raises(PeekpxError) as caught:
        run(ZoomOptions(image=source, region=Region(15, 15, 10, 10), out=str(tmp_path / "c.png")))
    assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS
    assert not (tmp_path / "c.png").exists()


@pytest.mark.parametrize("scale", [0, 9])
def test_zoom_scale_outside_range_is_a_usage_error(
    make_pattern: PatternFactory, tmp_path: Path, scale: int
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(
            ZoomOptions(
                image=make_pattern(),
                region=Region(0, 0, 2, 2),
                out=str(tmp_path / "c.png"),
                scale=scale,
            )
        )
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_zoom_refuses_to_overwrite_without_force(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    out = tmp_path / "c.png"
    out.write_bytes(b"keep")
    options = ZoomOptions(image=make_pattern(), region=Region(0, 0, 2, 2), out=str(out))
    with pytest.raises(PeekpxError) as caught:
        run(options)
    assert caught.value.error_code is ErrorCode.OUTPUT_EXISTS
    assert out.read_bytes() == b"keep"


def test_zoom_overwrites_with_force(make_pattern: PatternFactory, tmp_path: Path) -> None:
    out = tmp_path / "c.png"
    out.write_bytes(b"old")
    run(ZoomOptions(image=make_pattern(), region=Region(0, 0, 2, 2), out=str(out), force=True))
    assert written(out).size == (2, 2)


def test_zoom_fit_check_warns_when_the_crop_will_be_resized(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    source = make_pattern(size=(400, 100))
    outcome = run(
        ZoomOptions(
            image=source,
            region=Region(0, 0, 400, 100),
            out=str(tmp_path / "c.png"),
            scale=5,
            fit="anthropic-standard",
        )
    )
    assert outcome.result["fit"]["fits"] is False
    assert outcome.result["fit"]["resized_width"] == 1568
    assert [warning.code for warning in outcome.warnings] == [WarningCode.EXCEEDS_FIT]


def test_zoom_fit_check_passes_for_small_crop(make_pattern: PatternFactory, tmp_path: Path) -> None:
    outcome = run(
        ZoomOptions(
            image=make_pattern(),
            region=Region(0, 0, 10, 10),
            out=str(tmp_path / "c.png"),
            fit="openai-high",
        )
    )
    assert outcome.result["fit"]["fits"] is True
    assert outcome.warnings == []


def test_zoom_region_refers_to_oriented_pixels(tmp_path: Path) -> None:
    stored = Image.new("RGB", (40, 20), (255, 255, 255))
    stored.paste((255, 0, 0), (0, 0, 10, 20))
    exif = Image.Exif()
    exif[0x0112] = 6
    source = tmp_path / "turned.png"
    stored.save(source, exif=exif)
    out = tmp_path / "top.png"
    outcome = run(ZoomOptions(image=str(source), region=Region(0, 0, 20, 10), out=str(out)))
    assert outcome.result["source"]["orientation_applied"] is True
    assert written(out).getpixel((5, 5)) == (255, 0, 0)


def test_zoom_grid_lines_sit_at_source_coordinates(tmp_path: Path) -> None:
    source = tmp_path / "white.png"
    Image.new("RGB", (300, 200), (255, 255, 255)).save(source)
    out = tmp_path / "grid.png"
    run(
        ZoomOptions(
            image=str(source), region=Region(40, 40, 120, 120), out=str(out), scale=2, grid=50
        )
    )
    image = written(out)
    assert image.size == (240, 240)
    assert image.getpixel((20, 120)) == (0, 0, 0)
    assert image.getpixel((120, 120)) == (0, 0, 0)
    assert image.getpixel((220, 120)) == (0, 0, 0)
    assert image.getpixel((70, 100)) == (255, 255, 255)


def test_zoom_memory_estimate_includes_the_enlarged_output(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(
            ZoomOptions(
                image=make_pattern(size=(64, 48)),
                region=Region(0, 0, 64, 48),
                out=str(tmp_path / "c.png"),
                scale=8,
                memory_budget=100_000,
            )
        )
    assert caught.value.error_code is ErrorCode.MEMORY_LIMIT_EXCEEDED


def test_zoom_webp_dimension_limit(make_pattern: PatternFactory, tmp_path: Path) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(
            ZoomOptions(
                image=make_pattern(size=(2100, 4)),
                region=Region(0, 0, 2100, 4),
                out=str(tmp_path / "c.webp"),
                scale=8,
            )
        )
    assert caught.value.error_code is ErrorCode.FORMAT_DIMENSION_LIMIT
