# Change: WP8, SKILL.md patches P2 to P5

## Acceptance
1. `git diff 8bc2f56 -- SKILL.md`: 6 lines added, 1 line replaced. The replaced line is the description (P2), the same text with `"add memory to this workspace",` inserted after "context map,"; YAML holds it on one line, so an insertion shows as a replaced line.
2. `grep -c` of the em dash in `SKILL.md`: 0.
3. `python -I scripts/links.py . --skip templates --skip dev` from the fork root: 8 files, 18 links and inputs checked, 0 broken.
4. `python -I _tools/tests/test_templates.py`: 24 passed; `lint.py`, `links.py`, `quotes.py` from `dev/` exit 0.

## Notes
- P3's row ends with a link to `references/memory.md`, since Build step 2 sends the agent to `forms.md`, which does not hold the memory form.
- P4: the Check grammar is stated once, in `SKILL.md`, after the invariants. Invariant 6, `references/core.md` L50 ("Exactly one check") and `assets/templates/stage-CONTEXT.md` L24 are untouched: a Check with parts is still one gate, so they stay true (plan G20, icmem ADR 0017 "touches only SKILL.md").
- P5: new bullets only; the upstream template and scripts bullets are unchanged, and "the five forms" (L118) still describes `forms.md`, which holds five. `README.md` L17 stays (plan G31, listed as drift in `UPSTREAM.md`).
- `UPSTREAM.md` already lists P2 to P5 for `SKILL.md`.

## Files
- `../SKILL.md`
