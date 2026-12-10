# icm-architect fork - the pipeline

The flow in one line: build one change to the skill tree, then verify the whole fork before any project installs it.

| Stage | Job |
|---|---|
| `01_build` | one change to the skill tree |
| `02_verify` | check the whole fork, end to end |

Each stage's own `CONTEXT.md` holds its inputs, outputs and check.

Factory (stable, every run): `_shared/`, `_meta/`, `_templates/`, `_tools/`.
Product (new each run): the skill tree at `../` (method), changed by `01_build`, plus each stage's `output/`. This folder is the instance; the skill tree is the method, and the two stay apart (ICM A2.12). `dev/` is export-ignored, so an install never carries it:
`git archive --prefix=icm-architect/ HEAD | tar -x -C <skills dir>` (run from the repository root).

`_tools/` holds copies of `../scripts/`, the way an install copies them. A change to `../scripts/` is re-copied here in the same commit; `_tools/tests/` fails while a copy is out of date.

Status is whatever exists: a stage is complete when its `output/` holds an artifact and any `check.md` there says pass. A placeholder that only keeps the empty folder in git does not count.

## Memory: recipe (A1.13)

This section is appended to the workspace's root `CONTEXT.md`; it never replaces the owner's text. It names the recipe, the placeholders, the source choices and the recorded breaks and extensions, because ICM puts explanations in the folder's `CONTEXT.md` (A2.11) and asks that every break be written where it happens (A1.0).

Memory nests ICM's own forms (A1.12): a Record library in `lessons/` for how a stage should be done, with the owner's stage `references/` changed only by proposal or the owner's correction; a System map in `map/` for code facts; a Record library in `decisions/` for decisions and open questions; `{icmem}/preferences.md` for the owner's preferences by default and `_shared/preferences.md` for project-specific ones (icmem ADR 0019). Global lessons go in the Umbrella shelf `{icmem}/lessons/` (A1.12, A3.4). Capture is the last Process step of each stage, plus the event rows in `AGENTS.md`; it only flags. A fresh reader of `memory/01_write/` writes the records, and a lesson that meets the promotion floors goes global only after that stage's Check confirms it (ADR 0018).

## Memory: placeholders

`{icmem}` (the Umbrella path) is set once in `_shared/install.md`. `links.py` skips placeholders; `lint.py` resolves and checks them.

## Memory: where ICM's two sources disagree

- Entry file: `AGENTS.md` (icm-architect).
- Stage folders: `NN_name` (icm-architect).
- Gate: one `## Check`; a non-person check writes `check.md` (icm-architect). No Checkpoints or Audit sections.
- Inputs: backticked paths, working vs reference (icm-architect).
- Size: a contract under 80 lines, a reference under 200 (ICM repo, B2.18); icm-architect gives no line limits.

## Memory: breaks from ICM (A1.0)

- Promotion by floors and a small-model Check, no count and no person gate: departs from A3.23 and A3.22 (ADR 0018).
- A hardened lesson is deleted when its rule moves into the owner's reference: departs from A1.17's "never delete", so the rule keeps one home; git keeps the lesson.

## Memory: extensions (outside ICM)

- `lint.py --secrets`: ICM has no pattern scan for unknown secrets (ADR 0015).
- `lint.py --mark-stale`: writes `basis: stale` when a record's `path#symbol` pointer no longer resolves (ADR 0021). Records never copy code, so a broken pointer is the only way one goes stale.
- `index.py` (fork edit, ADR 0021): the `_index.md` line shows the basis when it is `stale` or `not checked`.
- Check parts: a `## Check` may hold ordered parts, each naming its checker; still one gate per stage (ADR 0017, A1.6, A2.5). The grammar is stated in SKILL.md.
- Concurrency: exclusive create, a lock held for the whole of `memory/01_write`, `merge=union` on `_index.md` and `proposals.md`, read-only sibling worktrees. ICM says this is outside its range (B1.8, A1.26).
