from __future__ import annotations

import struct
import zlib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from PIL import Image, ImageDraw

ImageFactory = Callable[..., str]


def write_image(
    path: Path,
    *,
    size: tuple[int, int] = (16, 12),
    colour: Any = (255, 255, 255),
    mode: str = "RGB",
    rectangles: list[tuple[tuple[int, int, int, int], Any]] | None = None,
    exif_orientation: int | None = None,
    **save_options: Any,
) -> str:
    image = Image.new(mode, size, colour)
    if rectangles:
        draw = ImageDraw.Draw(image)
        for box, fill in rectangles:
            draw.rectangle(box, fill=fill)
    if exif_orientation is not None:
        exif = Image.Exif()
        exif[0x0112] = exif_orientation
        save_options["exif"] = exif
    image.save(path, **save_options)
    return str(path)


@pytest.fixture
def make_image(tmp_path: Path) -> ImageFactory:
    def factory(name: str = "image.png", **options: Any) -> str:
        return write_image(tmp_path / name, **options)

    return factory


def png_chunk(kind: bytes, data: bytes) -> bytes:
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def png_with_header_size(width: int, height: int) -> bytes:
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(b"IDAT", zlib.compress(b"\x00" * 16))
        + png_chunk(b"IEND", b"")
    )


@pytest.fixture
def make_png_header(tmp_path: Path) -> Callable[[int, int], str]:
    def factory(width: int, height: int) -> str:
        path = tmp_path / f"header-{width}x{height}.png"
        path.write_bytes(png_with_header_size(width, height))
        return str(path)

    return factory


CliResult = tuple[int, dict[str, Any], str]


@pytest.fixture
def run_cli() -> Callable[..., CliResult]:
    import io
    import json

    from peekpx.cli.main import main

    def runner(*arguments: str) -> CliResult:
        stdout = io.StringIO()
        stderr = io.StringIO()
        exit_code = main(list(arguments), stdout=stdout, stderr=stderr)
        text = stdout.getvalue()
        document = json.loads(text)
        assert text.count("\n") == len(json.dumps(document, indent=2).splitlines())
        return exit_code, document, stderr.getvalue()

    return runner


def pattern_image(size: tuple[int, int], mode: str = "RGB") -> Image.Image:
    width, height = size
    image = Image.new("RGB", size)
    image.putdata(
        [
            ((x * 7) % 256, (y * 11) % 256, (x + y) % 256)
            for y in range(height)
            for x in range(width)
        ]
    )
    return image.convert(mode)


@pytest.fixture
def make_pattern(tmp_path: Path) -> Callable[..., str]:
    def factory(
        name: str = "pattern.png", size: tuple[int, int] = (64, 48), **save_options: Any
    ) -> str:
        path = tmp_path / name
        pattern_image(size).save(path, **save_options)
        return str(path)

    return factory


def read_rgb(path: str | Path) -> Image.Image:
    with Image.open(path) as image:
        return image.convert("RGB").copy()
