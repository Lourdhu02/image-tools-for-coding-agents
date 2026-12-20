from __future__ import annotations

from PIL import Image, ImageColor, ImageStat

from peekpx.core.errors import ErrorCode, PeekpxError

RGB = tuple[int, int, int]
BLACK: RGB = (0, 0, 0)
WHITE: RGB = (255, 255, 255)
MARK_PALETTE: tuple[RGB, ...] = (
    (255, 0, 0),
    (255, 0, 255),
    (0, 200, 255),
    (255, 200, 0),
    (0, 220, 0),
)
AUTO = "auto"
SAMPLE_SIDE = 256


def parse_colour(text: str) -> RGB | None:
    if text == AUTO:
        return None
    try:
        red, green, blue = ImageColor.getrgb(text)[:3]
    except ValueError:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"colour must be auto, a colour name or #rrggbb, got {text!r}",
        ) from None
    return (red, green, blue)


def mean_colour(image: Image.Image) -> RGB:
    sample = image.convert("RGB")
    if max(sample.size) > SAMPLE_SIDE:
        sample.thumbnail((SAMPLE_SIDE, SAMPLE_SIDE))
    red, green, blue = (round(value) for value in ImageStat.Stat(sample).mean[:3])
    return (red, green, blue)


def luminance(colour: RGB) -> float:
    red, green, blue = colour
    return 0.299 * red + 0.587 * green + 0.114 * blue


def line_and_outline(image: Image.Image, chosen: RGB | None) -> tuple[RGB, RGB]:
    if chosen is not None:
        return chosen, BLACK if luminance(chosen) >= 128 else WHITE
    if luminance(mean_colour(image)) < 128:
        return WHITE, BLACK
    return BLACK, WHITE


def contrasting_mark_colour(image: Image.Image) -> RGB:
    background = mean_colour(image)
    return max(
        MARK_PALETTE,
        key=lambda colour: sum((a - b) ** 2 for a, b in zip(colour, background, strict=True)),
    )
