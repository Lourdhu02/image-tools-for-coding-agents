from __future__ import annotations

from PIL import Image, ImageDraw

from peekpx.core.regions import Region
from peekpx.render.colours import RGB
from peekpx.render.fonts import draw_outlined_text, label_size_for, load_font, text_box

LABEL_MARGIN = 3


def draw_grid(
    image: Image.Image,
    region: Region,
    x_lines: list[int],
    y_lines: list[int],
    *,
    scale: int,
    line_colour: RGB,
    outline_colour: RGB,
    labels: bool,
) -> Image.Image:
    canvas = image.convert("RGBA" if "A" in image.getbands() else "RGB")
    draw = ImageDraw.Draw(canvas)
    width, height = canvas.size
    x_positions = [(value, (value - region.x) * scale) for value in x_lines]
    y_positions = [(value, (value - region.y) * scale) for value in y_lines]
    for _, position in x_positions:
        draw.line([(position, 0), (position, height - 1)], fill=outline_colour, width=3)
    for _, position in y_positions:
        draw.line([(0, position), (width - 1, position)], fill=outline_colour, width=3)
    for _, position in x_positions:
        draw.line([(position, 0), (position, height - 1)], fill=line_colour, width=1)
    for _, position in y_positions:
        draw.line([(0, position), (width - 1, position)], fill=line_colour, width=1)
    if not labels:
        return canvas
    font = load_font(label_size_for(width, height))
    for value, position in x_positions:
        text = str(value)
        _, top, _, bottom = text_box(draw, text, font)
        x = position + LABEL_MARGIN
        for y in (LABEL_MARGIN - top, height - bottom - LABEL_MARGIN):
            draw_outlined_text(draw, (x, y), text, font, line_colour, outline_colour)
    for value, position in y_positions:
        text = str(value)
        left, top, right, _ = text_box(draw, text, font)
        y = position + LABEL_MARGIN - top
        for x in (LABEL_MARGIN - left, width - right - LABEL_MARGIN):
            draw_outlined_text(draw, (x, y), text, font, line_colour, outline_colour)
    return canvas
