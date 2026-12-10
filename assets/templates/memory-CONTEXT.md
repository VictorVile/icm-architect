# memory - where memory gets written and promoted (icmem ADR 0018)

One stage. It is opened by a **fresh reader**: an agent that has only the folder, not the session that flagged the signal. The folder is the whole job; there are no agent definition files (ICM A1.4, A1.24 "folders + one agent").

| Stage | Reads | Writes | Check |
|---|---|---|---|
| `01_write/` | `signals/`, `_meta/schema.md`, the promotion floors, `{icmem}/lessons/_index.md` | records in `../decisions/`, `../map/`, `../lessons/`; general lessons in `{icmem}/lessons/`; preferences in `{icmem}/preferences.md`; `proposals.md` | scripts, then a fresh small model for lessons bound for global (A1.6) |

## Runner commands (code steps name their command, A1.25)
Run from the workspace root.
- Claude Code: `claude -p "Run memory/01_write/CONTEXT.md"` {B2: permission flags}
- Codex: `codex exec "Run memory/01_write/CONTEXT.md"` {B2: permission flags}
- Any other LLM with a CLI: the same sentence, through its non-interactive mode.
- No CLI: nothing runs now. `AGENTS.md` routes the next session here while `signals/` holds a file.

A fresh run of this stage never runs `../_shared/memory-capture.md`, so memory never captures its own writing.

## Signals
`signals/{stamp}-{harness}.md`, one file per signal. A signal is a run output: `01_write` clears it once handled (B5.6), after its evidence is in the record. Git keeps it. A signal still on disk is unhandled (status on disk, A1.9).
