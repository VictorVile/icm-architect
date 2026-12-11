# Request: re-verify round 3 findings, floor 1 against Evidence, a tighter 01_write contract

From the session that read the re-verify of the fork at 00e0670 (its new major N2, minors N1 to N12, and the prior minors it lists as still open), plus one fault from a real `memory/01_write` run: Check part 2 kept a lesson local on floor 1 because its `## Evidence` quote named `memory/signals/`.

Change, in the shipped templates and scripts and their `dev/` copies, which stay identical:
1. Check part 2 can resolve `{icmem}` from its own reads (N2).
2. Floor 1 judges the rule (title, `description`, `key`, `tags`, `## Lesson`, `## Applies when`), not the quoted Evidence and not `src`; said in `promotion-floors.md` and in Check part 2.
3. The other findings where the fix is clear and stays inside the design; each one left is named with its reason in `change.md`.
4. The `memory/01_write` contract loses restatement without losing a rule: where a fact has a home (`_meta/schema.md`, `promotion-floors.md`, the Check grammar in SKILL.md, `memory/CONTEXT.md`), the contract points there.

Acceptance:
1. Each rule has one home in the shipped text; `dev/` copies are byte-identical to their templates; the `B2` and `B4` placeholders and `README.md` are unchanged.
2. A script-checked rule has a test that fails before the change.
3. Shipped text cites only what the owner's workspace or the shipped skill resolves; no em dash; only `SKILL.md` and `scripts/index.py` differ from 8bc2f56.
4. Dev tests (both runners), dev tools, root `links.py` with skips, the UPSTREAM hash check and the `git archive` check pass.
