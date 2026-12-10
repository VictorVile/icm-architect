---
type: decision
description: "Signals are run outputs: 01_write deletes each once handled, none is committed; the committed report says where each went"
status: decided
basis: verified
key: memory.signal-lifecycle
tags: [signals, run-output, git-rm, commit, report, capture, delete]
src: {by: claude-code, at: "2026-12-10T20:46:07Z", event_at: "2026-12-10T20:43:18Z", commit: 3c2f726, files: [../assets/templates/memory-root-CONTEXT.md, ../assets/templates/memory-capture.md]}
---
# Signals deleted never committed

## Decision
Signals are deleted once handled and never committed; each one's evidence lives in the record it became, and the committed `memory/01_write/output/report.md` names each signal and where it went. The rule text lives in `../assets/templates/memory-root-CONTEXT.md`.

## Context
In the signal of 2026-12-10T20:43:18Z (commit 3c2f726), the phase 3 walk showed the earlier wording "Git keeps it" was false: capture never commits signals, so `git rm` "did not match any files".

## Rejected
- "Git keeps it": no commit ever held a signal, so git kept nothing and `git rm` failed.

## Consequences
- `01_write` deletes handled signals from disk (step 9) and never stages them; a signal still on disk is unhandled.

## Links
