# Memory lines for a stage contract

What the memory form adds to each of the owner's stage contracts (icmem ADR 0013, 0018, 0019, 0021), only after the owner's go, through the propose-before-moving flow. Every other line of the contract stays the owner's. Paths are written for a stage folder at the workspace root (`../` reaches the root); for a stage under `stages/`, each leading `../` becomes `../../`.

## Inputs

Add these Reference lines:
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson with the same key wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's global preferences, ADR 0019)
- Reference (every run): `../_shared/preferences.md` (this project's preferences; a line with the same key wins)

When the first code fact creates `map/`, add `../map/AGENTS.md` the same way (A4.6).

## Process

A new step 1, before the owner's first step (upstream's missing-input stop), so no Input is opened before it:
1. Run `python -I _tools/lint.py --mark-stale` (a script, no model): a record whose `path#symbol` pointer no longer resolves gets `basis: stale`, so this stage sees it in the index (ADR 0021).

The owner's steps follow, renumbered. A new last step:
- Run `../_shared/memory-capture.md`.

## Check

A new part 1, before the owner's check, which becomes part 2 and names its checker (the Check grammar in SKILL.md):
1. script (from the workspace root): `python -I _tools/lint.py --blocked {NN}_{stage-name}` fails while any open `decisions/` record has `{NN}_{stage-name}` in its `blocks:`, printing `blocked on decisions/{slug}.md`; `check.md` then says `fail: part 1: blocked on decisions/{slug}.md`.
