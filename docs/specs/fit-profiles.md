# Fit profiles

**Status: Draft**, 18 December 2026.

A fit profile names the size rules of a model tier, so a command can say whether an output will reach the model without being resized again. `inspect` reports every profile; `zoom` and `tile` take one with `--fit`.

Numbers come from [technical-agent-image-limits.md](../research/technical-agent-image-limits.md), checked on 18 December 2026. They describe the model API. Hosts such as Claude Code or OpenCode may resize further, and that is not modelled here [I].

## Profiles

| Profile | Longest side | Pixel or token budget | Token estimate | Source | Mark |
|---|---|---|---|---|---|
| `anthropic-standard` | 1,568 px | 1,568 tokens of 28 x 28 px patches | `ceil(w/28) x ceil(h/28)` | https://platform.claude.com/docs/en/build-with-claude/vision | [V] |
| `anthropic-high` | 2,576 px | 4,784 tokens of 28 x 28 px patches | `ceil(w/28) x ceil(h/28)` | same | [V] |
| `openai-high` | 2,048 px | 2,500 patches of 32 x 32 px (gpt-5.5 example) | `ceil(w/32) x ceil(h/32)` before the per-model factor | https://developers.openai.com/api/docs/guides/images-vision | [V] |
| `openai-original` | 6,000 px | 10,000 patches of 32 x 32 px (gpt-5.5 example) | as above | same | [V] |
| `gemini` | none stated | 768 x 768 px tiles | 258 per tile, or 258 if both sides are 384 px or less | https://aistudio.google.com/docs/image-understanding | [V] |
| `opencode-default` | 2,000 px | 5 MiB of base64 | none | https://opencode.ai/docs/attachments.md | [V] |
| `none` | - | - | - | - | - |

## Resize rule used for estimates

For the Anthropic and OpenAI profiles: the largest aspect-preserving size whose longest side and patch count are both within the profile [V] for Anthropic, [I] for OpenAI. Anthropic's page gives a reference procedure; the implementation must match its worked example, 1920 x 1080 to 1456 x 819 on the standard tier [V].

For `gemini`: no resize; `fits` is `true` when the image is one tile or less [I].

## Defaults

- `inspect` reports all profiles except `none`.
- `zoom` and `tile` use `none` unless `--fit` is given, except that `tile` derives its default tile size of 1,024 px from fitting `anthropic-standard`, `openai-high` and `gemini` at once [I].

## Maintenance

- Profiles are data, kept in one table in the package, with the date they were checked.
- A change to a profile's numbers is not a breaking change to the JSON contract, but it is listed in the changelog.
- Removing or renaming a profile is breaking.
- Recheck vendor pages before every minor release.
