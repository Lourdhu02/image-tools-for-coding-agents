# Image Tools for Coding Agents

**Role:** your own project, for reach. This is the one attempt at the largest audience.
**Size:** about 40 hours for the first version.
**Schedule:** build weeks 30-36, launch week 37.

## What it is

Coding agents see a downscaled copy of an image, so small text and one-pixel differences are lost. This is a local command-line tool, an agent skill file and an optional MCP server that give an agent commands to inspect an image properly: see what its host will do to an image, zoom to native resolution, split a large image into tiles sized for the host, compare two screenshots and list the changed regions, build a contact sheet, blur or annotate a region, and later measure distances.

Proposed name: `peekpx` for the package, command, skill and plugin ([ADR 0009](docs/adr/0009-package-and-command-name.md)).

Positioning: for agents that can already see. No API key, nothing leaves the machine.

## Why this one

- The audience of coding-agent users is far larger than the computer-vision audience. Vendor computer-vision skills have 49 and 60 stars [V].
- Two skills of the same shape, each led by one maintainer, passed 17,000 stars: claude-video (23,859) and ffmpeg-skill (17,569) [V]. Only claude-video is single-author.
- No keyless, local image-inspection tool for vision-capable agents has an audience yet. The closest, agent-vision-toolkit and dsh-vision-router (about 1.3k stars each), serve text-only models through a vision API [V].
- The problem is documented and unfixed: the vendors advise cropping for small detail, and the computer-use zoom bug was closed as stale [V].
- It is the work you already did for 900-megapixel images in Lannotex: tiling, Pillow, a polished CLI and cross-platform releases.

## First version checklist (about 40 hours)

Specs for each item are in [docs/specs/](docs/specs/README.md).

- [ ] `inspect`: size, format, colour mode, metadata, and what each model tier will resize it to.
- [ ] `zoom` / crop at native resolution.
- [ ] `tile`: split a large image into tiles sized for the host (1,024 px by default).
- [ ] `grid`: overlay a labelled coordinate grid on a separate copy.
- [ ] `diff`: compare two images and return changed regions as JSON.
- [ ] `contact-sheet`.
- [ ] `annotate` and blur.
- [ ] `convert` and optimise.
- [ ] Every command returns JSON an agent can read.
- [ ] A `doctor` command.
- [ ] A `SKILL.md` in the Agent Skills format, with plugin manifests for Claude Code and Codex.
- [ ] One-line install from PyPI (`uv tool install peekpx` or `uvx peekpx`).
- [ ] Tests.
- [ ] Demo recordings for the README.

## The packaging recipe that single-author hits share

Taken from repositories that reached thousands of stars; three were rechecked on 18 December 2026 ([claims-check.md](docs/research/claims-check.md#planmd-packaging-recipe)):

- One ability, local, no API keys. Tagline of the form "Give your coding agent X".
- A hero image or GIF at the top showing one concrete, measured result.
- `SKILL.md` in the Agent Skills format, packaged as a plugin with `.claude-plugin/plugin.json` and a root `plugin.json` for Codex, plus marketplace files. Some add an MCP server and list it in the MCP Registry.
- Install in one or two lines.
- Python scripts that use only the standard library or run with `uv run`.
- A "Cases" or benchmark section with numbers and stated caveats.
- A long list of supported agents.
- MIT licence.

Commit counts vary widely: 33 to 1,164 among the three rechecked.

## How it can earn

It mostly cannot. Comparable tools carry a Sponsor button and a few corporate sponsors. Its value is recognition and an audience you can point to your other tools.

## Risks

- This is a star lottery. Nothing stops a better-known author from shipping the same thing. The ffmpeg-skill author already has an imagemagick-skill with crop, montage and compare.
- Agents can already call Pillow or ImageMagick directly, and Claude Code's own docs tell them to.
- Hosts are improving: higher resolution tiers, original-detail input, and Claude Code keeping original MCP image bytes. A host could ship native zoom and diff for files.
- Creative and visual skills are a very crowded category.
- Some awesome-lists refuse new or low-star entries, so launch reach depends on the first weeks.

## Stop rule

If it has fewer than 100 stars four weeks after launch, stop adding features and put the hours into the next project.

## Changes after research, 18 December 2026

Every claim was rechecked and the technical questions were researched ([docs/research/](docs/research/README.md)). The gap still holds but is narrower; the plan continues with sharper positioning.

| Change | Why | Evidence |
|---|---|---|
| "Two single-author skills" became "two skills, each led by one maintainer" | ffmpeg-skill has 29 contributors; only claude-video is single-author | [claims-check.md](docs/research/claims-check.md#claims-in-planmd-why-this-one) |
| "No image skill has an audience; the ones found have 5 and 6 stars" replaced | agent-vision-toolkit (1,270) and dsh-vision-router (1,324) offer local crop and region diff, for text-only models | [competitors.md](docs/research/competitors.md#closest-competitors) |
| Added a positioning line: for agents that can already see, no API key, nothing leaves the machine | Separates the tool from the two 1.3k-star projects | [competitors.md](docs/research/competitors.md#what-to-change-in-positioning) |
| Added the unfixed zoom bug and vendor crop advice to "Why this one" | Issue 82437 closed as stale; vendor docs recommend cropping | [technical-agent-image-limits.md](docs/research/technical-agent-image-limits.md#coding-agents) |
| `inspect` now reports what each model tier will resize the image to | Resize rules differ by vendor and tier; the agent needs to know when to zoom | [fit-profiles.md](docs/specs/fit-profiles.md) |
| `tile` now sizes tiles for the host, 1,024 px by default | Fits the Anthropic standard tier, OpenAI high detail and Gemini tiles without further resizing | [technical-agent-image-limits.md](docs/research/technical-agent-image-limits.md#what-this-means-for-the-design) |
| `grid` draws on a separate copy only | Grids help some models and hurt others | [technical-agent-image-limits.md](docs/research/technical-agent-image-limits.md#evidence-that-cropping-and-diffing-help) |
| Packaging recipe: `.codex-plugin` and `.agents/plugins` replaced by a root `plugin.json` and marketplace files | Codex now prefers the Agent Plugins format; `.codex-plugin` is a fallback | [technical-mcp-and-skills.md](docs/research/technical-mcp-and-skills.md#plugin-packaging) |
| "100 to 1,100 commits" replaced by "33 to 1,164" | Rechecked commit counts | [claims-check.md](docs/research/claims-check.md#planmd-packaging-recipe) |
| "Builds for three operating systems" now means one PyPI wheel tested on three systems | Standalone executables bring signing, notarisation and antivirus costs | [ADR 0008](docs/adr/0008-distribution-pypi-only.md) |
| Name proposed: `peekpx` | Free on PyPI, npm and GitHub on 18 December 2026 | [ADR 0009](docs/adr/0009-package-and-command-name.md) |
| Dependency proposed: Pillow 13.0 or later only | Pillow 13 fixed about 35 security issues; numpy and scipy drop Python 3.11 | [ADR 0007](docs/adr/0007-dependency-policy.md) |
| Diff method proposed | No light library returns separate regions | [ADR 0006](docs/adr/0006-diff-method.md) |
| Three risks added: the ffmpeg-skill author's imagemagick-skill, hosts improving, awesome-list entry rules | Found in the competitor and launch research | [competitors.md](docs/research/competitors.md#risks-found), [launch-and-community.md](docs/research/launch-and-community.md#directories-and-their-submission-rules) |
| 900-megapixel support in v0.1 limited by memory, about 3.6 GB decoded | Pillow's crop is not lazy and its default pixel limit is 89,478,485 | [technical-image-safety.md](docs/research/technical-image-safety.md#large-image-behaviour) |

Unchanged: scope, budget, schedule and the stop rule. If the 1.3k-star projects add keyless local operation, or the imagemagick-skill adds region diff and tiling before week 30, revisit this plan before building.
