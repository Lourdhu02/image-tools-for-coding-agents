# Roadmap

Derived from [PLAN.md](PLAN.md). The first version has a budget of about 40 hours, built in plan weeks 30 to 36 with launch in week 37. Weeks are targets, not commitments. Updated after the [research of 18 December 2026](docs/research/README.md).

## Milestone 0: contracts before code

- [x] Research the technical limits, competitors and launch channels, and recheck every claim ([docs/research/](docs/research/README.md)).
- [x] Draft the v0.1 specs: functional spec, one file per command, JSON output, fit profiles, skill and MCP surface ([docs/specs/](docs/specs/README.md)).
- [x] Lay out the folder skeleton with a README per folder ([ARCHITECTURE.md](docs/ARCHITECTURE.md#folder-and-module-map)).
- [ ] Collect representative, openly licensed test images: large screenshots, UI before-and-after pairs, small text, a very large image for tiling ([fixture rules](tests/fixtures/README.md#licence-rules)).
- [ ] Settle the CLI contract in [docs/CLI-CONTRACT.md](docs/CLI-CONTRACT.md) and move the specs from Draft to Agreed: commands, JSON fields, warning objects, exit codes, coordinates.
- [x] Check candidate names: `peekpx` is free on PyPI, npm and GitHub ([ADR 0009](docs/adr/0009-package-and-command-name.md)).
- [ ] Accept the name and register it on PyPI before someone else does.
- [x] Research whether the core depends on Pillow ([ADR 0007](docs/adr/0007-dependency-policy.md) proposes Pillow only).
- [ ] Benchmark the proposed diff method on a 3840 x 2160 pair and a 100-megapixel pair on all three operating systems ([ADR 0006](docs/adr/0006-diff-method.md)).
- [ ] Accept, revise or reject the proposed [architecture decisions](docs/adr/README.md), including 0004 and 0006 to 0009.
- [ ] Recheck the two 1.3k-star competitors and kajisho5/imagemagick-skill; if either now covers keyless local zoom, tiling and region diff, revisit PLAN.md ([competitors.md](docs/research/competitors.md#risks-found)).

## Milestone 1: v0.1.0, the first version checklist

From PLAN.md:

- [x] `inspect`: size, format, colour mode, metadata, and what each model tier will resize it to.
- [x] `zoom` / crop at native resolution.
- [x] `tile`: split a large image into tiles sized for the host.
- [x] `grid`: overlay a labelled coordinate grid on a separate copy.
- [x] `diff`: compare two images and return changed regions as JSON.
- [x] `contact-sheet`.
- [x] `annotate` and blur.
- [x] `convert` and optimise.
- [x] Every command returns JSON an agent can read.
- [x] A `doctor` command.
- [ ] A `SKILL.md` in the Agent Skills format, plugin manifests for Claude Code and Codex, and marketplace files ([skill-and-mcp.md](docs/specs/skill-and-mcp.md)). The skill file and both plugin manifests exist; the marketplace files do not.
- [ ] One-line install from PyPI (`uv tool install peekpx` or `uvx peekpx`).
- [x] Tests, on generated images only.

Release plumbing needed before tagging:

- [ ] `pyproject.toml` and `uv.lock` added; CI green on Linux, macOS and Windows. Both files exist; the checks have passed locally on Windows only.
- [ ] PyPI trusted publisher and the `pypi` environment configured.
- [ ] Private vulnerability reporting enabled on GitHub.
- [ ] At least one release candidate installed from PyPI and checked on all three operating systems.
- [ ] Skill folder passes the Agent Skills validator and `claude plugin validate`.

## Milestone 2: launch, plan week 37

- [ ] Demo recordings for the README.
- [ ] A hero image or GIF at the top showing one concrete, measured result.
- [ ] A cases section with numbers and stated caveats.
- [ ] A list of supported agents, limited to agents actually tested.
- [ ] Release v0.1.0 following [docs/RELEASES.md](docs/RELEASES.md).
- [ ] Follow the launch sequence in [launch-and-community.md](docs/research/launch-and-community.md#proposed-launch-sequence): Anthropic plugin directory form, awesome-mcp-servers once the MCP server exists, one worked-example post in r/ClaudeAI.
- [ ] Day 14 or later, with commits in between: awesome-claude-code issue form. After 10 stars: travisvn/awesome-claude-skills.

## Four weeks after launch: stop rule

PLAN.md sets the rule: if the repository has fewer than 100 stars four weeks after launch, stop adding features and put the hours into the next project.

If the rule triggers:

- [ ] Update the README status line to "maintenance only".
- [ ] Close or defer open feature requests with a link to this section.
- [ ] Keep handling security reports and serious bugs for the latest release.
- [ ] Revisit archiving under [GOVERNANCE.md](GOVERNANCE.md#archiving).

## Later, only if the project continues

- `measure`: distances between points. PLAN describes it but it is not on the first version checklist.
- The optional MCP server ([docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)), then listing it in the official MCP Registry.
- Streaming tiles for images larger than memory: tiled TIFF, reduced-scale JPEG, or an optional pyvips extra.
- Anti-aliasing detection in `diff`.
- Standalone executables, only if users without Python ask ([ADR 0008](docs/adr/0008-distribution-pypi-only.md)).
- More supported agents in the plugin folders.

## Out of scope

- Cloud processing, hosted services, accounts, API keys or telemetry.
- Running models of any kind: OCR, captioning, detection. The tool prepares pixels; the agent's own model reads them.
- General image editing beyond annotate, blur, convert and optimise: no filters, retouching or generation.
- A graphical interface.
- Video and audio.
- Screen capture. The tool works on image files; capturing them is the host's job.
- Computer-vision dataset work such as labelling formats. RESEARCH.md recommends aiming at all coding-agent users, not computer-vision users [V].
- Managing visual-regression baselines. `diff` compares two images it is given.
