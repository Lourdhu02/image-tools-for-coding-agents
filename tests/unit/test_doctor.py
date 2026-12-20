from __future__ import annotations

import json
import os

import PIL
import pytest

from peekpx.commands import doctor
from peekpx.core.errors import WarningCode


def test_doctor_reports_every_section() -> None:
    outcome = doctor.run()
    result = outcome.result
    assert list(result) == [
        "python",
        "platform",
        "pillow",
        "formats",
        "features",
        "limits",
        "font",
        "fit_profiles",
        "mcp",
        "checks",
    ]
    assert result["pillow"]["meets_minimum"] is True
    assert {"PNG", "JPEG"} <= set(result["formats"]["read"])
    assert result["formats"]["write"][0] == "PNG"
    assert set(result["features"]) == {"webp", "avif", "freetype", "libjpeg_turbo", "littlecms"}
    assert result["limits"] == {
        "max_pixels_default": 89_478_485,
        "max_pixels_ceiling": 1_000_000_000,
        "webp_max_dimension": 16_383,
    }
    assert result["font"]["source"] == "pillow"
    assert result["fit_profiles"]["checked_on"] == "2026-12-18"
    assert "anthropic-standard" in result["fit_profiles"]["profiles"]
    assert isinstance(result["mcp"]["installed"], bool)
    assert all(check["ok"] for check in result["checks"])
    assert outcome.warnings == []


def test_doctor_output_holds_no_user_paths() -> None:
    text = json.dumps(doctor.run().result)
    assert os.path.expanduser("~") not in text
    assert os.getcwd() not in text


def test_failed_check_becomes_a_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(PIL, "__version__", "12.2.0")
    outcome = doctor.run()
    assert outcome.result["pillow"]["meets_minimum"] is False
    assert outcome.warnings[0].code is WarningCode.CHECK_FAILED
    assert outcome.result["checks"][0]["ok"] is False


def test_version_tuple_reads_major_and_minor() -> None:
    assert doctor.version_tuple("13.0.0") == (13, 0)
    assert doctor.version_tuple("12.10.1.dev0") == (12, 10)
