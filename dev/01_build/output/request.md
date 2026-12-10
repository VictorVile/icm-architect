# Request: WP8, SKILL.md patches P2 to P5

From the build plan (WP8, gaps G20, G21, G31), for the run of 01_build that patches `../SKILL.md`.

Change:
- P2: the description gains the trigger "add memory to this workspace" (icmem ADR 0017).
- P3: a forms-table row after System map: Memory, "shelves of records plus one writer stage, nested in another form", "agents should keep what they learn across runs".
- P4: one paragraph after the invariants stating the Check grammar once (invariant 6 untouched; `references/core.md` and `assets/templates/stage-CONTEXT.md` untouched, G20); one walk-test bullet after the last one: "Does every Check part name its checker and its inputs?"
- P5: the References list gains `references/memory.md`, "Memory: see references/memory.md" for its templates (no list copy), and one-liners for `lint.py` and `archive.py`.
- README L17 and forms.md L5 stay as upstream wrote them (G31).

Acceptance:
1. `git diff 8bc2f56 -- SKILL.md` shows only additions (the description line excepted: P2 is an insertion inside it).
2. No em dash.
3. `python -I scripts/links.py . --skip templates --skip dev` from the fork root reports 0 broken.
