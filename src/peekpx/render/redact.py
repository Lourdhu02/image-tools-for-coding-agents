from __future__ import annotations

from PIL import Image, ImageFilter

from peekpx.core.regions import Region

FILL = "fill"
PIXELATE = "pixelate"
GAUSSIAN = "gaussian"
METHODS = (FILL, PIXELATE, GAUSSIAN)
FILL_COLOUR = (0, 0, 0)


def pixelated(part: Image.Image, block: int) -> Image.Image:
    small = (max(1, part.width // block), max(1, part.height // block))
    return part.resize(small, Image.Resampling.BOX).resize(part.size, Image.Resampling.NEAREST)


def hide_regions(
    image: Image.Image, regions: list[Region], method: str, strength: int
) -> Image.Image:
    canvas = image.convert("RGBA" if "A" in image.getbands() else "RGB")
    for region in regions:
        if method == FILL:
            fill = (*FILL_COLOUR, 255) if canvas.mode == "RGBA" else FILL_COLOUR
            canvas.paste(fill, region.box())
            continue
        part = canvas.crop(region.box())
        if method == PIXELATE:
            hidden = pixelated(part, strength)
        else:
            hidden = part.filter(ImageFilter.GaussianBlur(radius=strength))
        canvas.paste(hidden, (region.x, region.y))
    return canvas
