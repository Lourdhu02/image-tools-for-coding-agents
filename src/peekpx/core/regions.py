from __future__ import annotations

from dataclasses import dataclass

from peekpx.core.errors import ErrorCode, PeekpxError


@dataclass(frozen=True)
class Region:
    x: int
    y: int
    width: int
    height: int

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def bottom(self) -> int:
        return self.y + self.height

    @property
    def area(self) -> int:
        return self.width * self.height

    def box(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.right, self.bottom)

    def to_json(self) -> dict[str, int]:
        return {"x": self.x, "y": self.y, "width": self.width, "height": self.height}

    def fits_within(self, image_width: int, image_height: int) -> bool:
        return self.right <= image_width and self.bottom <= image_height

    def intersection(self, other: Region) -> Region | None:
        left = max(self.x, other.x)
        top = max(self.y, other.y)
        right = min(self.right, other.right)
        bottom = min(self.bottom, other.bottom)
        if right <= left or bottom <= top:
            return None
        return Region(left, top, right - left, bottom - top)


def parse_integers(text: str, count: int, what: str) -> list[int]:
    parts = [part.strip() for part in text.split(",")]
    if len(parts) != count:
        raise PeekpxError(
            ErrorCode.INVALID_REGION,
            f"{what} must be {count} comma-separated integers, got {text!r}",
        )
    values: list[int] = []
    for part in parts:
        try:
            values.append(int(part))
        except ValueError:
            raise PeekpxError(
                ErrorCode.INVALID_REGION, f"{what} has a value that is not an integer: {text!r}"
            ) from None
    if any(value < 0 for value in values):
        raise PeekpxError(ErrorCode.INVALID_REGION, f"{what} has a negative value: {text!r}")
    return values


def parse_region(text: str) -> Region:
    x, y, width, height = parse_integers(text, 4, "region X,Y,W,H")
    if width < 1 or height < 1:
        raise PeekpxError(
            ErrorCode.INVALID_REGION, f"region width and height must be at least 1: {text!r}"
        )
    return Region(x, y, width, height)


def parse_point(text: str) -> tuple[int, int]:
    x, y = parse_integers(text, 2, "point X,Y")
    return (x, y)


def split_label(text: str) -> tuple[str, str | None]:
    head, separator, label = text.partition(":")
    if not separator:
        return head, None
    return head, label


def place_region(region: Region, image_width: int, image_height: int, clip: bool) -> Region:
    if region.fits_within(image_width, image_height):
        return region
    whole = Region(0, 0, image_width, image_height)
    clipped = region.intersection(whole)
    if clip and clipped is not None:
        return clipped
    raise PeekpxError(
        ErrorCode.REGION_OUT_OF_BOUNDS,
        f"region {region.x},{region.y},{region.width},{region.height} extends past the "
        f"{image_width} x {image_height} image",
        {"region": region.to_json(), "image": {"width": image_width, "height": image_height}},
    )
