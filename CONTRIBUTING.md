# Contributing

Thanks for your interest. The project is pre-release: the 0.1.0 code exists but has not been released or tested with real screenshots, so the most useful help right now is evidence and review, not pull requests with features.

## Before you start

Read [PLAN.md](PLAN.md), [ROADMAP.md](ROADMAP.md) and [RESEARCH.md](RESEARCH.md). Research notes mark claims `[V]` (page opened), `[S]` (search summary only) or `[I]` (inference). Do not turn an `[S]` or `[I]` claim into a promise in docs or the README without checking it first.

Search existing issues and discussions before opening a new one.

## Ways to help before code exists

- **Failure cases.** Describe an agent task that went wrong because the image was downscaled: image size, what the agent was asked, what it missed. Use the Ideas discussion category.
- **Contract review.** Comment on [docs/CLI-CONTRACT.md](docs/CLI-CONTRACT.md). Field names, coordinate conventions and exit codes are hardest to change after v0.1.
- **Test images.** Point to public images with a clear licence that we can store as fixtures. Never send private screenshots.
- **Decisions.** Comment on the proposed records in [docs/adr/](docs/adr/README.md).

## Proposing work

- **Bugs:** use the bug report form. Include the command, the JSON output and a synthetic or public input image.
- **New commands:** use the command request form. Explain the agent task it unblocks and why an existing command cannot do it.
- **Other features:** open an issue first and wait for `status/accepted` before writing code. Pull requests for features without an accepted issue may be closed.
- **Breaking changes**, including any change to JSON output: open an issue and agree the approach first. See [what counts as breaking](docs/CLI-CONTRACT.md#what-counts-as-a-breaking-change).
- **Security problems:** follow [SECURITY.md](SECURITY.md). Do not open a public issue.

## First contributions

Issues labelled `good first issue` are small, have a clear expected result and name the files involved. Comment on the issue to say you are working on it, so two people do not do the same work. If you go quiet for two weeks, the issue may be offered to someone else.

`help wanted` marks accepted work the maintainer would welcome help with; these can be larger.

## Making a change

1. Set up your environment as described in [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).
2. Branch from `main`. Keep one problem per pull request.
3. Add a regression test for any behaviour change. [docs/TESTING.md](docs/TESTING.md) says which kind.
4. Update user documentation and add an entry under `Unreleased` in [CHANGELOG.md](CHANGELOG.md) when users will notice the change.
5. Run the local checks listed in DEVELOPMENT.md. They match CI.
6. Open the pull request with the template and link the issue.

### Commit messages and pull request titles

Use [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): summary`, for example `fix(diff): merge regions that touch at a corner`. Pull requests are squash-merged, so the pull request title becomes the commit on `main` and must follow the same format. Mark breaking changes with `!` after the type or scope and explain the migration in the description. Types and scopes are listed in [DEVELOPMENT.md](docs/DEVELOPMENT.md#commits).

### Rules for every change

- Keep image processing local. No network calls, uploads or API keys.
- State units and coordinate conventions explicitly in code, JSON and docs.
- Never commit credentials, private images or screenshots, data you have no rights to, or material belonging to an employer.
- Test fixtures must be synthetic or openly licensed, small, and stripped of metadata unless the test is about metadata.

## Review

The maintainer reviews for scope, correctness, JSON compatibility, tests, security and documentation. Response targets, which are targets and not guarantees from a single volunteer maintainer:

- First response to a new issue or pull request: within 7 days.
- Follow-up review after you push changes: within 7 days.

If you hear nothing after 14 days, a polite comment on the thread is welcome. Approval does not guarantee a merge, and the maintainer may close work that does not fit the plan. Avoid force-pushing after review has started; add commits instead, since they are squashed on merge.

## Licence and credit

Contributions are accepted under the repository's [MIT licence](LICENSE). There is no contributor licence agreement and no sign-off requirement. Only submit work you have the right to share. Contributors are credited in release notes and Git history; see [CONTRIBUTORS.md](CONTRIBUTORS.md).

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).
