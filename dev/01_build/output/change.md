# Change: WP9, re-copy, patch list, sync check

## Acceptance
1. `cp ../scripts/*.py _tools/`, then `cmp` of each `../scripts/*.py` with `_tools/`: prints nothing.
2. From `..`: the `sha256sum -c --quiet` line in `UPSTREAM.md` exits 1 with exactly `SKILL.md: FAILED` and `scripts/index.py: FAILED` (2 of 25). `git diff --name-status 8bc2f56` outside `dev/` lists `M SKILL.md`, `M scripts/index.py`, and every other path as `A`.
3. `UPSTREAM.md`'s patch list already reads P1 `scripts/index.py`, P2 to P5 `SKILL.md`, and "Every other fork file is added"; no edit was needed.

## Also run
- From `dev/`: `test_templates.py` and `pytest` 24 passed; `lint.py` 0 problems; `--secrets` 0 problems; `links.py` 0 broken; `quotes.py` ok; `index.py decisions lessons` leaves the indexes unchanged.
- From `..`: `scripts/links.py . --skip templates --skip dev` 0 broken; `git archive HEAD | tar -t` has 0 `dev/` paths and holds `SKILL.md`, `UPSTREAM.md`, `references/memory.md`, `scripts/lint.py`, `scripts/archive.py`.

## Files
- none in the skill tree; `_tools/` copies already current.
