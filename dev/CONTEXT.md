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

## Memory: recipe

Memory nests the skill's own forms: a Record library in `lessons/` for how a stage should be done (the owner's stage `references/` change only by proposal or the owner's correction); a System map in `map/` for code facts; a Record library in `decisions/` for decisions and open questions; `{icmem}/preferences.md` for the owner's preferences by default and `_shared/preferences.md` for project-specific ones. Global lessons go in the Umbrella shelf `{icmem}/lessons/`. Capture is the last Process step of each stage, plus the event rows in `AGENTS.md`; it only flags. A fresh reader of `memory/01_write/` writes the records, and a lesson that meets the promotion floors goes global only after that stage's Check confirms it. The form is described in `references/memory.md` of the icm-architect skill.

## Memory: placeholders

`{icmem}` (the Umbrella path) is set once in `_shared/install.md`. `links.py` skips placeholders; `lint.py` resolves and checks them.

## Memory: choices where icm-architect and the ICM repository differ

The ICM repository is github.com/RinDig/Interpretable-Context-Methodology; its rules are in `_core/CONVENTIONS.md`.
- Entry file `AGENTS.md`, stage folders `NN_name`, one `## Check` that writes `check.md`, Inputs as backticked paths: icm-architect's.
- Size: a contract under 80 lines, a reference under 200: the ICM repository's, since icm-architect gives no line limits.

## Memory: breaks from the skill's rules

- Promotion to global by floors and a small-model Check, with no count and no person gate, against `references/forms.md` (Context map: "The person stays the approval check", "Patterns require three independent occurrences").
- A hardened lesson is deleted when its rule moves into the owner's reference, against "propose `_archive/`, never delete" (SKILL.md, Restructure mode, step 3), so the rule keeps one home; git keeps the lesson.
- Signals are deleted once handled, never committed: they are run outputs, and each one's evidence lives in the record it became; the committed `memory/01_write/output/report.md` names each signal and where it went.
- The capture step's Check writes no `check.md`: capture is a step inside the calling stage, not a stage, so a fail stops its hand-off and the reply says why.
- `_shared/memory-capture.md` points into `memory/01_write/output/` for the report it relays: a factory file reading a stage's output, so the session can tell the owner what was written.
- A stage's step 1 (`lint.py --mark-stale`) may commit, though the stage has not finished: only the `basis: stale` lines and the `_index.md` lines they change.

## Memory: extensions (outside ICM)

- `lint.py --secrets`: a pattern scan for unknown secrets, which ICM does not have.
- `lint.py --mark-stale`: writes `basis: stale` when a record's `path#symbol` pointer no longer resolves, and rebuilds that shelf's `_index.md`. Records never copy code, so a broken pointer is the only way one goes stale.
- `index.py` (an icm-architect fork edit): the `_index.md` line shows the basis when it is `stale` or `not checked`.
- Check parts: a `## Check` may hold ordered parts, each naming its checker; still one gate per stage. The grammar is stated in the icm-architect skill's SKILL.md, under Check parts.
- Concurrency: exclusive create, a lock held for the whole of `memory/01_write`, `merge=union` on the memory `_index.md` files and `proposals.md`, read-only sibling worktrees. ICM leaves concurrency out of its range.
