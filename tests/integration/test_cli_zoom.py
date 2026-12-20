from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


def test_zoom_from_the_cli(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    source = make_pattern(size=(50, 40))
    out = tmp_path / "crop.png"
    exit_code, document, _ = run_cli(
        "zoom", source, "--region", "5,6,7,8", "--out", str(out), "--scale", "2"
    )
    assert exit_code == 0
    assert document["result"]["region"] == {"x": 5, "y": 6, "width": 7, "height": 8}
    assert document["result"]["output"]["width"] == 14
    assert out.exists()


def test_bad_region_text_is_invalid_region(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "zoom", make_pattern(), "--region", "5,6,7", "--out", str(tmp_path / "c.png")
    )
    assert exit_code == 2
    assert document["command"] == "zoom"
    assert document["error"]["code"] == "invalid_region"


def test_region_out_of_bounds_exit_code(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "zoom", make_pattern(), "--region", "60,0,10,10", "--out", str(tmp_path / "c.png")
    )
    assert exit_code == 2
    assert document["error"]["code"] == "region_out_of_bounds"


def test_existing_output_exit_code(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    out = tmp_path / "c.png"
    out.write_bytes(b"")
    exit_code, document, _ = run_cli(
        "zoom", make_pattern(), "--region", "0,0,1,1", "--out", str(out)
    )
    assert exit_code == 5
    assert document["error"]["code"] == "output_exists"
