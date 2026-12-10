---
type: decision
description: "lint.py calls a project preference a copy of a global one only when the whole line matches; it parses no keys"
status: decided
basis: verified
key: preferences.copy-rule
tags: [preferences, copy, duplicate, lint, identical, g9]
src: {by: claude-code, at: "2026-12-10T20:04:52Z", commit: 76fbd77, files: [_tools/lint.py#preferences]}
---
# Preference copy by identical line

## Decision
A line of `_shared/preferences.md` is a copy of a line in `{icmem}/preferences.md` when the two are the same after trimming whitespace and a leading `- ` or `* `. No key is parsed out of a line.

## Context
The owner writes preferences in the owner's own format (icmem ADR 0019: "Sy's file, in Sy's format"), so no key syntax can be assumed. The code shows the comparison, not why it stops there (build plan G9).

## Rejected
- Parse a key from each line and compare keys: needs a format the owner never chose.

## Consequences
- Two lines that say the same thing in different words both pass; the same-key-wins rule stays the reader's call at each stage.

## Links
