---
type: decision
description: "Open: does the fork's own workspace stay in dev/ (export-ignored) or move to the repository root?"
status: open
basis: needs the speaker
key: fork.workspace-folder
blocks: [02_verify]
tags: [dev, workspace, export-ignore, git-archive, install, needs-sy-1]
src: {by: claude-code, at: "2026-12-10T20:04:46Z", commit: ed6a72e, files: [../.gitattributes, _tools/tests/test_templates.py#test_install_archive_leaves_dev_out]}
---
# Fork workspace in dev

## Decision
Open: should the fork's workspace live in `dev/` (export-ignored) instead of at the repository root? The build uses `dev/` and installs with `git archive` until Sy answers.

## Context
Needs Sy item 1 of the build plan. Reasons given for `dev/`: method apart from instance (ICM A2.12, B1.11); at the root, `quotes.py` exits 1 on upstream `assets/templates/concept.md` and `links.py` breaks on `entry.md` (both measured by the planner); an install copies the whole folder (README L25-35). Sy has a pending card on this question.

## Rejected
- none yet: the question is open.

## Consequences
- Blocks `02_verify` until Sy answers. If the answer is the root, the workspace moves and `../.gitattributes` loses `dev/ export-ignore`.

## Links
