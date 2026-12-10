# Change: phase 3 fix round

Step 1 (`lint.py --mark-stale`) was run after the change instead of first: 0 marked stale. `lint.py --blocked 01_build`: ok.

## Acceptance
1. `--mark-stale` rebuilds the `_index.md` of each shelf it marks (index.py beside lint.py) and commits it with the `basis:` lines when the index differs from HEAD only in those records' lines. `test_mark_stale` now asserts `(decided, stale)`, the `Sources:` trailer naming `decisions/_index.md`, and a clean `git status`, with no manual `index.py`; `test_mark_stale_rebuilds_an_index_left_behind` covers an already-stale record whose line was never rebuilt.
2. The new tests run against the scripts at a6dfc91 (old `lint.py`, `archive.py`, new test file): 11 failed, 20 passed. At HEAD: 31 passed. New: faults pattern-trailing-newline, install-line-missing, template-placeholder-left, keep-out-unfilled, signal-shape, file-suffix-capitals; tests for the B2 warning, non-UTF-8 records, tracebacks (types.yaml as list or empty, basis as string, schema `properties: []`, 5000 nested `[`, a folder named `dir.md`, a dangling `.md` symlink, `owner.json` = `[1]`), `--blocked ./01_build` and `01_build/`, `--blocked --run x`, staged and UTF-16 secrets, CRLF kept by `--mark-stale`, `--run` with no lock, `archive.py` on a record named in an Inputs list.
3. `grep -E '[AB][0-9]\.[0-9]+|ADR [0-9]{4}|SPEC|plan G'` over the shipped files outside `UPSTREAM.md`: no hit. `UPSTREAM.md` keeps the ADR ids and says they are maintainer provenance. `git diff --stat 8bc2f56` over upstream paths: only `SKILL.md` and `scripts/index.py`.
4. `test_templates.py` 31 passed, `pytest` 31 passed; from `dev/`: `lint.py` 0 problems (2 B2 warnings), `--secrets` 0, `links.py` 0 broken, `quotes.py` ok, `index.py decisions lessons` unchanged; root `scripts/links.py --skip templates --skip dev` 0 broken; the hash check fails for exactly `SKILL.md` and `scripts/index.py`; `git archive HEAD` holds 0 `dev/` paths; `cmp scripts/*.py dev/_tools/` silent.

## Files
- `scripts/lint.py`, `scripts/archive.py` (and their `dev/_tools/` copies); `dev/_tools/tests/test_templates.py`, `scaffold.py`.
- `assets/templates/`: every memory template; `references/memory.md`; `UPSTREAM.md`.
- `dev/` mirror: the copy rows re-copied, `install.md` text, both stage contracts, `AGENTS.md`, root `CONTEXT.md` memory section.
