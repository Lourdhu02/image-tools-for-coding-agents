from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageDraw

from peekpx.core.regions import Region
from peekpx.render.colours import RGB, WHITE
from peekpx.render.fonts import Font, load_font, text_box

SHEET_BACKGROUND: RGB = (255, 255, 255)
LABEL_COLOUR: RGB = (20, 20, 20)
LABEL_PADDING = 8
SMALLEST_LABEL_SIZE = 12
LABEL_SIZE_DIVISOR = 24


@dataclass(frozen=True)
class SheetCell:
    thumbnail: Image.Image
    region: Region
    label: str | None
    label_origin: tuple[int, int]


def label_font_size(cell: int) -> int:
    return max(SMALLEST_LABEL_SIZE, cell // LABEL_SIZE_DIVISOR)


def label_strip_height(cell: int, labelled: bool) -> int:
    return label_font_size(cell) + LABEL_PADDING if labelled else 0


def flatten(image: Image.Image) -> Image.Image:
    if "A" not in image.getbands() and "transparency" not in image.info:
        return image.convert("RGB")
    rgba = image.convert("RGBA")
    background = Image.new("RGB", rgba.size, WHITE)
    background.paste(rgba, mask=rgba.getchannel("A"))
    return background


def fitted_label(draw: ImageDraw.ImageDraw, text: str, font: Font, width: int) -> str:
    candidate = text
    while candidate and text_box(draw, candidate, font)[2] > width:
        candidate = candidate[:-1]
    return candidate


def assemble_sheet(size: tuple[int, int], cell: int, cells: list[SheetCell]) -> Image.Image:
    sheet = Image.new("RGB", size, SHEET_BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    font = load_font(label_font_size(cell))
    for item in cells:
        sheet.paste(flatten(item.thumbnail), (item.region.x, item.region.y))
        if item.label:
            text = fitted_label(draw, item.label, font, cell)
            _, top, _, _ = text_box(draw, text, font)
            x, y = item.label_origin
            draw.text((x, y + LABEL_PADDING // 2 - top), text, font=font, fill=LABEL_COLOUR)
    return sheet
