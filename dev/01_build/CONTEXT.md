# 01_build - one change to the skill tree

One job: make one change to the skill tree at `../../` (one work package), with the tests that show it holds.

## Inputs
- Working (this run): `output/request.md` (the change and its acceptance lines, written by the session that starts the run)
- Reference (every run): `../../UPSTREAM.md` (which upstream files may change: the patch list)
- Reference (every run): `../../references/memory.md` (the copy table: which template lands where)
- Reference (every run): `../_shared/install.md` (sets `{icmem}`, the Umbrella folder the lines below start with)
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson that links one as overridden wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's preferences for every project)
- Reference (every run): `../_shared/preferences.md` (this project's preferences)

Do NOT load: `../02_verify/`, earlier runs' `output/`, upstream files the change does not touch, the icmem design repository beyond the ADR a decision record names.

## Process
1. If an input is missing or empty, stop and say which.
2. Make the change in `../../`. An upstream file outside the patch list stays as upstream wrote it; a new patch gets its row in `../../UPSTREAM.md` in the same commit.
3. If `../../scripts/` changed, copy it again: `cp ../scripts/*.py _tools/`.
4. Write `output/change.md`: each acceptance line of the request with the command run and its result, then the files changed.
5. Commit the change with `output/change.md`.
6. Run `../_shared/memory-write.md`.

## Outputs
- the change, committed -> `../../`
- `change.md` -> `output/`

## Check
script (from the workspace root): `python -I _tools/tests/test_templates.py`, `python -I _tools/lint.py`, `python -I _tools/links.py` and `python -I _tools/quotes.py` each exit 0. Writes `output/check.md`, line 1 `pass` or `fail: {why}`. The owner then reads `output/change.md` against the request.
