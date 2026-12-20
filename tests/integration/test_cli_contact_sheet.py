from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


def test_contact_sheet_from_the_cli(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    first = make_pattern("one.png")
    second = make_pattern("two.png")
    exit_code, document, _ = run_cli(
        "contact-sheet", first, second, "--out", str(tmp_path / "sheet.png"), "--labels", "name"
    )
    assert exit_code == 0
    assert document["command"] == "contact-sheet"
    assert len(document["result"]["cells"]) == 2


def test_contact_sheet_needs_two_images(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "contact-sheet", make_pattern(), "--out", str(tmp_path / "sheet.png")
    )
    assert exit_code == 2
    assert document["error"]["code"] == "usage_error"
