from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable
from typing import Any

import pytest

from peekpx import __version__
from peekpx.cli import options

CliResult = tuple[int, dict[str, Any], str]
CliRunner = Callable[..., CliResult]


def test_no_command_is_a_usage_error_with_null_command(run_cli: CliRunner) -> None:
    exit_code, document, stderr = run_cli()
    assert exit_code == 2
    assert document["command"] is None
    assert document["ok"] is False
    assert document["error"]["code"] == "usage_error"
    assert "usage_error" in stderr


def test_unknown_command_is_a_usage_error(run_cli: CliRunner) -> None:
    exit_code, document, _ = run_cli("enhance", "a.png")
    assert exit_code == 2
    assert document["command"] is None
    assert document["error"]["code"] == "usage_error"


def test_unknown_option_names_the_command(run_cli: CliRunner) -> None:
    exit_code, document, _ = run_cli("inspect", "a.png", "--colour", "red")
    assert exit_code == 2
    assert document["command"] == "inspect"
    assert document["error"]["code"] == "usage_error"


def test_bad_integer_is_a_usage_error(run_cli: CliRunner) -> None:
    exit_code, document, _ = run_cli("inspect", "a.png", "--max-pixels", "lots")
    assert exit_code == 2
    assert document["error"]["code"] == "usage_error"


def test_unexpected_exception_becomes_internal_error(
    run_cli: CliRunner, monkeypatch: pytest.MonkeyPatch, tmp_path: Any
) -> None:
    def explode(_: Any) -> Any:
        raise RuntimeError("boom")

    spec = options.COMMANDS["inspect"]
    monkeypatch.setitem(
        options.COMMANDS,
        "inspect",
        options.CommandSpec(spec.name, spec.summary, spec.example, spec.configure, explode),
    )
    exit_code, document, stderr = run_cli("inspect", "a.png")
    assert exit_code == 70
    assert document["error"]["code"] == "internal_error"
    assert "boom" in document["error"]["message"]
    assert "Traceback" not in stderr


def test_success_envelope_from_the_cli(run_cli: CliRunner, make_image: Callable[..., str]) -> None:
    path = make_image(size=(10, 10))
    exit_code, document, _ = run_cli("inspect", path)
    assert exit_code == 0
    assert document["schema_version"] == "1"
    assert document["tool_version"] == __version__
    assert document["command"] == "inspect"
    assert document["ok"] is True
    assert document["warnings"] == []


def test_module_runs_as_a_subprocess(make_image: Callable[..., str]) -> None:
    path = make_image("space caf\u00e9.png", size=(12, 7))
    completed = subprocess.run(
        [sys.executable, "-m", "peekpx", "inspect", path],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0
    document = json.loads(completed.stdout)
    assert document["result"]["image"]["path"] == path
    assert document["result"]["image"]["width"] == 12
    assert completed.stderr == ""


def test_subprocess_error_exit_code_and_single_document(tmp_path: Any) -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "peekpx", "inspect", str(tmp_path / "missing.png")],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 3
    assert json.loads(completed.stdout)["error"]["code"] == "file_not_found"


def test_version_option_prints_the_version() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "peekpx", "--version"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == f"peekpx {__version__}"
