# Memory lines for a stage contract

What the memory form adds to each of the owner's stage contracts, only after the owner's go (`references/memory.md` in the icm-architect skill, Install). Every other line of the contract stays the owner's. Paths are written for a stage folder at the workspace root (`../` reaches the root); for a stage under `stages/`, each leading `../` becomes `../../`.

## Inputs

Add these Reference lines:
- Reference (every run): `../_shared/install.md` (sets `{icmem}`, the Umbrella folder the next two lines start with)
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson with the same key wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's preferences for every project)
- Reference (every run): `../_shared/preferences.md` (this project's preferences; a line with the same key wins)

When the first code fact creates `map/`, `memory/01_write` proposes `../map/AGENTS.md` as one more line the same way, in `proposals.md`.

## Process

A new step 1, before the owner's first step (the missing-input stop), so no Input is opened before it:
1. Run `python -I _tools/lint.py --mark-stale` (a script, no model): a record whose `path#symbol` pointer no longer resolves gets `basis: stale`, and its shelf's `_index.md` is rebuilt, so this stage reads `(decided, stale)` there.

The owner's steps follow, renumbered. A new last step:
- Run `../_shared/memory-capture.md`.

## Outputs

Add this line:
- step 1's commit, only when it marked a record: the `basis: stale` lines and the `_index.md` lines they change, with a `Sources:` trailer

## Check

A new part 1, before the owner's check, which becomes part 2 and names its checker (each part starts `script:`, `small model:` or `person:`, as the icm-architect skill's SKILL.md states under Check parts):
1. script (from the workspace root): `python -I _tools/lint.py --blocked {NN}_{stage-name}` fails while any open `decisions/` record has `{NN}_{stage-name}` in its `blocks:`, printing `blocked on decisions/{slug}.md`; `check.md` then says `fail: part 1: blocked on decisions/{slug}.md`.
