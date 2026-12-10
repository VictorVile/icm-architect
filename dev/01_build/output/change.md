# Change: WP6, scripts/archive.py

## Acceptance
1. Two records linking to a lesson, then `archive.py lessons/run-python-through-uv.md` on the sample workspace: `_tools/tests/test_templates.py#test_archive_reverted_lesson` passes. It asserts `links.py` exits 0, `lint.py` exits 0, and `git status` shows the old path deleted, `lessons/_archive/` untracked, both referrers and `lessons/_index.md` modified, and no commit.
2. `python -I _tools/tests/test_templates.py`: 24 passed, 0 failed. `python -m pytest _tools/tests -q`: 24 passed. `cmp` of `../scripts/*.py` with `_tools/*.py`: silent.
3. Refusals (`#test_archive_dead_decision_and_refusals`): `reverted` on a decision, a record already in `_archive/`, an existing target, and a referrer that links by `consumes:` each exit 1 with nothing changed; `--dead` on a decision archives it.

## Beyond the plan
- The archived record's own relative links are rewritten for its new folder; the plan names only inbound links. Without it a moved record's links break, and `links.py` would not see it, since it skips `_archive/`.
- Records already in the destination `_archive/` are scanned for links too, for the same reason.
- The shelf's `_index.md` is rebuilt with `index.py`, not edited: it is generated.

## Files
- `../scripts/archive.py` (new), `_tools/archive.py` (copy), `_tools/tests/test_templates.py` (two tests)
