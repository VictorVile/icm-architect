# Change: intent-not-state rule and the impact check (part 1 of 2)

Each acceptance line of `request.md`, with the command run and its result.

1. One home per rule, copies identical. The intent rule lives in `memory-schema.md`, Rules; `lesson.md` and `memory-write.md` step 3 point at it. Citation ID patterns live in `memory-schema.md`, Citation IDs. `test_tools_copies_are_current` and the template tests pass: `dev/_meta/schema.md`, `dev/_shared/memory-write.md`, `dev/_templates/lesson.md` and `dev/_tools/impact.py` are byte-identical to their sources.
2. New tests (`impact.py` is new, so each fails before this change with no such file): `test_impact_lists_citers_of_an_edited_definition`, `test_impact_ignores_a_mention_only_edit`, `test_impact_accounted_for_by_edit_or_ack`, `test_impact_ids_from_record_slugs_and_paths`, `test_impact_base_covers_committed_work`, `test_write_check_runs_impact`. `python -I dev/_tools/tests/test_templates.py`: 47 passed, 0 failed.
3. No em dash and no owner name in added files (`test_no_em_dashes`, `test_no_owner_name_in_shipped_files` pass). Shipped text cites only the skill's own files (Restructure step 4 in `SKILL.md`).
4. From `dev/`: `lint.py`, `links.py`, `quotes.py` exit 0. Root `links.py --skip templates --skip dev`: 0 broken. UPSTREAM hash check: `SKILL.md` alone fails, as its patch row P5 (updated) says. `test_install_archive_leaves_dev_out` passes.

## Measured on real history (icmem design repository, `design/`)

`impact.py --base {commit}^` at six past design commits, with patterns `^\|\s*\**([DOGC]\d+)\b` and `path: docs/adr/(\d{4})-`:

| Commit | What it changed | Citing documents edited in the same commit | Not edited |
|---|---|---|---|
| 2296c06 | C7, edit in place | 15 | 24 |
| 22c302a | no-copy rule scoped to facts | 6 | 25 |
| bc82e73 | stale check runs first in every stage (ADR 0021) | 3 | 11 |
| 5739c20 | O6, shelves never link into stages | 3 | 29 |
| 91bd29c | ADR 0022 | 102 | 60 |
| fb3e777 | ADR 0022 follow-ups | 1 | 15 |

Spot check, bc82e73: ADR 0021 gained "runs at the start of every stage"; `icm-skeleton/CONTEXT.md` (line 20) and `_tools/README.md` cite 0021, describe the stale check and were not edited. Some of the "not edited" are real misses, some are unaffected; the ack line records which. A first version that treated every file name as an ID listed 33 to 77 per commit, mostly citers of `SPEC-ICM` and `GLOSSARY`; file names now count only for memory records (one fact per file).

## Known limits
- A document that restates a decision without its ID is invisible to the script; only the intent and one-home rules prevent it.
- `--base` must be the commit the work began from; the write step says so, and a wrong base lists too little.
- An ADR edit lists every document that cites the ADR, even when the edit touched one section.

## Files changed
`scripts/impact.py` (new), `assets/templates/memory-schema.md`, `assets/templates/memory-write.md`, `assets/templates/lesson.md`, `assets/templates/memory-root-CONTEXT.md`, `references/memory.md`, `SKILL.md`, `UPSTREAM.md`; `dev/` copies; `dev/CONTEXT.md`; `dev/_tools/tests/test_templates.py`.
