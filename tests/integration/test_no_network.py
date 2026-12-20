from __future__ import annotations

import socket
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from PIL import Image

CliRunner = Callable[..., tuple[int, dict[str, Any], str]]


class NetworkUsedError(AssertionError):
    pass


def refuse(*_: Any, **__: Any) -> Any:
    raise NetworkUsedError("a command tried to open a network connection")


@pytest.fixture
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)


@pytest.mark.usefixtures("no_network")
def test_no_command_opens_a_network_connection(run_cli: CliRunner, tmp_path: Path) -> None:
    before = tmp_path / "before.png"
    after = tmp_path / "after.png"
    Image.new("RGB", (64, 64), (255, 255, 255)).save(before)
    changed = Image.new("RGB", (64, 64), (255, 255, 255))
    changed.paste((0, 0, 0), (8, 8, 16, 16))
    changed.save(after)
    runs = [
        ["inspect", str(before)],
        ["zoom", str(before), "--region", "0,0,8,8", "--out", str(tmp_path / "z.png")],
        ["tile", str(before), "--out-dir", str(tmp_path / "t"), "--size", "32", "--overlap", "0"],
        ["grid", str(before), "--out", str(tmp_path / "g.png")],
        ["diff", str(before), str(after), "--out", str(tmp_path / "d.png")],
        ["contact-sheet", str(before), str(after), "--out", str(tmp_path / "s.png")],
        ["annotate", str(before), "--box", "1,1,5,5", "--out", str(tmp_path / "a.png")],
        ["blur", str(before), "--region", "1,1,5,5", "--out", str(tmp_path / "b.png")],
        ["convert", str(before), "--out", str(tmp_path / "c.webp")],
        ["doctor"],
    ]
    for arguments in runs:
        exit_code, document, _ = run_cli(*arguments)
        assert exit_code == 0, document
        assert document["ok"] is True
