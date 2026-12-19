# Maintaining

How issues, pull requests and labels are handled. Written for the maintainer and any future triagers.

## Triage

New issues get `status/needs-triage` from the issue forms. Work through them oldest first:

1. **Security?** If it describes a vulnerability, hide or edit out the details, ask the reporter to use [SECURITY.md](../SECURITY.md), and move the discussion to a private advisory.
2. **Private data?** If an attached image looks like a real screenshot with personal or company data, hide it and ask for a synthetic one.
3. **Duplicate?** See [Duplicates](#duplicates).
4. **Question?** Convert it to a discussion.
5. **Enough information?** If not, ask a specific question, add `status/needs-info` and remove `status/needs-triage`.
6. **Classify.** Make sure there is one `type/` label and at least one `area/` label. Add `security`, `breaking-change` or `priority/high` if they apply.
7. **Decide.** Replace `status/needs-triage` with one of:
   - `status/accepted`: in scope and wanted. Add it to a milestone if it is planned for a release.
   - `wontfix`: out of scope. Close with a reason and, where it helps, a link to [ROADMAP.md](../ROADMAP.md#out-of-scope).
8. **Invite help.** For accepted work that is small and well defined, add `good first issue` and write down the files involved and the expected result. For larger accepted work the maintainer is not doing soon, add `help wanted`.

Pull requests: check there is a linked accepted issue for features, that the title follows Conventional Commits, and add the labels the release notes need (`type/`, `breaking-change`, `security`).

## Labels

[.github/labels.yml](../.github/labels.yml) is the single source of truth for label names, colours and descriptions. Do not create labels in the GitHub interface without adding them to that file.

| Group | Labels | Meaning |
|---|---|---|
| Type | `type/bug`, `type/feature`, `type/docs`, `type/chore` | What kind of change. Exactly one per issue or pull request. Drives the release notes sections. |
| Status | `status/needs-triage`, `status/needs-info`, `status/accepted`, `status/blocked` | Where it stands. At most one. |
| Area | `area/cli`, `area/json-output`, `area/diff`, `area/tiling`, `area/skill`, `area/mcp`, `area/packaging` | Which part of the project. One or more. |
| Flags | `priority/high`, `breaking-change`, `security`, `good first issue`, `help wanted` | Extra attention. |
| Resolution | `duplicate`, `wontfix` | Why it was closed without a change. Excluded from release notes. |

To apply the file to the repository, there is no sync workflow yet. Run this for each entry, which creates the label or updates it if it exists:

```sh
gh label create "<name>" --color "<colour>" --description "<description>" --force
```

Then delete any default GitHub labels not in the file (`bug`, `enhancement`, `documentation`, `question`, `invalid`) with `gh label delete`, after relabelling anything that uses them. Dependabot pull requests get `type/chore` and `area/packaging` from [.github/dependabot.yml](../.github/dependabot.yml).

## Response targets

Targets for one volunteer maintainer, not guarantees:

| Item | Target |
|---|---|
| First response to a new issue | 7 days |
| First review of a pull request | 7 days |
| Review after the author pushes changes | 7 days |
| Security report acknowledgement | 5 days ([SECURITY.md](../SECURITY.md#what-to-expect)) |

If the maintainer will miss these for more than two weeks, post a pinned discussion saying so.

## Closing and stale policy

There is no stale bot. Issues are closed by a person with a reason.

- `status/needs-info` with no reply from the reporter for 30 days: close with a comment saying it will be reopened when the information arrives.
- Pull requests with requested changes and no activity for 30 days: ask once whether the author wants to continue; close after another 14 days. Credit the author if someone else finishes the work.
- `good first issue` claimed with no progress for 14 days: ask, then offer it to someone else.
- Accepted issues are not closed for age. Re-check them when planning each release and move them to `wontfix` if the plan has changed, saying why.

## Duplicates

1. Find the oldest issue with the most useful discussion; that is the original.
2. Comment on the newer one with a link to the original, add `duplicate`, and close it as "not planned".
3. If the duplicate had new information, such as another reproducer or platform, copy it to the original.
4. Use GitHub's "Mark as duplicate" so the link is visible from both sides.

## Before each release

Follow the checklist in [RELEASES.md](RELEASES.md#release-checklist). Make sure every merged pull request since the last release has a `type/` label, so it lands in the right section of the generated notes.
