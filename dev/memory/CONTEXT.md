# memory - where memory gets written and promoted

One stage. It is opened by a **fresh reader**: an agent that has only the folder, not the session that flagged the signal. The folder is the whole job; there are no agent definition files.

| Stage | Reads | Writes | Check |
|---|---|---|---|
| `01_write/` | `signals/`, `_meta/schema.md`, the promotion floors, `{icmem}/lessons/_index.md` | records in `../decisions/`, `../map/`, `../lessons/`; general lessons in `{icmem}/lessons/`; preferences in `{icmem}/preferences.md`; `proposals.md` | scripts, then a fresh small model for lessons bound for global |

## Runner commands
Run from the workspace root.
- Claude Code: `claude -p "Run memory/01_write/CONTEXT.md"` {B2: permission flags}
- Codex: `codex exec "Run memory/01_write/CONTEXT.md"` {B2: permission flags}
- Any other LLM with a CLI: the same sentence, through its non-interactive mode.
- No CLI: nothing runs now. `AGENTS.md` routes the next session here while `signals/` holds a `.md` file.

`01_write` Check part 2 alone runs through the same lines with the sentence `Run memory/01_write/CONTEXT.md Check part 2 for run {id}`.

A fresh run of this stage never runs `../_shared/memory-capture.md`, so memory never captures its own writing.

## Signals
`signals/{stamp}-{harness}.md`, one file per signal, shaped as `../_shared/memory-capture.md` step 2 says. A signal is a run output: `01_write` deletes it once handled, after its evidence is in a record or the report says why nothing was written. Signals are never committed; the committed `01_write/output/report.md` names each one and where it went. A signal still on disk is unhandled.

## The only learner
Claude Code auto memory and Codex Memories stay off in this workspace, so this folder is the only thing that learns: a second learner would give a fact a second home. The owner turns them off at install.
