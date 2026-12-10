---
type: decision
description: "Open: how are fork changes gated until the B3 eval scenarios exist and the E1 gate can run?"
status: open
key: fork.change-gate
tags: [eval, gate, b3, e1, branch, merge, needs-sy-3]
src: {by: claude-code, at: "2026-12-10T21:55:32Z", commit: ed6a72e}
---
# Fork change gate before eval

## Decision
Open: the eval gate cannot run until the B3 scenarios exist. How are fork changes gated until then? The build uses this default: all work stays on the local branch `claude/project-thread-q8oj6s`, and nothing merges to the fork's default branch until E1 runs.

## Context
Needs Sy item 3 of the build plan. The eval stays in the icmem repository's `eval/`, not in this fork. Its scenarios now exist, but were written for the fresh-writer shape and need rewriting before they apply (icmem ADR 0022, Consequences).

## Rejected
- none yet: the question is open.

## Consequences
- A passing `02_verify` does not lift this: nothing merges until E1 runs or the owner answers.

## Links
