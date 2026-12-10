# Request: WP7, references/memory.md

From the build plan (WP7), for the run of 01_build that finishes `../references/memory.md`.

Change: the memory form's recipe in upstream's form-reference shape (H1 with a hyphen, "When to use it", target tree, the copy table that `scaffold.py` reads, install slices that replace Build mode steps as a restructure: inventory, propose, the owner's go per file, overlays, then walk). It points to the templates, `types.yaml` and the script docstrings and restates none of them; it points to `system-map.md` for `map/`; it holds the uv line once and the `{B4: ...}` hook placeholder; it ends with "Walk test (this form)" (the six items of the plan's checklist 1b) and "Failure modes".

Acceptance:
1. From the fork root, `python -I scripts/links.py . --skip templates --skip dev` reports 0 broken.
2. `wc -l references/memory.md` is under 200.
3. `scaffold.py` reads its table: `python -I _tools/tests/test_templates.py` passes.
