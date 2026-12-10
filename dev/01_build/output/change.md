# Change: WP7, references/memory.md

## Acceptance
1. `python -I scripts/links.py . --skip templates --skip dev` from the fork root: 8 files, 15 links and inputs checked, 0 broken.
2. `wc -l references/memory.md`: 136 (under 200, ICM B2.18).
3. `python -I _tools/tests/test_templates.py`: 24 passed, 0 failed; `scaffold.py` builds the sample workspace from the copy table.

## Notes
- The copy table rows are unchanged from WP4; its intro no longer names the dev path `dev/_tools/tests/scaffold.py`, since `dev/` never ships.
- Sections: When to use it, What memory is (pointers only; the recipe, breaks and extensions stay in `memory-root-CONTEXT.md`), Target tree, Copy table, Install (slices 0 to 5, replacing Build mode steps 1 and 3 to 5 as a restructure), Running it (points at docstrings and contracts), Walk test (this form) (the six items of the plan's checklist 1b), Failure modes.
- The uv line appears once (slice 5); the hook line carries `{B4: ...}`.

## Files
- `../references/memory.md`
