from __future__ import annotations

import importlib.util
import io
import platform
import re
from dataclasses import dataclass
from typing import Any

import PIL
from PIL import Image, features

from peekpx.core.errors import CommandOutcome, CommandWarning, WarningCode
from peekpx.core.loading import (
    DEFAULT_MAX_PIXELS,
    MAX_PIXELS_CEILING,
    readable_formats,
)
from peekpx.core.outputs import ALL_OUTPUT_FORMATS, FORMAT_DIMENSION_LIMITS
from peekpx.render.fonts import font_available, font_source, load_font
from peekpx.tiling.fit_profiles import PROFILE_NAMES, PROFILES_CHECKED_ON

MINIMUM_PILLOW = (13, 0)
FEATURE_NAMES = {
    "webp": "webp",
    "avif": "avif",
    "freetype": "freetype2",
    "libjpeg_turbo": "libjpeg_turbo",
    "littlecms": "littlecms2",
}


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    message: str

    def to_json(self) -> dict[str, Any]:
        return {"name": self.name, "ok": self.ok, "message": self.message}


def version_tuple(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", text)[:2])


def feature_flags() -> dict[str, bool]:
    flags: dict[str, bool] = {}
    for name, feature in FEATURE_NAMES.items():
        try:
            flags[name] = bool(features.check(feature))
        except (ValueError, KeyError):
            flags[name] = False
    return flags


def writable_output_formats(readable: tuple[str, ...]) -> list[str]:
    Image.init()
    return [name for name in ALL_OUTPUT_FORMATS if name in readable and name in Image.SAVE]


def round_trip(output_format: str) -> Check:
    name = f"{output_format.lower()}_round_trip"
    try:
        buffer = io.BytesIO()
        Image.new("RGB", (4, 4), (10, 20, 30)).save(buffer, format=output_format)
        buffer.seek(0)
        with Image.open(buffer) as decoded:
            decoded.load()
            ok = decoded.size == (4, 4)
    except Exception as error:
        return Check(name, False, f"{output_format} could not be written and read: {error}")
    return Check(name, ok, f"{output_format} writes and reads back" if ok else "size changed")


def font_check() -> Check:
    try:
        load_font(12)
    except Exception as error:
        return Check("font", False, f"the label font could not be loaded: {error}")
    if not font_available():
        return Check("font", False, "FreeType is missing; labels use a small bitmap font")
    return Check("font", True, "the label font loads")


def run_checks(pillow_ok: bool, writable: list[str]) -> list[Check]:
    checks = [
        Check(
            "pillow_version",
            pillow_ok,
            f"Pillow {PIL.__version__}"
            + ("" if pillow_ok else f" is older than {'.'.join(map(str, MINIMUM_PILLOW))}"),
        )
    ]
    checks.extend(round_trip(name) for name in writable)
    checks.append(font_check())
    return checks


def run() -> CommandOutcome:
    pillow_ok = version_tuple(PIL.__version__) >= MINIMUM_PILLOW
    readable = readable_formats()
    writable = writable_output_formats(readable)
    checks = run_checks(pillow_ok, writable)
    result = {
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
        },
        "platform": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
        },
        "pillow": {"version": PIL.__version__, "meets_minimum": pillow_ok},
        "formats": {"read": list(readable), "write": writable},
        "features": feature_flags(),
        "limits": {
            "max_pixels_default": DEFAULT_MAX_PIXELS,
            "max_pixels_ceiling": MAX_PIXELS_CEILING,
            "webp_max_dimension": FORMAT_DIMENSION_LIMITS["WEBP"],
        },
        "font": {"available": font_available(), "source": font_source()},
        "fit_profiles": {"checked_on": PROFILES_CHECKED_ON, "profiles": list(PROFILE_NAMES)},
        "mcp": {"installed": importlib.util.find_spec("mcp") is not None},
        "checks": [check.to_json() for check in checks],
    }
    warnings = [
        CommandWarning(WarningCode.CHECK_FAILED, f"{check.name}: {check.message}")
        for check in checks
        if not check.ok
    ]
    return CommandOutcome(result, warnings)
