# 01_write report - run 20261210T204759Z-claude-code

Resumes run 20261210T204351Z-claude-code (commit d92aa4f), whose Check failed at part 2 for lack of a small-model runner. This run redid the Check: part 1 passed again, and part 2 is the two verdict files a separate small-model checker wrote in `global/`. Check: pass (`check.md`). Steps 2-6 were not redone; their records are in d92aa4f.

## Signals
- `20261210T204318Z-claude-code-4.md` (failing test root-caused, CRLF): `../../lessons/normalize-crlf-after-a-strict-bytes-decode.md`, moved from `global/` by verdict keep-local (floor 1: `src` names this project; floor 2: the checker could not read the signals). Signal deleted.
- `20261210T204318Z-claude-code-5.md` (answer that cost a search, jsonschema `$`): `../../lessons/python-jsonschema-pattern-dollar-is-not-ecma.md`, moved from `global/` by verdict keep-local (same floors). Signal deleted.

On the move, `src.project` was dropped (it is a global lesson's provenance); `src.commit` stays, since `basis: verified` requires it. Neither draft had project links to restore. Nothing was promoted, so `{icmem}` has no commit from this run.

No edit was skipped as older. No dispute was opened.

## Questions for the owner
- Open from the last run, unchanged: `decisions/dev-out-of-shipped-repository.md` and `decisions/icmem-path-tilde-form.md`.

## Proposals waiting (`../../proposals.md`)
- {icmem}/preferences.md: add "If the plan is wrong, follow the design of record and report it."
