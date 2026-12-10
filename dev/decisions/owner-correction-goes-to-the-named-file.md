---
type: decision
description: "01_write routes the owner's verbatim correction that names an owner's file to that file, as worded; one signal, one home"
status: decided
basis: verified
key: memory.owner-correction-home
tags: [routing, owner-correction, verbatim, references, _shared, lesson, preference, one-home, phase-3]
src: {by: claude-code, at: "2026-12-10T20:46:07Z", event_at: "2026-12-10T20:43:18Z", commit: 3c2f726, files: [../assets/templates/memory-01_write-CONTEXT.md]}
---
# Owner correction goes to the named file

## Decision
`memory/01_write` step 3 gives one signal one home, and its first route sends the owner's verbatim correction that names one of the owner's files (a stage's `references/`, `_shared/`) to that file, as worded; the rule text lives in `../assets/templates/memory-01_write-CONTEXT.md`, step 3.

## Context
The phase 3 walk found three homes for one owner correction: a lesson, the owner's reference, and a preference. The build adopted this rule (signal of 2026-12-10T20:43:18Z, commit 3c2f726): it follows the approval table (the owner's verbatim correction applies to the owner's files) and the lessons decision (how a stage is done is a lesson, not the owner's reference); a preference is how the owner wants things in every project.

## Rejected
- Leaving the three homes open: one correction could land in a lesson, the reference and a preference at once, against one home per fact.

## Consequences
- An owner correction that names no file is a lesson; one about every project is a preference; one that names an owner's file edits that file (step 6).

## Links
