# Functional spec, v0.1

**Status: Draft**, 18 December 2026.

## Problem

Coding agents see a resized copy of most images. Model APIs resize anything over 1,568 px on the Anthropic standard tier, 2,048 px on OpenAI high detail, and tile at 768 px on Gemini [V] ([research](../research/technical-agent-image-limits.md)). Agents add their own resizing and recompression on top [V]. Small text and one-pixel changes are lost, and in a benchmark of web-interface pairs the best model found 40.7% of true changes [V] (https://arxiv.org/abs/2605.29615).

## Users

| User | Situation |
|---|---|
| A coding agent (primary) | Has shell access and can see images, but sees them downscaled. Calls the CLI, reads the JSON, then looks at the files it wrote. |
| A developer using the agent | Installs the tool once, points the agent at screenshots, wants nothing uploaded. |
| A script or CI job | Calls the CLI directly and parses the JSON, for example to list changed regions between two screenshots. |

## User stories

Each story names the command that serves it.

1. As an agent given a 5120 x 1440 screenshot, I want to know what my host will do to it, so I know whether I can trust what I see. (`inspect`)
2. As an agent, I want a region of the image at native resolution, sized so my host will not shrink it again, so I can read 12 px text. (`zoom`)
3. As an agent given a 900-megapixel image, I want it cut into tiles that fit my host's limit, each with its position in the source, so I can look at every part without losing detail. (`tile`)
4. As an agent, I want a labelled coordinate grid on a copy of the image, so I can name a location and pass it straight to `zoom`. (`grid`)
5. As an agent comparing two screenshots, I want the changed regions as a list of boxes with pixel counts, so I can zoom into each one instead of hunting by eye. (`diff`)
6. As an agent checking a set of screenshots, I want them on one labelled sheet, so I can spot the odd one out in one look. (`contact-sheet`)
7. As an agent reporting a problem, I want to draw boxes and labels on a copy of the image, so the developer sees what I mean. (`annotate`)
8. As a developer, I want to hide tokens and email addresses in a screenshot before sharing it. (`blur`)
9. As an agent, I want to convert an image my host cannot read (TIFF, BMP, AVIF) into one it can, within its size limits. (`convert`)
10. As a developer, I want to check that the install works and see which formats and limits apply. (`doctor`)

## Scope

- The ten commands above, each specified in [commands/](README.md#commands).
- One JSON document on standard output per run ([json-output.md](json-output.md)).
- A skill folder and plugin manifests for Claude Code and Codex, with a manual install path for other hosts that read `SKILL.md` ([skill-and-mcp.md](skill-and-mcp.md)).
- Input formats: PNG, JPEG, WebP, GIF (first frame), TIFF, BMP, and AVIF when the installed Pillow supports it.
- Python 3.11 to 3.13 on Linux, macOS and Windows ([PLATFORMS.md](../PLATFORMS.md)).
- Images up to the pixel limit given by `--max-pixels`, bounded by memory. 900-megapixel images are in scope for `inspect` and `tile` with an explicit `--max-pixels`.

## Non-goals for v0.1

- Running any model: no OCR, captioning, detection or similarity scoring by a model ([ADR 0002](../adr/0002-local-only-processing.md)).
- Network access of any kind, accounts, API keys or telemetry.
- Screen capture. The tool works on image files; capturing them is the host's job.
- Managing visual-regression baselines or approving changes.
- `measure`, the MCP server and streaming decode of images larger than memory. All three are after v0.1 ([ROADMAP.md](../../ROADMAP.md#later-only-if-the-project-continues)).
- Standalone executables ([ADR 0008](../adr/0008-distribution-pypi-only.md)).
- General editing: filters, retouching, generation.
- Video, PDF and animated output.

## Quality targets

These are targets to test against, not measured results [I].

- `inspect` on a 4K PNG returns in under one second on a current laptop.
- `diff` on a pair of 3840 x 2160 screenshots returns in under three seconds.
- Every failure exits with a documented code and a JSON error, never a traceback.
- The same input gives byte-identical JSON on all three operating systems, apart from paths.

## Acceptance for v0.1

- Every user story above has an end-to-end test using a committed or generated fixture.
- Every command has a JSON snapshot test and a schema file.
- The skill folder passes the Agent Skills validator and `claude plugin validate`.
- Installed from PyPI with `uv tool install` and run through `doctor` on all three operating systems.
