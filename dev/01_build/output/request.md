# Request: memory that goes stale when code or a design changes under it (part 1 of 2)

From the session that brainstormed fixes for pilot scenario G-B1 (icmem eval pilot, 2026-12-11): a rollback left a note saying "`db.connect` uses WAL" while the code no longer did, and the pointer check passed it because `db.py#connect` still resolved. The owner added design docs: when a design changes, the docs that depend on it are often not updated (Sy, 05:49 UTC). Owner's go to build: 05:51 UTC.

Part 2 (content pins and a check at stage start) reverses icmem ADR 0021 (no hashes) and ADR 0022 item 4 (no stage-start run), and waits for the owner's answer. This request is the part that conflicts with no decision.

Change, in the shipped templates and scripts and their `dev/` copies, which stay identical:
1. A record states what must hold and why, never what the code is now: one rule in `memory-schema.md`, Rules; the lesson template's `## Lesson` placeholder and the write step's step 3 point at it.
2. `scripts/impact.py`: from a diff, the IDs whose definition changed (a record's slug; a pattern-matched table row, heading or file name), then every document that cites one. It exits 1 until each is edited in the same change or acknowledged as unaffected with a reason. Floor: every citing document accounted for; no count or size threshold.
3. `memory-schema.md` gains `## Citation IDs`, the patterns' one home, shipped with examples only.
4. The write step's Check runs `impact.py`; the walk test gains the item; the extensions list and `SKILL.md`'s references name it.

Acceptance:
1. Each rule has one home in the shipped text; `dev/` copies are byte-identical to their templates.
2. New tests fail without the change: an edited definition lists its citers; a mention-only edit does not; edit or ack accounts for a citer, an ack without a reason does not; record slugs and path IDs; `--base` covers committed work.
3. Shipped text cites only what the owner's workspace or the shipped skill resolves; no em dash.
4. Dev tests, dev tools, root `links.py` with skips and the `git archive` check pass.
