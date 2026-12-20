from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.blur import BlurOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode
from peekpx.core.regions import Region

PatternFactory = Callable[..., str]


def read(path: Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def test_fill_replaces_the_region_with_black(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(40, 30))
    out = tmp_path / "safe.png"
    outcome = run(BlurOptions(image=source, out=str(out), regions=[Region(5, 5, 10, 4)]))
    hidden = read(out)
    original = read(Path(source))
    assert hidden.crop((5, 5, 15, 9)).getcolors() == [(40, (0, 0, 0))]
    assert hidden.crop((0, 10, 40, 30)).tobytes() == original.crop((0, 10, 40, 30)).tobytes()
    assert list(outcome.result) == ["source", "regions", "method", "output", "metadata_stripped"]
    assert outcome.result["method"] == "fill"
    assert outcome.result["metadata_stripped"] is True


def test_pixelate_makes_uniform_blocks(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(32, 32))
    out = tmp_path / "p.png"
    run(
        BlurOptions(
            image=source,
            out=str(out),
            regions=[Region(0, 0, 16, 16)],
            method="pixelate",
            strength=8,
        )
    )
    block = read(out).crop((0, 0, 8, 8))
    colours = block.getcolors()
    assert colours is not None
    assert len(colours) == 1


def test_gaussian_changes_only_the_region(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(32, 32))
    out = tmp_path / "g.png"
    run(
        BlurOptions(
            image=source,
            out=str(out),
            regions=[Region(8, 8, 16, 16)],
            method="gaussian",
            strength=3,
        )
    )
    hidden = read(out)
    original = read(Path(source))
    assert hidden.crop((8, 8, 24, 24)).tobytes() != original.crop((8, 8, 24, 24)).tobytes()
    assert hidden.crop((0, 0, 32, 8)).tobytes() == original.crop((0, 0, 32, 8)).tobytes()


def test_clip_option_clips_regions(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(20, 20))
    outcome = run(
        BlurOptions(
            image=source, out=str(tmp_path / "c.png"), regions=[Region(15, 0, 10, 5)], clip=True
        )
    )
    assert outcome.result["regions"] == [{"x": 15, "y": 0, "width": 5, "height": 5}]
    with pytest.raises(PeekpxError) as caught:
        run(BlurOptions(image=source, out=str(tmp_path / "d.png"), regions=[Region(15, 0, 10, 5)]))
    assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS


def test_writing_over_the_input_needs_force(make_pattern: PatternFactory) -> None:
    source = make_pattern(size=(10, 10))
    options = BlurOptions(image=source, out=source, regions=[Region(0, 0, 2, 2)])
    with pytest.raises(PeekpxError) as caught:
        run(options)
    assert caught.value.error_code is ErrorCode.OUTPUT_EXISTS
    run(BlurOptions(image=source, out=source, regions=[Region(0, 0, 2, 2)], force=True))
    assert read(Path(source)).getpixel((0, 0)) == (0, 0, 0)


def test_metadata_is_stripped(tmp_path: Path) -> None:
    source = tmp_path / "gps.jpg"
    exif = Image.Exif()
    exif[0x010F] = "Maker"
    Image.new("RGB", (20, 20), (90, 90, 90)).save(source, exif=exif)
    out = tmp_path / "safe.jpg"
    run(BlurOptions(image=str(source), out=str(out), regions=[Region(0, 0, 5, 5)]))
    with Image.open(out) as written:
        assert len(written.getexif()) == 0


def test_jpeg_output_of_transparent_input_warns(tmp_path: Path) -> None:
    source = tmp_path / "clear.png"
    Image.new("RGBA", (10, 10), (0, 0, 0, 0)).save(source)
    outcome = run(
        BlurOptions(image=str(source), out=str(tmp_path / "o.jpg"), regions=[Region(0, 0, 1, 1)])
    )
    assert [warning.code for warning in outcome.warnings] == [WarningCode.ALPHA_DROPPED]


@pytest.mark.parametrize(
    ("method", "strength", "regions"),
    [("smudge", 16, [Region(0, 0, 1, 1)]), ("fill", 0, [Region(0, 0, 1, 1)]), ("fill", 16, [])],
)
def test_bad_options_are_usage_errors(
    make_pattern: PatternFactory, tmp_path: Path, method: str, strength: int, regions: list[Region]
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(
            BlurOptions(
                image=make_pattern(),
                out=str(tmp_path / "o.png"),
                regions=regions,
                method=method,
                strength=strength,
            )
        )
    assert caught.value.error_code is ErrorCode.USAGE_ERROR
