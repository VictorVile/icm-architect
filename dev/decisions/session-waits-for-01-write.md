---
type: decision
description: "B6: the session waits for 01_write; the first measured wait is 59 seconds, by-hand route, not a fresh reader"
status: decided
basis: verified
key: memory.write-wait
tags: [b6, o9, wait, timing, 01_write, fresh-reader, runner, b2]
src: {by: claude-code, at: "2026-12-10T20:06:08Z", commit: 27c0d3f, files: [memory/CONTEXT.md, _shared/memory-capture.md]}
---
# Session waits for 01 write

## Decision
The working session waits for `memory/01_write` (icmem SPEC, O9: decided by Sy). B6 asks for the wait to be measured before anything changes it. First measurement: 59 seconds from hand-off to lock removed, for 10 signals.

## Context
Run `20261210T200455Z-claude-code`, clock `date -u` in the session's shell: hand-off 20:04:52Z (signals committed at 9fad119), lock taken 20:04:55Z, lock removed 20:05:51Z (commit 27c0d3f), report written before 20:06:08Z. The session had no Agent tool, and the claude CLI in the container printed "Authentication error · Claude Code isn't signed in inside this container", so the agent that wrote the signals ran `01_write` from its contract. That is not a fresh reader: the time includes that agent's own model turns and no start-up of a new session. Check part 2 did not run (no lesson bound for global).

## Rejected
- Pick a timeout or a background run now: no measurement of a real fresh reader exists yet, and O9 stands.

## Consequences
- Each later `01_write` run adds its times here, edited in place. A fresh-reader time (a subagent or a runner from `memory/CONTEXT.md` once B2 is settled) is the number any change to O9 rests on.

## Links
