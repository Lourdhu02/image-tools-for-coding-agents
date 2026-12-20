from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from peekpx.commands.grid import GridOptions, run
from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import Region


def solid(tmp_path: Path, size: tuple[int, int], colour: tuple[int, int, int]) -> str:
    path = tmp_path / "solid.png"
    Image.new("RGB", size, colour).save(path)
    return str(path)


def read(path: str) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").copy()


def test_grid_reports_lines_in_source_coordinates(tmp_path: Path) -> None:
    source = solid(tmp_path, (1440, 900), (255, 255, 255))
    out = tmp_path / "grid.png"
    result = run(GridOptions(image=source, out=str(out))).result
    assert list(result) == ["source", "region", "step", "x_lines", "y_lines", "output"]
    assert result["step"] == 100
    assert result["x_lines"] == list(range(0, 1440, 100))
    assert result["y_lines"] == list(range(0, 900, 100))
    assert result["region"] == {"x": 0, "y": 0, "width": 1440, "height": 900}
    assert (result["output"]["width"], result["output"]["height"]) == (1440, 900)


def test_grid_lines_are_dark_on_light_images_and_light_on_dark(tmp_path: Path) -> None:
    light = solid(tmp_path, (400, 300), (250, 250, 250))
    out = tmp_path / "light.png"
    run(GridOptions(image=light, out=str(out), step=100, labels="none"))
    drawn = read(str(out))
    assert drawn.getpixel((100, 150)) == (0, 0, 0)
    assert drawn.getpixel((101, 150)) == (255, 255, 255)
    assert drawn.getpixel((150, 150)) == (250, 250, 250)
    dark_dir = tmp_path / "dark"
    dark_dir.mkdir()
    dark = solid(dark_dir, (400, 300), (5, 5, 5))
    out_dark = tmp_path / "dark.png"
    run(GridOptions(image=dark, out=str(out_dark), step=100, labels="none"))
    assert read(str(out_dark)).getpixel((200, 10)) == (255, 255, 255)


def test_grid_on_a_region_is_labelled_in_source_coordinates(tmp_path: Path) -> None:
    source = solid(tmp_path, (1000, 1000), (255, 255, 255))
    out = tmp_path / "part.png"
    result = run(
        GridOptions(image=source, out=str(out), region=Region(130, 260, 300, 200), step=50)
    ).result
    assert result["x_lines"] == [150, 200, 250, 300, 350, 400]
    assert result["y_lines"] == [300, 350, 400, 450]
    drawn = read(str(out))
    assert drawn.size == (300, 200)
    assert drawn.getpixel((20, 100)) == (0, 0, 0)


def test_grid_labels_are_drawn_near_the_edges(tmp_path: Path) -> None:
    source = solid(tmp_path, (600, 400), (255, 255, 255))
    labelled = tmp_path / "labelled.png"
    plain = tmp_path / "plain.png"
    run(GridOptions(image=source, out=str(labelled), step=100))
    run(GridOptions(image=source, out=str(plain), step=100, labels="none"))
    with_labels = read(str(labelled))
    without_labels = read(str(plain))
    top_strip = (105, 0, 195, 20)
    assert with_labels.crop(top_strip).tobytes() != without_labels.crop(top_strip).tobytes()
    middle = (120, 120, 180, 180)
    assert with_labels.crop(middle).tobytes() == without_labels.crop(middle).tobytes()


def test_grid_uses_a_chosen_colour(tmp_path: Path) -> None:
    source = solid(tmp_path, (300, 300), (255, 255, 255))
    out = tmp_path / "red.png"
    run(GridOptions(image=source, out=str(out), step=100, labels="none", colour="#ff0000"))
    assert read(str(out)).getpixel((100, 50)) == (255, 0, 0)


def test_grid_rejects_a_bad_colour(tmp_path: Path) -> None:
    source = solid(tmp_path, (10, 10), (0, 0, 0))
    with pytest.raises(PeekpxError) as caught:
        run(GridOptions(image=source, out=str(tmp_path / "g.png"), colour="not-a-colour"))
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


def test_grid_region_past_the_edge_is_refused(tmp_path: Path) -> None:
    source = solid(tmp_path, (100, 100), (0, 0, 0))
    with pytest.raises(PeekpxError) as caught:
        run(GridOptions(image=source, out=str(tmp_path / "g.png"), region=Region(50, 50, 60, 10)))
    assert caught.value.error_code is ErrorCode.REGION_OUT_OF_BOUNDS


def test_grid_keeps_transparency(tmp_path: Path) -> None:
    source = tmp_path / "clear.png"
    Image.new("RGBA", (200, 200), (0, 0, 0, 0)).save(source)
    out = tmp_path / "grid.png"
    run(GridOptions(image=str(source), out=str(out), step=100, labels="none"))
    with Image.open(out) as written:
        assert written.mode == "RGBA"
        assert written.getpixel((50, 50)) == (0, 0, 0, 0)
