# icm-architect fork - the workspace that builds it

The fork's own ICM workspace: it builds and verifies the memory form in the skill tree at `../`, and keeps what it learns in memory. Nothing here ships: `git archive` leaves `dev/` out.

## Where things live

| Folder | What it holds |
|---|---|
| `CONTEXT.md` | the pipeline, the factory and product split, the install command, the memory recipe |
| `01_build/`, `02_verify/` | the pipeline, in execution order |
| `_shared/` | factory: capture step, install answers, project preferences |
| `_meta/` | the record rules: schema, types, keep-out list |
| `_templates/` | blank record starters: a new record is a copy |
| `_tools/` | copies of `../scripts/`; `tests/` holds the dev tests |
| `decisions/` | decisions and open questions; catalog `decisions/_index.md` |
| `lessons/` | this project's lessons; catalog `lessons/_index.md`; global ones in `{icmem}/lessons/_index.md` |
| `_shared/preferences.md` | this project's preferences; global ones in `{icmem}/preferences.md` |
| `map/` | facts about the code; entry `map/AGENTS.md` (add this row when the first code fact creates it) |
| `memory/` | the memory form, a recipe of nested forms (`CONTEXT.md`, Memory: recipe); how memory is written and promoted: `memory/CONTEXT.md` |
| `proposals.md` | edits to the owner's files, waiting for the owner |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| starting a change to the skill tree | [01_build](01_build/CONTEXT.md) | the stage's check |
| a build is done and the owner asks for verification | [02_verify](02_verify/CONTEXT.md) | the stage's check |
| asked for status | scan `*/output/`, any `check.md`, and `decisions/_index.md` for open questions | report what exists |
| finished a task outside any stage | `_shared/memory-capture.md` | its Check passes |
| the owner corrected you | `_shared/memory-capture.md` | its Check passes |
| `memory/signals/` holds a `.md` file (no CLI ran it) | `memory/01_write/CONTEXT.md` | its Check passes |

Do NOT load: `lessons/_archive/`, `decisions/_archive/`, `_templates/`, `_tools/` source.

## The one rule

Nothing moves to the next stage until the last one's check passes.
