from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageChops, ImageDraw

from peekpx.core.regions import Region

CHANGED = 255


@dataclass(frozen=True)
class DifferenceMaps:
    mask: Image.Image
    largest_delta: Image.Image
    identical: bool
    changed_pixels: int
    compared_pixels: int


def threshold_table(threshold: int) -> list[int]:
    return [CHANGED if value > threshold else 0 for value in range(256)]


def largest_channel_difference(difference: Image.Image) -> Image.Image:
    channels = difference.split()
    largest = channels[0]
    for channel in channels[1:]:
        largest = ImageChops.lighter(largest, channel)
    return largest


def compute_difference(
    before: Image.Image, after: Image.Image, threshold: int, ignore: list[Region]
) -> DifferenceMaps:
    difference = ImageChops.difference(before.convert("RGBA"), after.convert("RGBA"))
    identical = difference.getbbox(alpha_only=False) is None
    largest = largest_channel_difference(difference)
    ignored_pixels = 0
    if ignore:
        ignored = Image.new("L", largest.size, 0)
        draw = ImageDraw.Draw(ignored)
        for region in ignore:
            draw.rectangle((region.x, region.y, region.right - 1, region.bottom - 1), fill=CHANGED)
            largest.paste(0, region.box())
        ignored_pixels = ignored.histogram()[CHANGED]
    mask = largest.point(threshold_table(threshold))
    return DifferenceMaps(
        mask=mask,
        largest_delta=largest,
        identical=identical,
        changed_pixels=mask.histogram()[CHANGED],
        compared_pixels=largest.width * largest.height - ignored_pixels,
    )
