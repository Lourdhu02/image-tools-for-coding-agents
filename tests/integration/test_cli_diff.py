from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


def write_pair(tmp_path: Path) -> tuple[str, str]:
    before = Image.new("RGB", (60, 40), (255, 255, 255))
    after = before.copy()
    after.paste((0, 0, 0), (10, 10, 20, 20))
    before.save(tmp_path / "before.png")
    after.save(tmp_path / "after.png")
    return str(tmp_path / "before.png"), str(tmp_path / "after.png")


def test_diff_exit_code_option_returns_one(run_cli: CliRunner, tmp_path: Path) -> None:
    before, after = write_pair(tmp_path)
    exit_code, document, _ = run_cli("diff", before, after, "--exit-code")
    assert exit_code == 1
    assert document["ok"] is True
    assert len(document["result"]["regions"]) == 1


def test_diff_without_option_returns_zero(run_cli: CliRunner, tmp_path: Path) -> None:
    before, after = write_pair(tmp_path)
    exit_code, _, _ = run_cli("diff", before, after, "--ignore", "0,0,30,30")
    assert exit_code == 0


def test_diff_size_mismatch_exit_code(run_cli: CliRunner, tmp_path: Path) -> None:
    before, _ = write_pair(tmp_path)
    Image.new("RGB", (5, 5)).save(tmp_path / "small.png")
    exit_code, document, _ = run_cli("diff", before, str(tmp_path / "small.png"))
    assert exit_code == 3
    assert document["error"]["code"] == "size_mismatch"
