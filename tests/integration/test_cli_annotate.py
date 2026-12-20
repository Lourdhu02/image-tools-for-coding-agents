from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


def test_annotate_from_the_cli(
    run_cli: CliRunner, make_pattern: Callable[..., str], tmp_path: Path
) -> None:
    exit_code, document, _ = run_cli(
        "annotate",
        make_pattern(),
        "--box",
        "1,2,10,10:Save button",
        "--point",
        "30,30",
        "--out",
        str(tmp_path / "m.png"),
    )
    assert exit_code == 0
    assert [mark["kind"] for mark in document["result"]["marks"]] == ["box", "point"]


def test_annotate_reads_a_diff_saved_by_the_cli(run_cli: CliRunner, tmp_path: Path) -> None:
    before = tmp_path / "before.png"
    after = tmp_path / "after.png"
    Image.new("RGB", (40, 40), (255, 255, 255)).save(before)
    changed = Image.new("RGB", (40, 40), (255, 255, 255))
    changed.paste((0, 0, 0), (5, 5, 15, 15))
    changed.save(after)
    _, document, _ = run_cli("diff", str(before), str(after))
    saved = tmp_path / "diff.json"
    saved.write_text(json.dumps(document), encoding="utf-8")
    exit_code, annotated, _ = run_cli(
        "annotate", str(after), "--regions-from", str(saved), "--out", str(tmp_path / "m.png")
    )
    assert exit_code == 0
    assert annotated["result"]["marks"][0]["region"] == {"x": 5, "y": 5, "width": 10, "height": 10}
