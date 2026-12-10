---
type: decision
description: "Open: does lint.py check a draft lesson's Evidence verbatim against the signal files, since quotes.py cannot?"
status: open
basis: needs the speaker
key: memory.promotion-floor-2-check
blocks: [02_verify]
tags: [promotion, floor, evidence, quotes, lint, needs-sy-2]
src: {by: claude-code, at: "2026-12-10T20:04:47Z", commit: 76fbd77, files: [memory/01_write/references/promotion-floors.md, _tools/lint.py#evidence]}
---
# Promotion floor 2 evidence check

## Decision
Open: promotion floor 2 said "`quotes.py` passes", but unmodified `quotes.py` checks 0 quotes in lesson Evidence (measured by the planner). Should `lint.py` check a draft's Evidence verbatim against the signal files during the Check, while the signals are still on disk? The build uses this default: floor 2 names `lint.py`, and `lint.py` does the check.

## Context
Needs Sy item 2 of the build plan. Signals are cleared only at `01_write` step 8, after the Check, so the quotes can still be checked then.

## Rejected
- none yet: the question is open.

## Consequences
- Blocks `02_verify` until Sy answers. Another answer changes the floor text and `lint.py#evidence`.

## Links
