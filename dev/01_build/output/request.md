# Request: WP6, scripts/archive.py

From the build plan (WP6, gap G14), for the run of 01_build that adds `scripts/archive.py`.

Change: `archive.py <record> [--dead]` sets `reverted` (or `dead`), moves the record to its folder's `_archive/` with exclusive create (an existing target is an error), finds inbound links with `links.py --graph` run as a subprocess, and rewrites each one to the archived path. It does not commit, and acts only inside the repository that holds the record. Standard library only, its own copy of upstream's frontmatter helpers, upstream script style. Re-copied into `_tools/`; tests in `_tools/tests/`.

Acceptance:
1. On a scaffold with two records linking to a lesson, `archive.py` leaves `links.py` at 0 broken and `lint.py` at exit 0, and `git status` shows the move plus the rewritten referrers.
2. `python -I _tools/tests/test_templates.py` passes; `cmp` of `../scripts/*.py` and `_tools/*.py` is silent.
