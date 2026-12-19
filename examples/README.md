# examples

**Status: Planned.** No examples yet.

## What goes here

Worked examples that match the user stories in the [functional spec](../docs/specs/functional-spec.md#user-stories), and the source for the README's cases section and demo ([ROADMAP.md](../ROADMAP.md#milestone-2-launch-plan-week-37)):

- reading small text in a wide screenshot;
- finding what changed between two UI screenshots;
- looking at every part of a very large image through tiles;
- hiding secrets before sharing a screenshot.

Each example is a folder with input images, the commands run, the JSON they printed and a short README stating what was measured and the caveats.

## Rules

- Images follow the [fixture licence rules](../tests/fixtures/README.md#licence-rules).
- The commands and JSON in each example are run in CI, so they cannot drift from real output.
- Any claim about an agent's result names the agent, model and date, and says how many runs were made.

## Naming rules

One folder per example: `NN-short-name`, for example `01-small-text`, `02-ui-diff`.
