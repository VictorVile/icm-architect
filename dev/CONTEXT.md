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

Memory nests the skill's own forms: a Record library in `lessons/` for how a stage should be done; a System map in `map/` for code facts; a Record library in `decisions/` for decisions and open questions; `{icmem}/preferences.md` for the owner's preferences by default and `_shared/preferences.md` for project-specific ones. Global lessons go in the Umbrella shelf `{icmem}/lessons/`. The session that did the work writes its memory in each stage's last Process step, `_shared/memory-write.md`, and a script checks it. A lesson bound for every project goes global only after the small-model Check of `memory/01_promote/`. The form is described in `references/memory.md` of the icm-architect skill.

## Memory: placeholders

`{icmem}` (the Umbrella path) is set once in `_shared/install.md`. `links.py` skips placeholders.

## Memory: choices where icm-architect and the ICM repository differ

The ICM repository is github.com/RinDig/Interpretable-Context-Methodology; its rules are in `_core/CONVENTIONS.md`.
- Entry file `AGENTS.md`, stage folders `NN_name`, one `## Check` that writes `check.md`, Inputs as backticked paths: icm-architect's.
- Size: a contract under 80 lines, a reference under 200: the ICM repository's, since icm-architect gives no line limits.

## Memory: breaks from ICM

- Promotion to global by floors and a small-model Check, with no count and no person gate, against `references/forms.md` (Context map: "The person stays the approval check", "Patterns require three independent occurrences").
- The write step's Check writes no `check.md`: it is a step inside the calling stage, not a stage, so a fail stops that stage and the reply says why.
- A `fail` in `memory/01_promote/output/check.md` stops the promotion, not the work: the lesson stays in the project, or joins the global lesson that already says it.
- Preferences grow while the work runs. ICM sets them once, at setup: the questionnaire's answers go into `_shared/` and "no run should ever re-ask them" (`assets/templates/questionnaire.md` in the icm-architect skill), and the ICM repository bakes its questionnaire answers into the workspace files once (`_core/CONVENTIONS.md`, Questionnaire). Here a session adds the owner's own verbatim words to `{icmem}/preferences.md` or `_shared/preferences.md` while it works, and commits them in the repository it wrote (`_shared/memory-write.md`, steps 2, 5 and 6). Nothing inferred goes in: a wording of the session's own waits for the owner's go.
- `{icmem}` stays a placeholder in every contract and `AGENTS.md` row that names it, read from its one line in `_shared/install.md` (Memory: placeholders), against the ICM repository's `_core/placeholder-syntax.md`, where setup replaces every placeholder and is done only when none remains. Writing the path into each file would copy one fact into every file that names it, against the skill's invariant 8: one home per fact; a link beats a copy.

## Memory: extensions (outside ICM)

- `lint.py`: a pattern scan for secrets in new and changed records, which ICM does not have; and `status: stale` written when a record's `path#symbol` pointer no longer resolves. Records never copy code, so a broken pointer is the only way one goes stale.
- `impact.py`: the skill's Restructure step 4 (a file with a live referrer moves only if every referrer is updated in the same change) applied to edits as well as moves, and to citations by ID as well as by path. It lists every document that cites an ID the change edited, and fails until each is updated or acknowledged as unaffected. ICM names referrers by hand; this names them by script.
- Concurrency: a lock (`.icmem-lock/`) around the write step only, and `merge=union` on the memory `_index.md` files. ICM leaves concurrency out of its range.
