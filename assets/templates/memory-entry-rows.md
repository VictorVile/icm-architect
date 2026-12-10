# Memory rows for the entry file

Rows the memory form adds to the workspace's `AGENTS.md`. They go into the tables the entry already has (`entry.md`'s shape) and are added only after the owner's go (`references/memory.md` in the icm-architect skill, Install). The entry still routes only, within `lint.py`'s line limit for `AGENTS.md`. A `CLAUDE.md` that already exists gets one line, `@AGENTS.md`, also after the owner's go.

## Where things live

| Folder | What it holds |
|---|---|
| `decisions/` | decisions and open questions; catalog `decisions/_index.md` |
| `lessons/` | this project's lessons; catalog `lessons/_index.md`; global ones in `{icmem}/lessons/_index.md` |
| `_shared/preferences.md` | this project's preferences; global ones in `{icmem}/preferences.md` |
| `map/` | facts about the code; entry `map/AGENTS.md` (add this row when the first code fact creates it) |
| `memory/` | the memory form, a recipe of nested forms (`CONTEXT.md`, Memory: recipe); how memory is written and promoted: `memory/CONTEXT.md` |
| `proposals.md` | edits to the owner's files, waiting for the owner |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| finished a task outside any stage | `_shared/memory-capture.md` | its Check passes |
| the owner corrected you | `_shared/memory-capture.md` | its Check passes |
| `memory/signals/` holds a `.md` file (no CLI ran it) | `memory/01_write/CONTEXT.md` | its Check passes |

Do NOT load: `lessons/_archive/`, `decisions/_archive/`, `_templates/`, `_tools/` source.
