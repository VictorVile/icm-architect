## Memory: recipe

Memory nests the skill's own forms: a Record library in `lessons/` for how a stage should be done; a System map in `map/` for code facts; a Record library in `decisions/` for decisions and open questions; `{icmem}/preferences.md` for the owner's preferences by default and `_shared/preferences.md` for project-specific ones. Global lessons go in the Umbrella shelf `{icmem}/lessons/`. The session that did the work writes its memory in each stage's last Process step, `_shared/memory-write.md`, and a script checks it. A lesson bound for every project goes global only after the small-model Check of `memory/01_promote/`. The form is described in `references/memory.md` of the icm-architect skill.

## Memory: placeholders

`{icmem}` (the Umbrella path) is set once in `_shared/install.md`. `links.py` skips placeholders.

## Memory: choices where icm-architect and the ICM repository differ

The ICM repository is github.com/RinDig/Interpretable-Context-Methodology; its rules are in `_core/CONVENTIONS.md`.
- Entry file `AGENTS.md`, stage folders `NN_name`, one `## Check` that writes `check.md`, Inputs as backticked paths: icm-architect's.
- Size: a contract under 80 lines, a reference under 200: the ICM repository's, since icm-architect gives no line limits.

## Memory: breaks from the skill's rules

- Promotion to global by floors and a small-model Check, with no count and no person gate, against `references/forms.md` (Context map: "The person stays the approval check", "Patterns require three independent occurrences").
- The write step's Check writes no `check.md`: it is a step inside the calling stage, not a stage, so a fail stops that stage and the reply says why.
- A `fail` in `memory/01_promote/check.md` stops the promotion, not the work: the lesson stays in the project, or joins the global lesson that already says it.

## Memory: extensions (outside ICM)

- `lint.py`: a pattern scan for secrets in new and changed records, which ICM does not have; and `status: stale` written when a record's `path#symbol` pointer no longer resolves. Records never copy code, so a broken pointer is the only way one goes stale.
- Concurrency: a lock (`.icmem-lock/`) around the write step only, and `merge=union` on the memory `_index.md` files. ICM leaves concurrency out of its range.
