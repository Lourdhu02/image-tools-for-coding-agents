# Distribution

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks). The decision drawn from this page is [ADR 0008](../adr/0008-distribution-pypi-only.md).

## PyPI with uv and pipx

| Item | Finding | Source | Mark |
|---|---|---|---|
| `uvx` | Alias for `uv tool run`; runs a tool in a temporary isolated environment | https://docs.astral.sh/uv/guides/tools/ | [V] |
| `uv tool install` | Installs the tool's commands on PATH; `uv tool update-shell` fixes PATH | same | [V] |
| Pinning | `tool@version` for an exact version; `--from` for ranges, extras or git sources | same | [V] |
| Upgrades | `uv tool upgrade`, or `--all` | same | [V] |
| pipx | Installs CLI apps in isolated environments; `pipx run` uses a temporary one | https://pipx.pypa.io/stable/ | [V] |
| Trusted publishing | OIDC from GitHub Actions; PyPI issues a token valid for 15 minutes | https://docs.pypi.org/trusted-publishers/ | [V] |
| Attestations | PEP 740, in-toto with SLSA provenance; on by default in `pypa/gh-action-pypi-publish` with trusted publishing; needs `id-token: write` | https://docs.pypi.org/attestations/, https://github.com/pypa/gh-action-pypi-publish | [V] |

## Standalone builds

| Option | Finding | Source | Mark |
|---|---|---|---|
| PyInstaller | GPL with an exception that allows any licence for the bundle. One-file mode unpacks to a temporary folder on every start. No cross-compiling | https://pyinstaller.org/en/stable/license.html, https://pyinstaller.org/en/stable/operating-mode.html | [V] |
| PyInstaller and antivirus | False positives are a known complaint; maintainers send them to antivirus vendors | https://discuss.python.org/t/pyinstaller-false-positive/43171 | [W] |
| Nuitka | AGPLv3 with a runtime exception; needs a C compiler. Guidance on antivirus false positives and portable Linux builds is in its paid tier | https://pypi.org/project/Nuitka/ | [V] |
| PyOxidizer | Last release December 2022; its maintainer moved priorities in March 2024 | https://gregoryszorc.com/blog/2024/03/17/my-shifting-open-source-priorities/ | [S] |
| python-build-standalone | Maintained by Astral, MPL-2.0, Python 3.11 to 3.16; used by uv; not an app bundler | https://github.com/astral-sh/python-build-standalone | [V] |

## Signing

| Platform | Finding | Source | Mark |
|---|---|---|---|
| Windows | Unsigned files start with no SmartScreen reputation and each new version starts over. Smart App Control can block unsigned files with no reputation | https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/smartscreen-reputation | [S] |
| macOS | Developer ID and notarisation need the Apple Developer Program, USD 99 a year | https://developer.apple.com/programs/enroll/ | [S] |
| Linux | Wheels and builds are tied to a glibc baseline; not researched further | - | [I] |

## Skills that call a Python CLI

- Claude Code skills can ship `scripts/` and refer to them through `${CLAUDE_SKILL_DIR}`; `allowed-tools` can pre-approve Bash patterns [V] (https://code.claude.com/docs/en/skills).
- The docs read say nothing about uv or installing dependencies [V]. A skill that runs `uvx peekpx@<version>` should work where uv is installed [I].
- On the Claude API, skills run with no network and no runtime package installs [V] (https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview). So the skill must also work with a preinstalled command [I].

## Trade-offs

| Route | Windows | macOS | Linux | Cost to maintain |
|---|---|---|---|---|
| PyPI wheel, `uv tool install` or `uvx` | Works; no signing needed | Works | Works | One pure wheel and an sdist [I] |
| pipx | Same | Same | Same | None extra [I] |
| PyInstaller or Nuitka binary | SmartScreen and antivirus friction unless signed [S][W] | Gatekeeper friction unless notarised, USD 99 a year [S] | glibc baseline per build [I] | Three builds per release, signing, and a separate test pass [I] |

## Conclusion

Ship v0.1 on PyPI only, documented as `uv tool install peekpx` or `uvx peekpx`, with pipx as the alternative [I]. Coding agents that can run shell commands usually have Python tooling already, and a pure wheel avoids signing on every platform [I]. Revisit standalone builds only if users without Python ask for them.
