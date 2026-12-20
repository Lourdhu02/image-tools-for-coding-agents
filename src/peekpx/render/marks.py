from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageDraw

from peekpx.core.regions import Region
from peekpx.render.colours import BLACK, RGB, WHITE, luminance
from peekpx.render.fonts import Font, label_size_for, load_font, text_box

LABEL_GAP = 2
LABEL_PADDING = 3


@dataclass(frozen=True)
class BoxMark:
    region: Region
    label: str | None


@dataclass(frozen=True)
class PointMark:
    x: int
    y: int
    label: str | None


Mark = BoxMark | PointMark


def draw_label(
    draw: ImageDraw.ImageDraw,
    anchor: tuple[int, int],
    below: tuple[int, int],
    text: str,
    font: Font,
    colour: RGB,
    canvas_width: int,
) -> None:
    left, top, right, bottom = text_box(draw, text, font)
    width = right - left + 2 * LABEL_PADDING
    height = bottom - top + 2 * LABEL_PADDING
    x, y = anchor[0], anchor[1] - height
    if y < 0:
        x, y = below
    x = max(0, min(x, canvas_width - width))
    draw.rectangle((x, y, x + width - 1, y + height - 1), fill=colour)
    text_colour = BLACK if luminance(colour) >= 128 else WHITE
    draw.text(
        (x + LABEL_PADDING - left, y + LABEL_PADDING - top), text, font=font, fill=text_colour
    )


def draw_marks(image: Image.Image, marks: list[Mark], colour: RGB, line_width: int) -> Image.Image:
    canvas = image.convert("RGBA" if "A" in image.getbands() else "RGB")
    draw = ImageDraw.Draw(canvas)
    font = load_font(label_size_for(*canvas.size))
    for mark in marks:
        if isinstance(mark, BoxMark):
            region = mark.region
            draw.rectangle(
                (
                    region.x - line_width,
                    region.y - line_width,
                    region.right - 1 + line_width,
                    region.bottom - 1 + line_width,
                ),
                outline=colour,
                width=line_width,
            )
            if mark.label:
                draw_label(
                    draw,
                    (region.x - line_width, region.y - line_width - LABEL_GAP),
                    (region.x - line_width, region.bottom + line_width + LABEL_GAP),
                    mark.label,
                    font,
                    colour,
                    canvas.width,
                )
        else:
            radius = max(6, 3 * line_width)
            draw.ellipse(
                (mark.x - radius, mark.y - radius, mark.x + radius, mark.y + radius),
                outline=colour,
                width=line_width,
            )
            draw.line([(mark.x - radius, mark.y), (mark.x + radius, mark.y)], fill=colour, width=1)
            draw.line([(mark.x, mark.y - radius), (mark.x, mark.y + radius)], fill=colour, width=1)
            if mark.label:
                draw_label(
                    draw,
                    (mark.x + radius + LABEL_GAP, mark.y - radius),
                    (mark.x + radius + LABEL_GAP, mark.y + radius + LABEL_GAP),
                    mark.label,
                    font,
                    colour,
                    canvas.width,
                )
    return canvas
