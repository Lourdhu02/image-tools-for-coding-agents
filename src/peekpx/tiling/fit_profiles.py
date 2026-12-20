from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum
from typing import Any

from peekpx.core.errors import CommandWarning, ErrorCode, PeekpxError, WarningCode

PROFILES_CHECKED_ON = "2026-12-18"
NO_PROFILE = "none"


class ProfileKind(Enum):
    PATCH_BUDGET = "patch_budget"
    TILES = "tiles"
    LONG_EDGE = "long_edge"
    NONE = "none"


@dataclass(frozen=True)
class FitProfile:
    name: str
    kind: ProfileKind
    source: str
    longest_side: int | None = None
    patch_size: int | None = None
    patch_budget: int | None = None
    tile_size: int | None = None
    tokens_per_tile: int | None = None
    small_image_side: int | None = None
    encoded_byte_budget: int | None = None


PROFILES: tuple[FitProfile, ...] = (
    FitProfile(
        name="anthropic-standard",
        kind=ProfileKind.PATCH_BUDGET,
        source="https://platform.claude.com/docs/en/build-with-claude/vision",
        longest_side=1568,
        patch_size=28,
        patch_budget=1568,
    ),
    FitProfile(
        name="anthropic-high",
        kind=ProfileKind.PATCH_BUDGET,
        source="https://platform.claude.com/docs/en/build-with-claude/vision",
        longest_side=2576,
        patch_size=28,
        patch_budget=4784,
    ),
    FitProfile(
        name="openai-high",
        kind=ProfileKind.PATCH_BUDGET,
        source="https://developers.openai.com/api/docs/guides/images-vision",
        longest_side=2048,
        patch_size=32,
        patch_budget=2500,
    ),
    FitProfile(
        name="openai-original",
        kind=ProfileKind.PATCH_BUDGET,
        source="https://developers.openai.com/api/docs/guides/images-vision",
        longest_side=6000,
        patch_size=32,
        patch_budget=10000,
    ),
    FitProfile(
        name="gemini",
        kind=ProfileKind.TILES,
        source="https://aistudio.google.com/docs/image-understanding",
        tile_size=768,
        tokens_per_tile=258,
        small_image_side=384,
    ),
    FitProfile(
        name="opencode-default",
        kind=ProfileKind.LONG_EDGE,
        source="https://opencode.ai/docs/attachments.md",
        longest_side=2000,
        encoded_byte_budget=5 * 1024 * 1024,
    ),
    FitProfile(name=NO_PROFILE, kind=ProfileKind.NONE, source=""),
)

PROFILES_BY_NAME = {profile.name: profile for profile in PROFILES}
PROFILE_NAMES = tuple(profile.name for profile in PROFILES)
REPORTED_PROFILE_NAMES = tuple(name for name in PROFILE_NAMES if name != NO_PROFILE)


@dataclass(frozen=True)
class FitCheck:
    profile: str
    fits: bool
    width: int
    height: int
    resized_width: int
    resized_height: int
    estimated_tokens: int | None

    @property
    def scale(self) -> float:
        return round(self.resized_width / self.width, 4)

    def to_json(self) -> dict[str, Any]:
        return {
            "profile": self.profile,
            "fits": self.fits,
            "resized_width": self.resized_width,
            "resized_height": self.resized_height,
            "scale": self.scale,
            "estimated_tokens": self.estimated_tokens,
        }


def get_profile(name: str) -> FitProfile:
    profile = PROFILES_BY_NAME.get(name)
    if profile is None:
        raise PeekpxError(
            ErrorCode.USAGE_ERROR,
            f"unknown fit profile {name!r}; choose from {', '.join(PROFILE_NAMES)}",
        )
    return profile


def ceiling_division(numerator: int, denominator: int) -> int:
    return -(-numerator // denominator)


def patch_count(width: int, height: int, patch_size: int) -> int:
    return ceiling_division(width, patch_size) * ceiling_division(height, patch_size)


def rounded_ratio(value: int, numerator: int, denominator: int) -> int:
    return max(1, (2 * value * numerator + denominator) // (2 * denominator))


def scaled_to_long_side(width: int, height: int, long_side: int) -> tuple[int, int]:
    if width >= height:
        return long_side, rounded_ratio(long_side, height, width)
    return rounded_ratio(long_side, width, height), long_side


def fits_patch_budget(width: int, height: int, profile: FitProfile) -> bool:
    assert profile.longest_side is not None
    assert profile.patch_size is not None
    assert profile.patch_budget is not None
    return (
        max(width, height) <= profile.longest_side
        and patch_count(width, height, profile.patch_size) <= profile.patch_budget
    )


def resize_for_patch_budget(width: int, height: int, profile: FitProfile) -> tuple[int, int]:
    assert profile.longest_side is not None
    if fits_patch_budget(width, height, profile):
        return width, height
    assert profile.patch_size is not None
    assert profile.patch_budget is not None
    budget_area = profile.patch_budget * profile.patch_size * profile.patch_size
    budget_long_side = math.isqrt(budget_area * max(width, height) ** 2 // (width * height))
    long_side = min(max(width, height), profile.longest_side, budget_long_side + profile.patch_size)
    while long_side > 1:
        candidate = scaled_to_long_side(width, height, long_side)
        if fits_patch_budget(*candidate, profile):
            return candidate
        long_side -= 1
    return scaled_to_long_side(width, height, 1)


def base64_length(byte_count: int) -> int:
    return 4 * ceiling_division(byte_count, 3)


def check_fit(
    profile: FitProfile, width: int, height: int, file_bytes: int | None = None
) -> FitCheck:
    if profile.kind is ProfileKind.PATCH_BUDGET:
        assert profile.patch_size is not None
        resized_width, resized_height = resize_for_patch_budget(width, height, profile)
        return FitCheck(
            profile.name,
            (resized_width, resized_height) == (width, height),
            width,
            height,
            resized_width,
            resized_height,
            patch_count(resized_width, resized_height, profile.patch_size),
        )
    if profile.kind is ProfileKind.TILES:
        assert profile.tile_size is not None
        assert profile.tokens_per_tile is not None
        assert profile.small_image_side is not None
        tiles = ceiling_division(width, profile.tile_size) * ceiling_division(
            height, profile.tile_size
        )
        small = width <= profile.small_image_side and height <= profile.small_image_side
        tokens = profile.tokens_per_tile if small else profile.tokens_per_tile * tiles
        return FitCheck(profile.name, tiles == 1, width, height, width, height, tokens)
    if profile.kind is ProfileKind.LONG_EDGE:
        assert profile.longest_side is not None
        assert profile.encoded_byte_budget is not None
        if max(width, height) > profile.longest_side:
            resized_width, resized_height = scaled_to_long_side(width, height, profile.longest_side)
        else:
            resized_width, resized_height = width, height
        within_bytes = (
            file_bytes is None or base64_length(file_bytes) <= profile.encoded_byte_budget
        )
        fits = (resized_width, resized_height) == (width, height) and within_bytes
        return FitCheck(profile.name, fits, width, height, resized_width, resized_height, None)
    return FitCheck(profile.name, True, width, height, width, height, None)


def check_all_profiles(width: int, height: int, file_bytes: int | None = None) -> list[FitCheck]:
    return [
        check_fit(PROFILES_BY_NAME[name], width, height, file_bytes)
        for name in REPORTED_PROFILE_NAMES
    ]


def largest_square_that_fits(profile: FitProfile, ceiling: int = 16_383) -> int | None:
    if profile.kind is ProfileKind.NONE:
        return None
    if profile.kind is ProfileKind.TILES:
        assert profile.tile_size is not None
        return profile.tile_size
    side = min(ceiling, profile.longest_side or ceiling)
    if profile.kind is ProfileKind.PATCH_BUDGET:
        assert profile.patch_size is not None
        assert profile.patch_budget is not None
        side = min(side, math.isqrt(profile.patch_budget) * profile.patch_size)
    while side > 1 and not check_fit(profile, side, side).fits:
        side -= 1
    return side


def exceeds_fit_warnings(check: FitCheck, what: str) -> list[CommandWarning]:
    if check.fits:
        return []
    return [
        CommandWarning(
            WarningCode.EXCEEDS_FIT,
            f"{what} will be resized by {check.profile} to "
            f"{check.resized_width} x {check.resized_height}",
        )
    ]
