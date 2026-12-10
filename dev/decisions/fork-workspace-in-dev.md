---
type: decision
description: "The fork's own workspace stays in dev/, export-ignored, not shipped; installs use git archive (Sy, Needs Sy #1)"
status: decided
basis: speaker's account
key: fork.workspace-folder
tags: [dev, workspace, export-ignore, git-archive, install, needs-sy-1]
src: {by: claude-code, at: "2026-12-10T20:16:07Z", event_at: "2026-12-10T20:01:00Z", commit: 3ad0054, files: [../.gitattributes, _tools/tests/test_templates.py#test_install_archive_leaves_dev_out]}
---
# Fork workspace in dev

## Decision
The fork's workspace stays in `dev/`, export-ignored, and is not shipped; an install uses `git archive`.

## Context
Needs Sy item 1 of the build plan. At 2026-12-10T20:01:00Z Sy chose "In dev/ (not shipped)" on the card "Where should the fork's own memory workspace live?" (verbatim). Reasons the build gave for `dev/`: method apart from instance (ICM A2.12, B1.11); at the root, `quotes.py` exits 1 on upstream `assets/templates/concept.md` and `links.py` breaks on `entry.md` (both measured by the planner); an install copies the whole folder (README L25-35).

## Rejected
- The repository root: not chosen by Sy; it would also break `quotes.py` and `links.py` on upstream templates, as measured above.

## Consequences
- `02_verify` is no longer blocked by this question.
- `../.gitattributes` keeps `dev/ export-ignore`; `test_install_archive_leaves_dev_out` guards it.

## Links
