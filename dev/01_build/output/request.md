# Request: memory/01_write contract gaps from its first fresh-reader runs

From the session that ran `memory/01_write` fresh in this workspace (commits d92aa4f and 0fd6841; `memory/01_write/output/` holds their report, check and verdicts).

Change: close the contract gaps those runs exposed, in the shipped templates and their `dev/` copies, which stay identical.
1. Check part 2 may not read the signals, so it cannot judge promotion floor 2: part 2 judges only the floors it can see; floor 2 is part 1's (`lint.py`).
2. Floor 1 failed on `src` naming the project, which step 3 itself writes: floor 1 judges the rule text, not `src` provenance.
3. A failed Check: say what happens to signals, drafts, the lock and the report, and how the next run resumes (which steps it repeats; step 1 keeps a verdict whose draft has not moved).
4. One signal may carry items for different homes: allow routing each item on its own.
5. keep-local: say exactly which `src` fields go and what "project links restored" means when there are none (`basis: verified` needs `src.commit`).
6. `check.md` for a Check that spans a resumed run.
7. Who runs part 2 when no other-harness runner exists: a separate small-model process the session starts, not the writer; the `{B2: ...}` placeholder stays.

Acceptance:
1. Each gap has its rule in one home in the shipped text; the `dev/` copies are byte-identical to their templates.
2. A script-checked rule has a test that fails before the change.
3. Shipped text cites only what the owner's workspace or the shipped skill resolves; no em dash; only `SKILL.md` and `scripts/index.py` differ from 8bc2f56.
4. Dev tests, dev tools, root `links.py` with skips, the UPSTREAM hash check and the `git archive` check pass.
