from __future__ import annotations

import pytest

from peekpx.core.errors import ErrorCode, PeekpxError
from peekpx.tiling.fit_profiles import (
    PROFILE_NAMES,
    REPORTED_PROFILE_NAMES,
    check_all_profiles,
    check_fit,
    get_profile,
    largest_square_that_fits,
    patch_count,
)


def test_anthropic_standard_matches_the_documented_example() -> None:
    check = check_fit(get_profile("anthropic-standard"), 1920, 1080)
    assert (check.resized_width, check.resized_height) == (1456, 819)
    assert check.fits is False
    assert check.estimated_tokens == 1560
    assert check.to_json() == {
        "profile": "anthropic-standard",
        "fits": False,
        "resized_width": 1456,
        "resized_height": 819,
        "scale": 0.7583,
        "estimated_tokens": 1560,
    }


def test_image_within_every_limit_fits_unchanged() -> None:
    check = check_fit(get_profile("anthropic-standard"), 1000, 500)
    assert check.fits is True
    assert (check.resized_width, check.resized_height) == (1000, 500)
    assert check.scale == 1.0
    assert check.estimated_tokens == patch_count(1000, 500, 28)


@pytest.mark.parametrize("name", ["anthropic-standard", "anthropic-high", "openai-high"])
def test_resized_size_respects_long_side_and_patch_budget(name: str) -> None:
    profile = get_profile(name)
    check = check_fit(profile, 5120, 1440)
    assert profile.longest_side is not None
    assert profile.patch_size is not None
    assert profile.patch_budget is not None
    assert max(check.resized_width, check.resized_height) <= profile.longest_side
    assert patch_count(check.resized_width, check.resized_height, profile.patch_size) <= (
        profile.patch_budget
    )
    assert check.fits is False


def test_tall_image_keeps_its_aspect_ratio() -> None:
    check = check_fit(get_profile("openai-high"), 1000, 4000)
    assert check.resized_height == 2000 or check.resized_height <= 2048
    assert abs(check.resized_width / check.resized_height - 0.25) < 0.01


def test_gemini_fits_only_within_one_tile() -> None:
    profile = get_profile("gemini")
    assert check_fit(profile, 300, 300).estimated_tokens == 258
    single = check_fit(profile, 768, 500)
    assert single.fits is True
    assert single.estimated_tokens == 258
    multiple = check_fit(profile, 1536, 769)
    assert multiple.fits is False
    assert multiple.estimated_tokens == 258 * 4
    assert (multiple.resized_width, multiple.resized_height) == (1536, 769)


def test_opencode_default_checks_long_edge_and_encoded_size() -> None:
    profile = get_profile("opencode-default")
    assert check_fit(profile, 2000, 100).fits is True
    resized = check_fit(profile, 4000, 1000)
    assert (resized.resized_width, resized.resized_height) == (2000, 500)
    assert resized.estimated_tokens is None
    assert check_fit(profile, 100, 100, file_bytes=4 * 1024 * 1024).fits is False


def test_none_profile_always_fits() -> None:
    check = check_fit(get_profile("none"), 50_000, 3)
    assert check.fits is True
    assert check.estimated_tokens is None


def test_all_profiles_report_everything_except_none() -> None:
    names = [check.profile for check in check_all_profiles(100, 100)]
    assert names == list(REPORTED_PROFILE_NAMES)
    assert "none" not in names
    assert set(names) | {"none"} == set(PROFILE_NAMES)


def test_unknown_profile_is_a_usage_error() -> None:
    with pytest.raises(PeekpxError) as caught:
        get_profile("tiny")
    assert caught.value.error_code is ErrorCode.USAGE_ERROR


@pytest.mark.parametrize(
    ("name", "side"),
    [
        ("anthropic-standard", 1092),
        ("anthropic-high", 1932),
        ("openai-high", 1600),
        ("openai-original", 3200),
        ("gemini", 768),
        ("opencode-default", 2000),
        ("none", None),
    ],
)
def test_largest_square_tile_per_profile(name: str, side: int | None) -> None:
    assert largest_square_that_fits(get_profile(name)) == side


def test_default_tile_size_fits_the_three_main_profiles() -> None:
    for name in ("anthropic-standard", "openai-high"):
        assert check_fit(get_profile(name), 1024, 1024).fits is True
    assert check_fit(get_profile("gemini"), 1024, 1024).estimated_tokens == 258 * 4


def naive_resize(width: int, height: int, name: str) -> tuple[int, int]:
    from peekpx.tiling.fit_profiles import fits_patch_budget, scaled_to_long_side

    profile = get_profile(name)
    assert profile.longest_side is not None
    if fits_patch_budget(width, height, profile):
        return width, height
    for long_side in range(min(max(width, height), profile.longest_side), 0, -1):
        candidate = scaled_to_long_side(width, height, long_side)
        if fits_patch_budget(*candidate, profile):
            return candidate
    return scaled_to_long_side(width, height, 1)


@pytest.mark.parametrize(
    "size", [(1920, 1080), (5120, 1440), (1440, 900), (3000, 3000), (777, 9999), (2600, 40)]
)
@pytest.mark.parametrize("name", ["anthropic-standard", "anthropic-high", "openai-high"])
def test_resize_search_matches_a_full_scan(size: tuple[int, int], name: str) -> None:
    check = check_fit(get_profile(name), *size)
    assert (check.resized_width, check.resized_height) == naive_resize(*size, name)
