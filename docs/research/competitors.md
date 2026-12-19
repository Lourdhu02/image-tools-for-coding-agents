# Competitors and gaps

Checked on 18 December 2026. Stars, licence and last push are from the GitHub API on that date unless marked otherwise. Marks are explained in [README.md](README.md#evidence-marks).

The planned tool: a local, keyless CLI with a skill file and an optional MCP server that lets a vision-capable coding agent inspect image files at native resolution (inspect, zoom, tile, grid, diff into region JSON, contact sheet, annotate, blur, convert).

## Closest competitors

These give agents some of the same operations on image files.

| Project | Stars | Licence | Last push | What it does | What it misses | Mark |
|---|---|---|---|---|---|---|
| [Anionex/agent-vision-toolkit](https://github.com/Anionex/agent-vision-toolkit) | 1,270 | MIT | 2026-12-17 | Skill and tools that give text-only models vision: image questions, OCR, grounding, `vision_crop`, `vision_pixel_diff` with ranked regions and a heatmap as JSON, SVG trace | Needs a multimodal API key and endpoint; its core is routing images to a vision model. No tile, grid overlay, measure or contact sheet. Sponsored by an API gateway | [V] |
| [ysr666/dsh-vision-router](https://github.com/ysr666/dsh-vision-router) | 1,324 | MIT | 2026-12-18 | Vision for text-only DeepSeek Harness agents: `vision_crop`, `vision_pixel_diff` (changed ratio plus worst cells of an 8x8 grid), grounding, OCR | Tied to one harness. The README says data leaves the machine by default through a cloud fallback. No tile, grid or measure | [V] |
| [Anionex/dsh-vision-toolkit](https://github.com/Anionex/dsh-vision-toolkit) | 958 | MIT | 2026-12-17 | DeepSeek Harness packaging of agent-vision-toolkit | Same gaps, one harness | [V] |
| [kajisho5/imagemagick-skill](https://github.com/kajisho5/imagemagick-skill) | 4 | MIT | 2026-12-06 | From the ffmpeg-skill author. Local ImageMagick editing with an MCP server: crop, montage grid, `compare.py` with an SSIM heatmap and changed-pixel share, an experimental `look` | Editing first. No region list from diff, no tiling, no coordinate grid. An author with a 17k-star skill already owns the adjacent space | [V] |
| [chickencoder/agent-image-diff](https://github.com/chickencoder/agent-image-diff) | 9 | none stated | 2026-02-14 | Rust and npm CLI: perceptual diff with compact JSON `regions` (bounding boxes and labels) and a diff image. Closest match for `diff` | Diff only. No zoom, tile, grid, skill or MCP. Dormant since February | [V] |
| [keiver/image-tiler-mcp-server](https://github.com/keiver/image-tiler-mcp-server) | 3 | MIT | 2026-03-07 | MCP server that tiles large images so models get native-resolution tiles; HTML preview with per-model grid overlays and token estimates | Tiling only. Dormant | [V] |
| [eralpozcan/vision-squeezer](https://github.com/eralpozcan/vision-squeezer) | 2 | not asserted | 2026-10-23 | Library, CLI and MCP that fit images to a vision token budget | Saves tokens; no crop or diff workflow | [V] |
| [Pelican0126/vision-mcp](https://github.com/Pelican0126/vision-mcp) | 2 | MIT | 2026-06-25 | Multi-backend vision MCP with server-led zoom: grid, then grounding, then crop | Needs a vision backend. Inactive | [V] |
| [TN0123/one-shot-ui](https://github.com/TN0123/one-shot-ui) | 6 | MIT | 2026-07-18 | Screenshot diff, design tokens, CSS fix suggestions for coding agents | UI and CSS specific, TypeScript. No zoom or tile | [V] |
| [jlouage/Image-Editing-Claude-Skill](https://github.com/jlouage/Image-Editing-Claude-Skill) | 5 | MIT | 2026-03-02 | Image-editing CLI with JSON output | Editing, not inspection. Abandoned | [V] |
| [mcp-image-zoom on PyPI](https://pypi.org/project/mcp-image-zoom/) | - | - | v0.1.1 | MCP server to crop and resize regions | Repository URL is a placeholder; effectively abandoned | [V] |

## Agent and platform features

These reduce the problem from the host side.

| Feature | What it does | What it misses | Source | Mark |
|---|---|---|---|---|
| Claude Code Read tool | Reads PNG, JPEG, GIF, WebP; resizes and recompresses large images; the docs suggest cropping with ImageMagick first | No crop, tile or diff of its own | https://code.claude.com/docs/en/tools-reference | [V] |
| Claude Code MCP image results | Since v2.1.283, keeps the original bytes of MCP image results on disk and gives the model the path, so it can crop at full resolution | Needs a tool to do the cropping | https://code.claude.com/docs/en/mcp | [V] |
| Anthropic computer-use `zoom` | Zooms a region of the live screen | Live screen only; blurry on high-DPI displays per issue 82437, closed as stale | https://platform.claude.com/docs/en/agents-and-tools/tool-use/computer-use-tool, https://github.com/anthropics/claude-code/issues/82437 | [S] for the docs, [V] for the issue |
| Anthropic high-resolution tier | Claude 4.7 and later accept a 2,576 px long edge before resizing | Larger images are still resized; no crop or diff | https://platform.claude.com/docs/en/build-with-claude/vision | [V] |
| OpenAI `detail: "original"` | Keeps native resolution up to a patch cap on supported models | Whole image only | https://developers.openai.com/api/docs/guides/images-vision | [V] |
| Codex CLI `view_image` | Views a local image file; sends original detail on newer models behind a flag | No region, crop, tile, grid or diff parameters | https://github.com/openai/codex/pull/13050 | [V] |
| [openclaw/Peekaboo](https://github.com/openclaw/Peekaboo) | macOS CLI and MCP for screen capture with optional visual questions. 5,639 stars, MIT | Capture only, macOS only; no crop, tile or diff of files | GitHub API | [V] |
| [bigduu/Nova](https://github.com/bigduu/Nova) | Rust computer-use MCP; `zoom_region` recaptures at native resolution with a grid. 27 stars, MIT | Live screen only, no image files, no diff | GitHub API; zoom detail from search | [V], [S] |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | Browser automation and screenshots. 41,194 stars, Apache-2.0 | Browser pages only; no image analysis | GitHub API | [V] |
| [ctoldigital/axuse](https://github.com/ctoldigital/axuse) | Accessibility-tree browser and computer use instead of screenshots. 822 stars | Avoids pixels altogether | GitHub API | [V] |
| [samihalawa/visual-ui-debug-agent-mcp](https://github.com/samihalawa/visual-ui-debug-agent-mcp) | Playwright MCP with screenshots and visual diffs. 85 stars, ISC | Browser-bound | GitHub API | [V] |
| [steipete/conduit-mcp](https://github.com/steipete/conduit-mcp) | Filesystem and web MCP with some image processing and diffing. 75 stars, MIT | Image tools are a side feature | GitHub API | [V] |
| [AeyeOps/mcp-imagemagick](https://github.com/AeyeOps/mcp-imagemagick) | ImageMagick conversion MCP. 15 stars, MIT, last push June 2025 | Conversion only; stale | GitHub API | [V] |

## Visual-regression tools

Built for test suites with baselines, not for an agent looking at an arbitrary pair of images.

| Tool | Stars | Licence | Last push | What it does | What it misses | Mark |
|---|---|---|---|---|---|---|
| [mapbox/pixelmatch](https://github.com/mapbox/pixelmatch) | 7,050 | ISC | 2026-11-24 | Small pixel-diff library with anti-aliasing detection; used by Playwright | Library; returns a count and a diff image, no regions | [V] |
| [dmtrKovalenko/odiff](https://github.com/dmtrKovalenko/odiff) | 3,329 | MIT | 2026-12-09 | Fast SIMD diff CLI and Node bindings | Count, percentage, diff image and changed line indexes; no region list or agent layer | [V] |
| [garris/BackstopJS](https://github.com/garris/BackstopJS) | 7,209 | MIT | 2026-10-10 | Visual regression for web scenarios | Test harness | [V] |
| [reg-viz/reg-cli](https://github.com/reg-viz/reg-cli) | 435 | MIT | 2026-12-18 | Visual regression CLI with HTML report | Per-file changed or unchanged; no region JSON | [V] |
| [lost-pixel/lost-pixel](https://github.com/lost-pixel/lost-pixel) | 1,681 | MIT | 2026-04-22 | Open-source alternative to hosted snapshot services | CI snapshot testing | [V] |
| [chromaui/chromatic-cli](https://github.com/chromaui/chromatic-cli) | 347 | MIT | 2026-12-18 | CLI for the hosted Chromatic service | Hosted service | [V] |
| [argos-ci/argos](https://github.com/argos-ci/argos) | 679 | MIT | 2026-12-17 | Visual-testing platform with an agent CLI and skills | Hosted review of test snapshots | [V] |
| [Playwright `toHaveScreenshot`](https://playwright.dev/docs/test-snapshots) | - | Apache-2.0 | - | Baseline comparison with pixelmatch, `threshold` and `maxDiffPixels` | Pass or fail inside a test; no region JSON for an agent | [V] |
| Hosted visual-regression MCP servers (for example @testivai/mcp) | - | - | - | Expose a hosted service's results to agents | Hosted and vendor-bound | [S] (https://unpkg.com/@testivai/mcp@latest/README.md) |

## Does the gap still hold?

Yes, but it is narrower than PLAN.md said on 16 December [I].

- Two projects with about 1.3k stars each now give agents local crop and region-ranked pixel diff [V]. Both serve text-only models through a vision API, and one sends data off the machine by default [V].
- The single-feature tools closest to the plan (agent-image-diff, image-tiler-mcp-server, Nova) have 3 to 27 stars and are mostly dormant [V].
- Hosts are improving: a higher resolution tier, original-detail image input, and Claude Code keeping original MCP image bytes [V]. None of them crop, tile, grid or diff [V].
- The problem is still open in the host that most of these skills target: issue 82437 was closed as stale, not fixed [V].

No project found does all of the following together [I]: keyless and fully local; aimed at vision-capable agents; native-resolution zoom of files; tiles sized to each model's limits; a coordinate grid; region JSON from diff; one CLI shared by a skill and an MCP server.

### What to change in positioning

- Say "for agents that can already see: no API key, nothing leaves the machine" [I].
- Name agent-vision-toolkit and dsh-vision-router in the README as the choice for text-only models, so the difference is clear [I].
- Lead with a measured result the hosts cannot produce themselves, such as a diff that finds the change DiffSpot-style tests miss ([technical-agent-image-limits.md](technical-agent-image-limits.md#evidence-that-cropping-and-diffing-help)) [I].

### Risks found

- kajisho5/imagemagick-skill comes from an author with a 17k-star skill and already covers crop, montage and compare [V]. If it adds a region diff and tiling, the gap closes [I].
- A host could ship native zoom and diff for files; the platform features above show movement in that direction [I].
