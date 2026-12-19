# Agent and model image limits

Checked on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks). These numbers change often; recheck before any release that changes a [fit profile](../specs/fit-profiles.md).

## Summary

- Every model API resizes large images, but the rules differ by vendor and now by model tier [V].
- Coding agents add their own resizing on top, and most do not say exactly when [V].
- The vendors' own advice for small detail is to crop the region and send the crop [V].
- Tiles of 1,024 px fit the standard tiers of all three vendors without further resizing [I], which is why [tile](../specs/commands/tile.md) defaults to it.

## Anthropic API

Source: https://platform.claude.com/docs/en/build-with-claude/vision and https://platform.claude.com/docs/en/build-with-claude/vision-coordinates, read in full [V].

| Item | Value | Mark |
|---|---|---|
| Formats | JPEG, PNG, GIF (first frame only), WebP | [V] |
| Maximum dimensions | 8000 x 8000 px | [V] |
| More than 20 images in a request | A stricter per-image limit applies; the documented safe rule is no side over 3,000 px | [V] |
| File size | 10 MB per image on the API; 5 MB on Bedrock | [V] |
| Request size | 128 MB on the first-party API | [V] |
| Token cost | `ceil(w/28) x ceil(h/28)`: one token per 28 x 28 px patch | [V] |
| Standard tier | Long edge up to 1,568 px and up to 1,568 visual tokens | [V] |
| High-resolution tier | "Claude 4.7 and later": long edge up to 2,576 px and up to 4,784 visual tokens | [V] |
| Resize rule | Largest aspect-preserving size within both the edge and the token limit; the token limit usually decides. Then padded to a multiple of 28 | [V] |
| Worked example | 1920 x 1080 becomes 1456 x 819 on the standard tier, unchanged on the high tier | [V] |
| Opt-out | `"transformations": {"oversized_image": "error"}` returns a 400 instead of resizing | [V] |
| Computer use | Screenshots or zoom images over the limits in a tool result are rejected, not resized | [V] |
| Advice for small detail | Crop the region and send the crop, offsetting coordinates by the crop origin; heavy JPEG compression hurts text; images under 200 px are less accurate | [V] |

## OpenAI API

Source: https://developers.openai.com/api/docs/guides/images-vision (platform.openai.com redirects there) [V].

| Item | Value | Mark |
|---|---|---|
| Formats | PNG, JPEG, WebP, non-animated GIF | [V] |
| Request limits | Up to 512 MB and 1,500 images per request; a hard cap of 30,000 patches per image after resizing | [V] |
| Detail levels | `low`, `high`, `original` (named for OCR, small objects and computer use where supported), `auto` | [V] |
| Patch models | 32 x 32 px patches, scaled to a per-model patch budget, then multiplied by a per-model factor | [V] |
| Example, gpt-5.5 | `high`: 2,500 patches, 2,048 px longest side. `original`: 10,000 patches, 6,000 px longest side | [V] |
| Tile models (gpt-4o, 4.1, 5.1) | Fit within 2048 x 2048, then shortest side to 768, then 512 px tiles | [V] |

## Google Gemini API

Source: https://aistudio.google.com/docs/image-understanding (ai.google.dev redirects there) and https://aistudio.google.com/docs/media-resolution.md.txt [V].

| Item | Value | Mark |
|---|---|---|
| Formats | PNG, JPEG, WebP, HEIC, HEIF | [V] |
| Images per request | Up to 3,600 | [V] |
| Inline request size | 20 MB in total; larger files go through the Files API | [V] |
| Token cost | 258 tokens if both sides are 384 px or less; otherwise tiled at 768 x 768, 258 tokens per tile | [V] |
| `media_resolution` (Gemini 3) | Low 280, medium 560, high 1,120, ultra high 2,240 tokens per image; default 1,120 | [V] |

## Coding agents

| Agent | What happens to images | Source | Mark |
|---|---|---|---|
| Claude Code, Read tool | Reads PNG, JPEG, GIF, WebP. "Resizes and recompresses large images" to fit model limits, so detail can be lost. Suggests cropping with ImageMagick and reading the crop. Refuses images over 128 MB | https://code.claude.com/docs/en/tools-reference | [V] |
| Claude Code, MCP image results | Shown inline but may be scaled or compressed. Since v2.1.283 the original bytes are saved under the session's tool-results folder and the path is given to the model. Not saved with `--no-session-persistence` | https://code.claude.com/docs/en/mcp | [V] |
| Claude Code, pasted images | Compressed to the same budget as Read-tool images, per changelog lines quoted in issues; the two issues cite different versions | https://github.com/anthropics/claude-code/issues/45477, https://github.com/anthropics/claude-code/issues/58233 | [V] |
| Claude Code, size threshold | Issue 58233 reports that blurriness depends on file size on disk, not pixel area: a 4K PNG read blurry, and the same pixels read sharply after lossless-palette compression. Closed as stale without a reply | https://github.com/anthropics/claude-code/issues/58233 | [V] |
| Claude Code, computer-use zoom | Issue 82437: on a 5120 x 1440 display the screenshot became about 1568 x 441 and zoom upscaled it, so 12 px text was unreadable. Closed as stale | https://github.com/anthropics/claude-code/issues/82437 | [V] |
| Codex CLI | `--image` / `-i` attaches images; images can be pasted. No documented size limits | https://learn.chatgpt.com/docs/developer-commands?surface=cli, https://learn.chatgpt.com/docs/image-inputs | [V] |
| Codex CLI, resizing code | Maximum 2,048 px for high detail (2,500 patches); 6,000 px for original detail (10,000 patches); JPEG re-encoded at quality 85 | https://raw.githubusercontent.com/openai/codex/main/codex-rs/utils/image/src/lib.rs | [V] |
| Codex CLI, `view_image` | Sends original detail for newer models behind an under-development flag, merged 3 March 2026. Whether it is on by default could not be confirmed | https://github.com/openai/codex/pull/13050 | [V] |
| Cursor | The docs at cursor.com redirect to docs.grok.com/build. Images by drag and drop or paste; no limits stated for the editor agent. Cloud agents: 4 MB per image file | https://docs.grok.com/build/agents-window/agent/prompting, https://docs.grok.com/build/agents-window/help/ai-features/cloud-agents | [V] |
| Cursor, rename | Announced 30 November 2026 as Grok Build | https://testingcatalog.com/cursor-becomes-grok-build-with-a-rewritten-agents-window | [W] |
| OpenCode | Sends PNG, JPEG, GIF, WebP. Resizes by default to at most 2,000 x 2,000 px and 5 MiB of base64; with resizing off, oversized images are rejected. The `read` tool uses the same limits | https://opencode.ai/docs/attachments.md | [V] |

## Evidence that cropping and diffing help

| Work | Finding | Source | Mark |
|---|---|---|---|
| DiffSpot (2026) | On 4,400 web-interface pairs, the best of 13 models found 40.7% of true changes; all were under 23% recall on the hard tier | https://arxiv.org/abs/2605.29615 | [V] |
| V* (2023) | Model-guided visual search improves answers on high-resolution, cluttered images | https://arxiv.org/abs/2312.14135 | [V] |
| MLLMs Know Where to Look (ICLR 2025) | Models often attend to the right region even when wrong; cropping there improves small-detail accuracy without training | https://arxiv.org/abs/2502.17422 | [V] |
| ZoomEye (2024) | Training-free zoom search; large gains on high-resolution benchmarks | https://arxiv.org/abs/2411.16044 | [S] |
| Zoom-Refine (2025) | Model predicts a box, the region is cropped at full resolution, the model revises its answer | https://arxiv.org/abs/2506.01663 | [S] |
| Set-of-Mark (2023) | Marks drawn on segmented regions improve visual grounding | https://arxiv.org/abs/2310.11441 | [V] |
| Grid-augmented vision (2024) | A 9 x 9 grid overlay raised localisation IoU from 0.27 to 0.56 in one setting | https://arxiv.org/abs/2411.18270 | [V] |
| Grids can hurt | One benchmark reports a grid lowering a 7B model's score by about 20%; another found grids helped one model and hurt another | https://arxiv.org/pdf/2502.12084, https://arxiv.org/pdf/2604.22875 | [S] |

## What this means for the design

- Report, in `inspect`, what each model tier will do to the image: the resized size and the scale factor. That tells the agent when it needs `zoom` or `tile` [I].
- Size tiles and crops so the agent's host will not resize them again; the 1,024 px default fits the Anthropic standard tier (37 x 37 patches, 1,369 tokens), OpenAI high detail and two by two Gemini tiles [I].
- Never send an image over a host limit in a tool result: Anthropic computer use rejects it [V], and OpenCode rejects it when resizing is off [V].
- Keep the grid on a separate output image, never on the image the agent reads for detail, because grids help some models and hurt others [I].
- Put the numbers in one place, the [fit profiles](../specs/fit-profiles.md), so a change in a vendor's limits is a one-table change [I].
