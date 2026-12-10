---
type: lesson
description: "Give each criterion of a staged check to the part whose allowed inputs hold its evidence; a part asked to judge what it may not read fails every item"
status: active
basis: verified
key: contract.check-part-inputs
tags: [check, gate, criterion, floor, inputs, checker, small-model, script, reader, contract, verdict]
src: {by: claude-code, commit: 00e0670, files: [memory/01_write/references/promotion-floors.md, _tools/lint.py#evidence], at: "2026-12-10T20:56:47Z", event_at: "2026-12-10T20:48:38Z"}
---
# A check part judges only what its own inputs show

## Lesson
When a check is split into parts with different allowed inputs, assign each criterion to a part that may read the evidence for it; move a criterion whose evidence lies outside a part's inputs to a part that can see it (often a script), rather than widening the restricted reader.

## Applies when
Writing or fixing a contract's Check whose parts (script, separate model, reviewer) each have their own allowed or forbidden inputs, and a criterion is assigned to one of them.

## Evidence
> fails: cannot be checked from my allowed inputs; matching the quote requires reading `memory/signals/`, which I am not permitted to read.

## Links
- related [Promotion floor 2 evidence check](../decisions/promotion-floor-2-evidence-check.md) - the open question on how floor 2 is checked, which this lesson's fix answered by default
