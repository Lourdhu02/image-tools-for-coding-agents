# Image Tools for Coding Agents

Give your coding agent a proper look at images: native-resolution crops, tiles, coordinate grids and screenshot diffs, all returned as JSON.

[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

**Status: pre-release.** There is no code, package or release yet. This repository holds the plan, the research behind it and the project setup. Anything marked planned below describes intended behaviour, not something you can run today.

## The problem

Coding agents usually see a downscaled copy of an image, so small text and one-pixel differences are lost before the model reads it. Model APIs resize large images, for example to a 1,568 px long edge on Anthropic's standard tier and 2,048 px for OpenAI high detail, and agents often resize again ([research](docs/research/technical-agent-image-limits.md)). A Claude Code bug report describes computer-use zoom on a wide display where a roughly 3.3x downsample made 12 px text unreadable; it was closed as stale, not fixed ([issue 82437](https://github.com/anthropics/claude-code/issues/82437)). In a 2026 benchmark, the best of 13 models found 40.7% of the real changes between pairs of web pages ([DiffSpot](https://arxiv.org/abs/2605.29615)).

The vendors' own advice is to crop the region and send the crop. An agent can call Pillow or ImageMagick itself, but it has to write that code each time and has no consistent way to report what it found.

## What v0.1 will do

A local command-line tool and an agent skill file, with an optional MCP server later. It is for agents that can already see: images are processed on your machine, with no network calls and no API keys. If your model cannot see images at all, projects such as [agent-vision-toolkit](https://github.com/Anionex/agent-vision-toolkit) route images to a vision model instead.

| Command | Planned behaviour |
|---|---|
| `inspect` | Report size, format, colour mode, metadata, and what each model tier will resize the image to. |
| `zoom` | Crop a region at native resolution. |
| `tile` | Split a large image into tiles sized so the host does not shrink them. |
| `grid` | Write a copy with a labelled coordinate grid. |
| `diff` | Compare two images and return the changed regions. |
| `contact-sheet` | Lay several images out on one sheet. |
| `annotate`, `blur` | Mark or blur a region. |
| `convert` | Convert and optimise. |
| `doctor` | Check the installation. |

Every command prints JSON an agent can parse. The shared rules are in [docs/CLI-CONTRACT.md](docs/CLI-CONTRACT.md) and each command is specified in [docs/specs/](docs/specs/README.md). The milestones are in [ROADMAP.md](ROADMAP.md).

## Planned usage

Not available yet. The proposed name for the package and the command is `peekpx` ([ADR 0009](docs/adr/0009-package-and-command-name.md)); it is not registered on PyPI yet.

```sh
uv tool install peekpx              # planned one-line install

peekpx inspect screenshot.png
peekpx zoom screenshot.png --region 1200,340,200,80 --out crop.png
peekpx diff before.png after.png
```

## How to help now

- Describe an agent task that went wrong because an image was downscaled. Open a discussion in the Ideas category with the image size and what the agent missed.
- Review [docs/CLI-CONTRACT.md](docs/CLI-CONTRACT.md), the [draft specs](docs/specs/README.md) and the [architecture decisions](docs/adr/README.md). Field names and exit codes are cheapest to change now.
- Point to public, openly licensed test images: very large screenshots, UI before-and-after pairs, images with small text.

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## Documentation

- [Plan](PLAN.md) and [research summary](RESEARCH.md): scope, risks, stop rule and the evidence behind them. Full research, checked on 18 December 2026: [docs/research/](docs/research/README.md).
- [Roadmap](ROADMAP.md): milestones and what is out of scope.
- [Documentation index](docs/README.md): architecture, CLI contract, specs, integrations, platforms, development, testing, releases and maintenance.
- [Contributing](CONTRIBUTING.md), [Support](SUPPORT.md), [Security policy](SECURITY.md), [Code of Conduct](CODE_OF_CONDUCT.md).
- [Governance](GOVERNANCE.md) and [Maintainers](MAINTAINERS.md).

## Citing

If you refer to this project in a paper or report, use the metadata in [CITATION.cff](CITATION.cff). GitHub shows it under "Cite this repository".

## Licence

[MIT](LICENSE). Copyright 2026 Lourdhu02. This is an independent project maintained under the personal GitHub account [Lourdhu02](https://github.com/Lourdhu02) and is not affiliated with any employer.
