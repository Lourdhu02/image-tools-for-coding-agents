from __future__ import annotations

import io
import json
import re
import shlex
from pathlib import Path

import pytest
from PIL import Image

from peekpx import SCHEMA_VERSION, __version__
from peekpx.cli.main import main
from peekpx.cli.options import COMMANDS, option_names
from peekpx.core.errors import ErrorCode, WarningCode

PLUGIN_ROOT = Path(__file__).resolve().parents[2] / "skill"
SKILL_FOLDER = PLUGIN_ROOT / "skills" / "peekpx"
SKILL_FILE = SKILL_FOLDER / "SKILL.md"
COMMANDS_REFERENCE = SKILL_FOLDER / "references" / "commands.md"
JSON_REFERENCE = SKILL_FOLDER / "references" / "json.md"
OPTION = re.compile(r"(?<![\w-])(--[a-z][a-z-]*)")


def frontmatter(text: str) -> dict[str, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert match is not None
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip().strip('"')
    return fields


def reference_sections() -> dict[str, str]:
    text = COMMANDS_REFERENCE.read_text(encoding="utf-8")
    parts = re.split(r"^## `([a-z-]+)`\n", text, flags=re.MULTILINE)
    return {parts[index]: parts[index + 1] for index in range(1, len(parts) - 1, 2)}


def all_cli_options() -> set[str]:
    return {option for name in COMMANDS for option in option_names(name)}


def test_skill_frontmatter_follows_the_skill_format() -> None:
    text = SKILL_FILE.read_text(encoding="utf-8")
    fields = frontmatter(text)
    assert fields["name"] == SKILL_FOLDER.name == "peekpx"
    assert re.fullmatch(r"[a-z0-9-]{1,64}", fields["name"])
    assert 0 < len(fields["description"]) < 1024
    assert "<" not in fields["description"]
    assert len(fields["compatibility"]) < 500
    assert fields["license"] == "MIT"
    assert fields["schema_version"] == SCHEMA_VERSION
    assert fields["version"] == __version__
    assert len(text.splitlines()) < 500
    for topic in ("screenshot", "small text", "compare two screenshots", "large image"):
        assert topic in fields["description"]


def test_skill_pins_the_package_version_it_was_written_for() -> None:
    assert f"uvx peekpx@{__version__}" in SKILL_FILE.read_text(encoding="utf-8")


def test_every_command_has_a_reference_section_and_no_extra_ones() -> None:
    assert set(reference_sections()) == set(COMMANDS)


@pytest.mark.parametrize("command", sorted(COMMANDS))
def test_reference_lists_exactly_the_cli_options(command: str) -> None:
    documented = set(OPTION.findall(reference_sections()[command]))
    assert documented == option_names(command)


def test_skill_names_only_real_commands_and_options() -> None:
    text = SKILL_FILE.read_text(encoding="utf-8")
    named = set(re.findall(r"^peekpx ([a-z-]+) ", text, flags=re.MULTILINE))
    assert named <= set(COMMANDS)
    assert set(OPTION.findall(text)) <= all_cli_options()
    for command in COMMANDS:
        assert f"`{command}" in text or f"peekpx {command}" in text


def test_json_reference_lists_every_error_code() -> None:
    text = JSON_REFERENCE.read_text(encoding="utf-8")
    for code in ErrorCode:
        assert f"`{code.code}` | {code.exit_code} |" in text
    for warning in WarningCode:
        assert f"`{warning.value}`" in text


@pytest.mark.parametrize("manifest", ["plugin.json", ".claude-plugin/plugin.json"])
def test_plugin_manifests_match_the_package(manifest: str) -> None:
    data = json.loads((PLUGIN_ROOT / manifest).read_text(encoding="utf-8"))
    assert data["name"] == "peekpx"
    assert data["version"] == __version__
    assert data["license"] == "MIT"


def skill_example_lines() -> list[str]:
    text = SKILL_FILE.read_text(encoding="utf-8")
    blocks = re.findall(r"```sh\n(.*?)```", text, flags=re.DOTALL)
    return [line for block in blocks for line in block.splitlines() if line.startswith("peekpx ")]


def test_skill_examples_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    Image.new("RGB", (1600, 900), (250, 250, 250)).save("screenshot.png")
    Image.new("RGB", (1600, 900), (250, 250, 250)).save("before.png")
    changed = Image.new("RGB", (1600, 900), (250, 250, 250))
    changed.paste((0, 0, 0), (100, 100, 180, 140))
    changed.save("after.png")
    Image.new("RGB", (3000, 2000), (200, 210, 220)).save("huge.png")
    lines = skill_example_lines()
    assert len(lines) >= 6
    for line in lines:
        words = shlex.split(line)
        redirect = None
        if ">" in words:
            redirect = words[words.index(">") + 1]
            words = words[: words.index(">")]
        stdout = io.StringIO()
        exit_code = main(words[1:], stdout=stdout, stderr=io.StringIO())
        assert exit_code == 0, (line, stdout.getvalue())
        if redirect is not None:
            Path(redirect).write_text(stdout.getvalue(), encoding="utf-8")
