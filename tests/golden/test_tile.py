from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.tile import TileOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError, WarningCode

PatternFactory = Callable[..., str]


def test_tiles_are_exact_crops_listed_in_row_major_order(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    source = make_pattern(size=(50, 30))
    out_dir = tmp_path / "tiles"
    outcome = run(TileOptions(image=source, out_dir=str(out_dir), size=20, overlap=4))
    result = outcome.result
    assert list(result) == [
        "source",
        "tile_size",
        "overlap",
        "columns",
        "rows",
        "out_dir",
        "tiles",
    ]
    assert (result["columns"], result["rows"]) == (3, 2)
    assert result["out_dir"] == str(out_dir)
    names = [Path(tile["path"]).name for tile in result["tiles"]]
    assert names == [
        "tile-r0-c0.png",
        "tile-r0-c1.png",
        "tile-r0-c2.png",
        "tile-r1-c0.png",
        "tile-r1-c1.png",
        "tile-r1-c2.png",
    ]
    with Image.open(source) as image:
        original = image.convert("RGB")
        for tile in result["tiles"]:
            region = tile["region"]
            box = (
                region["x"],
                region["y"],
                region["x"] + region["width"],
                region["y"] + region["height"],
            )
            with Image.open(tile["path"]) as written:
                assert written.convert("RGB").tobytes() == original.crop(box).tobytes()
            assert (tile["width"], tile["height"]) == (region["width"], region["height"])
    assert result["tiles"][2]["region"] == {"x": 32, "y": 0, "width": 18, "height": 20}
    assert sorted(path.name for path in out_dir.iterdir()) == sorted(names)


def test_small_image_gives_one_tile(make_pattern: PatternFactory, tmp_path: Path) -> None:
    result = run(TileOptions(image=make_pattern(), out_dir=str(tmp_path / "t"))).result
    assert len(result["tiles"]) == 1
    assert result["tile_size"] == 1024


def test_fit_profile_sets_the_tile_size(make_pattern: PatternFactory, tmp_path: Path) -> None:
    outcome = run(
        TileOptions(image=make_pattern(), out_dir=str(tmp_path / "t"), fit="anthropic-standard")
    )
    assert outcome.result["tile_size"] == 1092
    assert outcome.result["fit"]["fits"] is True
    assert outcome.warnings == []


def test_too_many_tiles_are_refused_before_writing(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    out_dir = tmp_path / "t"
    with pytest.raises(PeekpxError) as caught:
        run(
            TileOptions(
                image=make_pattern(size=(64, 48)),
                out_dir=str(out_dir),
                size=8,
                overlap=0,
                max_tiles=10,
            )
        )
    assert caught.value.error_code is ErrorCode.TOO_MANY_OUTPUTS
    assert caught.value.details == {"tiles": 48, "max_tiles": 10}
    assert not out_dir.exists()


def test_existing_tile_stops_the_run_before_any_write(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    out_dir = tmp_path / "t"
    out_dir.mkdir()
    (out_dir / "tile-r1-c1.png").write_bytes(b"keep")
    with pytest.raises(PeekpxError) as caught:
        run(
            TileOptions(image=make_pattern(size=(40, 40)), out_dir=str(out_dir), size=20, overlap=0)
        )
    assert caught.value.error_code is ErrorCode.OUTPUT_EXISTS
    assert sorted(path.name for path in out_dir.iterdir()) == ["tile-r1-c1.png"]


def test_overlap_of_half_the_size_is_a_usage_error(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(TileOptions(image=make_pattern(), out_dir=str(tmp_path / "t"), size=20, overlap=10))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_webp_tiles_are_lossless(make_pattern: PatternFactory, tmp_path: Path) -> None:
    source = make_pattern(size=(30, 30))
    result = run(
        TileOptions(image=source, out_dir=str(tmp_path / "t"), size=16, overlap=2, format="webp")
    ).result
    first = result["tiles"][0]
    assert first["path"].endswith("tile-r0-c0.webp")
    with Image.open(source) as image, Image.open(first["path"]) as written:
        assert (
            written.convert("RGB").tobytes() == image.convert("RGB").crop((0, 0, 16, 16)).tobytes()
        )


def test_unknown_tile_format_is_a_usage_error(make_pattern: PatternFactory, tmp_path: Path) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(TileOptions(image=make_pattern(), out_dir=str(tmp_path / "t"), format="jpg"))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_opencode_fit_warns_when_a_tile_is_too_large_to_send(tmp_path: Path) -> None:
    source = tmp_path / "noise.png"
    noise = Image.effect_noise((2000, 2000), 120).convert("RGB")
    noise.save(source)
    outcome = run(
        TileOptions(
            image=str(source),
            out_dir=str(tmp_path / "t"),
            fit="opencode-default",
            overlap=0,
            max_pixels=10_000_000,
        )
    )
    assert outcome.result["tile_size"] == 2000
    fits = outcome.result["fit"]["fits"]
    assert fits is (outcome.warnings == [])
    if not fits:
        assert outcome.warnings[0].code is WarningCode.EXCEEDS_FIT


def test_memory_budget_stops_tiling_before_decoding(
    make_pattern: PatternFactory, tmp_path: Path
) -> None:
    with pytest.raises(PeekpxError) as caught:
        run(TileOptions(image=make_pattern(), out_dir=str(tmp_path / "t"), memory_budget=10))
    assert caught.value.error_code is ErrorCode.MEMORY_LIMIT_EXCEEDED
