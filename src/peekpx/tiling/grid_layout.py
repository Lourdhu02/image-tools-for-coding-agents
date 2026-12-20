from __future__ import annotations

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.core.regions import Region

AUTO_STEPS = (50, 100, 200, 250, 500, 1000)
MOST_LINES_ON_LONGEST_SIDE = 20


def choose_step(width: int, height: int) -> int:
    longest = max(width, height)
    for step in AUTO_STEPS:
        if longest // step <= MOST_LINES_ON_LONGEST_SIDE:
            return step
    return AUTO_STEPS[-1]


def validate_step(step: int) -> int:
    if step < 1:
        raise PeekpxError(ErrorCode.USAGE_ERROR, f"grid step must be at least 1, got {step}")
    return step


def line_positions(start: int, length: int, step: int) -> list[int]:
    first = -(-start // step) * step
    return list(range(first, start + length, step))


def grid_lines(region: Region, step: int) -> tuple[list[int], list[int]]:
    return (
        line_positions(region.x, region.width, step),
        line_positions(region.y, region.height, step),
    )
