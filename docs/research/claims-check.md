# Claims check

Checked on 18 December 2026. Each claim from [PLAN.md](../../PLAN.md) and the first version of [RESEARCH.md](../../RESEARCH.md) (collected 16 December 2026) was opened at its source. Star counts below are from the GitHub API on 18 December 2026. Marks are explained in [README.md](README.md#evidence-marks).

Status values: **Confirmed**, **Corrected** (the right value is given), **Partly true**, **Could not verify**, **Not checked** (the maintainer's own work).

## Evidence that the pattern works

| Claim | Status | Value on 18 December 2026 | Source | Mark |
|---|---|---|---|---|
| kajisho5/ffmpeg-skill has 17.2k stars | Corrected (grew) | 17,569 stars | https://github.com/kajisho5/ffmpeg-skill | [V] |
| ffmpeg-skill gained 11.2k stars in the last month | Could not verify | Stargazer history API returned 404; OSSInsight shut down | https://api.ossinsight.io | [V] for the failure |
| ffmpeg-skill is MIT | Confirmed | MIT | https://github.com/kajisho5/ffmpeg-skill | [V] |
| ffmpeg-skill is pure Python standard library, "no cloud, no API keys" | Confirmed, with additions | README states no cloud, no API keys, standard library. Optional local speech engines. It also ships an npm installer, an MCP server and an MCP registry `server.json` | https://github.com/kajisho5/ffmpeg-skill | [V] |
| ffmpeg-skill was created in September | Confirmed | Created 3 September 2026 | https://github.com/kajisho5/ffmpeg-skill | [V] |
| ffmpeg-skill has 1,148 commits | Corrected | 1,164 commits on the default branch | https://github.com/kajisho5/ffmpeg-skill | [V] |
| bradautomates/claude-video has 23.8k stars, MIT, 33 commits, created April | Confirmed | 23,859 stars, MIT, 33 commits, created 24 April 2026, last push 25 September 2026 | https://github.com/bradautomates/claude-video | [V] |
| Oldcircle/geo-sleuth has 8.7k stars and 105 commits | Confirmed | 8,714 stars, 105 commits, MIT, created 18 September 2026 | https://github.com/Oldcircle/geo-sleuth | [V] |
| geo-sleuth's README leads with "Located to within 2 m" | Mostly confirmed | The phrase is the caption under the hero GIF, after the title and tagline | https://github.com/Oldcircle/geo-sleuth | [V] |
| The star counts may not be organic | Still open | Star counts cannot show this | - | [I] |
| One repository showed 16k stars a day after creation | Could not verify | The repository is not named in the first notes, and star history is unavailable | - | - |

## Claims in PLAN.md "Why this one"

| Claim | Status | What the sources show | Source | Mark |
|---|---|---|---|---|
| Two single-author skills of the same shape passed 17,000 stars | Partly true | The two are claude-video (23,859) and ffmpeg-skill (17,569). claude-video has one contributor with all 33 commits. ffmpeg-skill has 29 contributors: the owner with 477 commits, an account named `claude` with 250, bot accounts and about 23 people with 1 to 4 commits each. Better wording: "two skills, each led by one maintainer" | https://github.com/bradautomates/claude-video, https://github.com/kajisho5/ffmpeg-skill | [V] |
| No image skill has an audience yet; the ones found have 5 and 6 stars | Corrected | The 5 and 6 star repositories are confirmed (below). But two projects with about 1.3k stars each now give agents local crop and pixel-diff tools with region JSON: Anionex/agent-vision-toolkit (1,270) and ysr666/dsh-vision-router (1,324). Both are aimed at text-only models and need a vision API. See [competitors.md](competitors.md) | https://github.com/Anionex/agent-vision-toolkit, https://github.com/ysr666/dsh-vision-router | [V] |
| The coding-agent audience is far larger than the computer-vision audience | Supported | Vendor computer-vision skills have 49 and 60 stars (below), while general coding-agent skills reach tens of thousands | See base rates below | [I] |
| It reuses the 900-megapixel tiling work in Lannotex | Not checked | The maintainer's own work | - | - |

## Evidence that the niche is empty

| Claim | Status | Value on 18 December 2026 | Source | Mark |
|---|---|---|---|---|
| jlouage/Image-Editing-Claude-Skill: 5 stars, MIT, 3 commits | Confirmed | 5 stars, MIT, 3 commits, created 2 March 2026, no push since that day | https://github.com/jlouage/Image-Editing-Claude-Skill | [V] |
| tn0123/one-shot-ui: 6 stars, MIT | Confirmed | 6 stars, MIT. The owner is spelt `TN0123`. 96 commits, last push 18 July 2026. Describes itself as screenshot diffing for coding agents | https://github.com/TN0123/one-shot-ui | [V] |
| Image skills exist inside larger collections (image-processing, imagemagick, image-forge) | Confirmed | 17 code-search hits for `skills/image-processing/SKILL.md`, all in small repositories. 16 for imagemagick, including TerminalSkills/skills (245 stars, Apache-2.0), a generic ImageMagick how-to. image-forge lives in tdimino/minoan-starter-kit (42 stars, MIT) and routes edits to ImageMagick, sips, Pillow or a hosted model | https://github.com/TerminalSkills/skills, https://github.com/tdimino/minoan-starter-kit | [V] |
| No dominant repository was found | Corrected | Still no dominant local, keyless inspection tool, but see the 1.3k-star projects above | [competitors.md](competitors.md) | [I] |

## Evidence of the problem

| Claim | Status | What the source says | Source | Mark |
|---|---|---|---|---|
| A bug report says computer-use zoom returns blurry crops where a roughly 3.3x downsample destroys 12-pixel text | Confirmed | anthropics/claude-code issue 82437, opened 30 July 2026 on a 5120x1440 Windows display. The screenshot became about 1568x441 and `zoom` appeared to upscale the downsampled capture. Closed for inactivity with the stale label on 8 October 2026, not fixed | https://github.com/anthropics/claude-code/issues/82437 | [V] |
| The DiffSpot paper (arXiv 2605.29615) asks whether VLMs can spot fine-grained UI differences | Confirmed, with results | Submitted 28 May 2026. 4,400 web-interface pairs. The best of 13 models found 40.7% of true changes, and every model was under 23% recall on the hard tier | https://arxiv.org/abs/2605.29615 | [V] |
| Argos markets visual testing as "give your agent eyes" | Confirmed | Blog post dated 21 July 2026, updated 1 December 2026. Argos also ships agent skills for its CLI and pull-request review | https://argos-ci.com/blog/visual-testing-ai-coding-agents | [V] |

## Trending agent skills

The first notes gave names without owners. Owners found and counts refreshed:

| Name in first notes | Repository | Stars then | Stars on 18 December 2026 | Licence | Created | Mark |
|---|---|---|---|---|---|---|
| anatomy | wheresryan22/anatomy | 31.6k | 31,769 | MIT | 2026-10-08 | [V] |
| unslop | heydamir/unslop | 30.7k | 31,403 | CC-BY-4.0 | 2026-10-29 | [V] |
| pixelfx | patch-gg/pixelfx | 13k | 13,182 | MIT | 2026-10-30 | [V] |
| logo-design-skill | kaankiziltug/logo-design-skill | 9.4k | 9,571 | MIT | 2026-09-26 | [V] |
| rea-video | JuneYaooo/rea-video | 19.6k | 19,984 | Apache-2.0 | 2026-10-29 | [V] |
| rust-anything | erkamyaman/rust-anything | 17k | 17,342 | MIT | 2026-11-16 | [V] |
| fast-anything | EL4CTEO/fast-anything | 7.7k | 7,824 | Apache-2.0 | 2026-11-21 | [V] |
| floorplan | haydenschmitty/floorplan | 8.4k | 8,453 | MIT | 2026-10-27 | [V] |
| mobile-agent-testers | pierridotite/mobile-agent-testers | 4.8k | 4,978 | MIT | 2026-11-16 | [V] |

All found through GitHub search with the API (https://api.github.com/search/repositories).

## Base rates

Rerun with the GitHub search API on 18 December 2026 (https://api.github.com/search/repositories):

| Query | First notes | 18 December 2026 | Status | Mark |
|---|---|---|---|---|
| `topic:agent-skills created:>=2026-09-01` | 38,800 | 41,218 | Corrected (grew) | [V] |
| same, `stars:>1000` | 86 | 89 | Corrected | [V] |
| same, `stars:>5000` | 14 | 14 | Confirmed | [V] |
| `topic:claude-code created:>=2026-11-01` | 40,648 | 43,167 | Corrected (grew) | [V] |
| same, `stars:>1000` | 37 | 43 | Corrected | [V] |

About 0.2% of new `agent-skills` repositories pass 1,000 stars [I].

| Claim | Status | Value | Source | Mark |
|---|---|---|---|---|
| voxel51/fiftyone-skills has 49 stars | Confirmed | 49, Apache-2.0, last push 23 November 2026 | https://github.com/voxel51/fiftyone-skills | [V] |
| roboflow/computer-vision-skills has 60 stars | Confirmed | 60, Apache-2.0, last push 16 December 2026 | https://github.com/roboflow/computer-vision-skills | [V] |

## Money

| Claim | Status | Value | Source | Mark |
|---|---|---|---|---|
| ffmpeg-skill has a Sponsor button | Confirmed | `.github/FUNDING.yml` names a GitHub Sponsors account | https://github.com/kajisho5/ffmpeg-skill | [V] |
| ccusage (19.9k, MIT) shows corporate sponsors | Confirmed, moved | 19,941 stars, MIT. Moved to the `ccusage/ccusage` organisation; main language now Rust. Sponsor tiers in the README; 23 current sponsors, one a recognisable company | https://github.com/ccusage/ccusage | [V] |

## PLAN.md packaging recipe

| Claim | Status | Notes | Source | Mark |
|---|---|---|---|---|
| Taken from eight repositories that reached thousands of stars | Could not verify | The eight are not named. Checked against the three named above | - | - |
| One ability, local, no API keys | Confirmed for ffmpeg-skill | - | https://github.com/kajisho5/ffmpeg-skill | [V] |
| `SKILL.md` plus a scripts folder, with `.claude-plugin`, `.codex-plugin` and `.agents/plugins` | Corrected | These folders exist in the hosts' formats, but Codex now prefers a root `plugin.json` and treats `.codex-plugin/plugin.json` as a fallback. `.agents/plugins/marketplace.json` is a Codex marketplace location. See [technical-mcp-and-skills.md](technical-mcp-and-skills.md) | https://developers.openai.com/codex/plugins/build/ | [V] |
| Python scripts that use only the standard library or run with `uv run` | Confirmed for ffmpeg-skill | - | https://github.com/kajisho5/ffmpeg-skill | [V] |
| MIT licence | Confirmed for all three | - | GitHub API | [V] |
| 100 to 1,100 commits within one to three months is typical | Corrected | Range among the three: 33 (claude-video), 105 (geo-sleuth), 1,164 (ffmpeg-skill in about three and a half months) | GitHub API | [V] |
| A hero image or GIF at the top | Partly true | geo-sleuth has a hero GIF. claude-video opens with an install table and no GIF | https://github.com/Oldcircle/geo-sleuth, https://github.com/bradautomates/claude-video | [V] |

## PLAN.md risks

| Claim | Status | Notes | Source | Mark |
|---|---|---|---|---|
| Agents can already call Pillow or ImageMagick directly | Confirmed, stronger | The Claude Code docs themselves suggest cropping large images with ImageMagick and reading the crop | https://code.claude.com/docs/en/tools-reference | [V] |
| Nothing stops a better-known author from shipping the same thing | Confirmed, concrete | The ffmpeg-skill author published kajisho5/imagemagick-skill (4 stars, last push 6 December 2026) with crop, montage and an SSIM compare | https://github.com/kajisho5/imagemagick-skill | [V] |
| Creative and visual skills are a very crowded category | Confirmed | See the trending table above | - | [V] |
