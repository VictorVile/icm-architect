---
type: decision
description: "owner.json's pid is the harness ($PPID), measured: the shell's own $$ dies with each command"
status: decided
basis: verified
key: memory.lock-owner-pid
tags: [lock, owner.json, pid, ppid, harness, dead-owner, e-2w5, g3]
src: {by: claude-code, at: "2026-12-10T20:04:53Z", commit: 8c32997, files: [memory/01_write/CONTEXT.md, _tools/lint.py#mark_stale]}
---
# Lock owner pid is the harness

## Decision
`memory/01_write` writes the harness process into `.icmem-lock/owner.json` as `pid`: `$PPID` in sh. Measured on 2026-12-10, so the plan's "UNVERIFIED" on G3 is closed for sh on Linux.

## Context
A stand-in harness (a long-lived bash running one short sh per command, script `/tmp/wp5/g3.sh`, not kept) took the lock. Output: "1. $PPID is the harness: yes"; "2. harness running: pid 12948 alive, lock owner live"; "3. $$ 12950 is gone while the harness still runs: $$ would read as a dead owner"; "4. lint --mark-stale --run other-run: exit 0" (it printed "skipped: memory/01_write holds the lock"); "5. after kill -9 of the harness: pid 12948 not running, same host: owner dead; the lock stays on disk: owner.json". In this Claude Code session three separate Bash calls printed PPID=509 (the claude process) with $$ 9273, 9281 and 12962.

## Rejected
- `$$`, the shell's own pid: gone after each command, so a live run reads as a dead owner.

## Consequences
- The PowerShell form (`ParentProcessId` of `$PID`) is still unmeasured; Windows is checked by the eval.

## Links
