# Request: phase 3 fix round

From the session that ran the three phase 3 verifiers (reports V1-design, V2-walk, V3-mech).

Change: fix the blocker (stage step 1 marks stale but `_index.md` still reads `(decided)`) and the majors of all three reports, plus cheap minors, without breaking anything. Not in scope: `{B2: ...}` and `{B4: ...}` (the owner decides; keep them grep-able, but make an unresolved one reported, not silent); README install routes (upstream; say in UPSTREAM.md how to install without `dev/`).

Acceptance:
1. After a stage's step 1 (`lint.py --mark-stale`) on a broken pointer, `_index.md` reads `(decided, stale)` and is committed, with no `index.py` run by hand; the dev test asserts it.
2. Each fix has a test or repro that failed before it.
3. Shipped text cites only what the owner's workspace or the shipped skill resolves; only `SKILL.md` and `scripts/index.py` differ from 8bc2f56.
4. Dev tests, dev tools, root `links.py` with skips, the UPSTREAM hash check and the `git archive` check pass.
