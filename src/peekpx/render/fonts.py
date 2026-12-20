from __future__ import annotations

from PIL import ImageDraw, ImageFont, features

Font = ImageFont.ImageFont | ImageFont.FreeTypeFont
SMALLEST_LABEL_SIZE = 12
LABEL_SIZE_DIVISOR = 80


def load_font(size: int) -> Font:
    return ImageFont.load_default(size=size)


def font_available() -> bool:
    return bool(features.check("freetype2"))


def font_source() -> str:
    return "pillow"


def label_size_for(width: int, height: int) -> int:
    return max(SMALLEST_LABEL_SIZE, max(width, height) // LABEL_SIZE_DIVISOR)


OUTLINE_WIDTH = 2


def text_box(draw: ImageDraw.ImageDraw, text: str, font: Font) -> tuple[int, int, int, int]:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font, stroke_width=OUTLINE_WIDTH)
    return int(left), int(top), int(right), int(bottom)


def draw_outlined_text(
    draw: ImageDraw.ImageDraw,
    position: tuple[int, int],
    text: str,
    font: Font,
    fill: tuple[int, int, int],
    outline: tuple[int, int, int],
) -> None:
    draw.text(position, text, font=font, fill=fill, stroke_width=OUTLINE_WIDTH, stroke_fill=outline)
