# 01_build - one change to the skill tree

One job: make one change to the skill tree at `../../` (one work package), with the tests that show it holds.

## Inputs
- Working (this run): `output/request.md` (the change and its acceptance lines, written by the session that starts the run)
- Reference (every run): `../../UPSTREAM.md` (which upstream files may change: the patch list)
- Reference (every run): `../../references/memory.md` (the copy table: which template lands where)
- Reference (every run): `../_shared/install.md` (sets `{icmem}`, the Umbrella folder the next two lines start with)
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson with the same key wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's preferences for every project)
- Reference (every run): `../_shared/preferences.md` (this project's preferences; a line with the same key wins)

Do NOT load: `../02_verify/`, earlier runs' `output/`, upstream files the change does not touch, the icmem design repository beyond the ADR a decision record names.

## Process
1. Run `python -I _tools/lint.py --mark-stale` (a script, no model): a record whose `path#symbol` pointer no longer resolves gets `basis: stale`, and its shelf's `_index.md` is rebuilt, so this stage reads `(decided, stale)` there.
2. If an input is missing or empty, stop and say which.
3. Make the change in `../../`. An upstream file outside the patch list stays as upstream wrote it; a new patch gets its row in `../../UPSTREAM.md` in the same commit.
4. If `../../scripts/` changed, copy it again: `cp ../scripts/*.py _tools/`.
5. Write `output/change.md`: each acceptance line of the request with the command run and its result, then the files changed.
6. Commit the change with `output/change.md`.
7. Run `../_shared/memory-capture.md`.

## Outputs
- the change, committed -> `../../`
- `change.md` -> `output/`
- step 1's commit, only when it marked a record: the `basis: stale` lines and the `_index.md` lines they change, with a `Sources:` trailer

## Check
Ordered parts; the first failure stops (the Check grammar in SKILL.md).
1. script (from the workspace root): `python -I _tools/lint.py --blocked 01_build` fails while any open `decisions/` record has `01_build` in its `blocks:`, printing `blocked on decisions/{slug}.md`; `check.md` then says `fail: part 1: blocked on decisions/{slug}.md`.
2. script (from the workspace root): `python -I _tools/tests/test_templates.py`, `python -I _tools/lint.py`, `python -I _tools/links.py` and `python -I _tools/quotes.py` each exit 0. Writes `output/check.md`, line 1 `pass` or `fail: part 2: {why}`.
3. person: the owner reads `output/change.md` against the request.
