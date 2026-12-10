# Request: WP9, re-copy, patch list, sync check

From the build plan (WP9).

Change: copy `../scripts/*.py` into `_tools/` again; the patch list in `../UPSTREAM.md` is final as P1 `scripts/index.py` and P2 to P5 `SKILL.md`, every other fork file added and outside the hash base.

Acceptance:
1. `for f in ../scripts/*.py; do cmp "$f" "_tools/${f##*/}"; done` prints nothing.
2. From `..`, the `sha256sum -c` line in `../UPSTREAM.md` fails for exactly the patch-list files, and `git diff --stat 8bc2f56` lists only those plus added files.
