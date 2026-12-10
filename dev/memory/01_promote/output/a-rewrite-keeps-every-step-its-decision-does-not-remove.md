---
type: lesson
description: "When a contract is rewritten under a decision that amends it, check each step the old text had against the decision's list of what goes; a step not on that list stays"
status: "speaker's account"
key: contract.rewrite-under-amendment
tags: [rewrite, amend, amendment, adr, contract, regression, what-goes, dropped-step, carry-over]
src: {by: claude-code, project: icm-architect, commit: 03681fe, files: [../assets/templates/memory-write.md], at: "2026-12-10T23:30:00Z"}
---
# A rewrite keeps every step its decision does not remove

## Lesson
Before committing a contract rewritten under a decision that amends the old one, list every step and clause of the old text and check each against the decision's list of what goes: anything not on that list is carried into the new text, or the decision is amended first.

## Applies when
A stage contract, step file or reference is rewritten as a whole because a new decision supersedes or amends the design it came from.

## Evidence
> ADR 0012, as amended by 0022, keeps the sibling-worktree read in the write step's bank check. The previous `01_write` L27 had `git worktree list --porcelain`, labelled `[{branch}, unmerged]`. The new step 3 searches only "the home, its `_archive/` and `{icmem}/lessons/`". 0022 never removed it.

Signal: a failing check, the fork's verification run (finding F1); the same rewrite also dropped the bank check's other homes (finding F7).

## Links
