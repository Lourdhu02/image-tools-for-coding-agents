from __future__ import annotations

from PIL import Image, ImageDraw

from peekpx.diff.regions import ChangedRegion
from peekpx.render.colours import BLACK, RGB, WHITE
from peekpx.render.fonts import draw_outlined_text, label_size_for, load_font, text_box

CHANGED_COLOUR: RGB = (255, 0, 0)
BOX_COLOUR: RGB = (255, 0, 255)
FADED_TABLE = [170 + value // 3 for value in range(256)]


def draw_diff_image(
    after: Image.Image, mask: Image.Image, regions: list[ChangedRegion]
) -> Image.Image:
    faded = after.convert("L").point(FADED_TABLE)
    canvas = Image.merge("RGB", (faded, faded, faded))
    canvas.paste(CHANGED_COLOUR, (0, 0, *canvas.size), mask)
    draw = ImageDraw.Draw(canvas)
    font = load_font(label_size_for(*canvas.size))
    for identifier, changed in enumerate(regions, start=1):
        region = changed.region
        draw.rectangle(
            (region.x - 1, region.y - 1, region.right, region.bottom), outline=BOX_COLOUR, width=2
        )
        text = str(identifier)
        left, top, _, bottom = text_box(draw, text, font)
        x = max(0, region.x - left)
        y = region.y - (bottom - top) - 4
        if y < 0:
            y = region.bottom + 2
        draw_outlined_text(draw, (x, y - top), text, font, WHITE, BLACK)
    return canvas
