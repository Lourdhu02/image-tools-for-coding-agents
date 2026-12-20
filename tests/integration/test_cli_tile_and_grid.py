from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


def test_tile_from_the_cli(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "tile",
        make_pattern(size=(40, 40)),
        "--out-dir",
        str(tmp_path / "t"),
        "--size",
        "20",
        "--overlap",
        "0",
    )
    assert exit_code == 0
    assert len(document["result"]["tiles"]) == 4


def test_tile_too_many_outputs_exit_code(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "tile",
        make_pattern(size=(40, 40)),
        "--out-dir",
        str(tmp_path / "t"),
        "--size",
        "4",
        "--overlap",
        "0",
        "--max-tiles",
        "3",
    )
    assert exit_code == 4
    assert document["error"]["code"] == "too_many_outputs"


def test_grid_from_the_cli(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "grid", make_pattern(size=(120, 80)), "--out", str(tmp_path / "g.png"), "--step", "50"
    )
    assert exit_code == 0
    assert document["result"]["x_lines"] == [0, 50, 100]
