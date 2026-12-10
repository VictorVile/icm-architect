# 01_write report - run 20261210T210504Z-claude-code

Resumes run 20261210T205551Z-claude-code, whose `check.md` said `fail: part 2` (drafts had no verdict). Its `check.md` and `report.md` were deleted at step 1; both verdict files stayed, since their drafts were still in `output/global/`. Step 4 found both drafts and left them unchanged, so the verdicts still judge their text.

Check: **pass** (`check.md`). Part 2's verdicts were written by a separate small-model checker given run 20261210T205551Z-claude-code.

## Signals
- `20261210T205506Z-claude-code.md` (failing test root-caused, floor 2 outside the small-model part's inputs): the fix is already in commit 00e0670 (`references/promotion-floors.md`, `_tools/lint.py#evidence`); its general shape is `lessons/a-check-part-judges-only-what-its-own-inputs-show.md` (verdict keep-local: its Evidence names `memory/signals/`). Moved from `output/global/`, `src.project` dropped, the decision pointer restored as a `## Links` line.
- `20261210T205506Z-claude-code-2.md` (failing test root-caused, floor 1 judged `src`): the fix is already in commit 00e0670 (`references/promotion-floors.md`); its general shape is `{icmem}/lessons/a-gate-must-not-fail-what-an-earlier-step-requires.md` (global lesson, verdict promote).
- `20261210T205506Z-claude-code-3.md` (adopted decision, a failed Check commits nothing): nothing written. The rule's home is the owner's contract, `memory/01_write/CONTEXT.md` steps 1, 7 and 9 (step 4: a fact with a home outside the shelves gets no record).

No edit was skipped as older. No dispute was opened. `decisions/promotion-floor-2-evidence-check.md` stays open: the signals show the build default works, not the owner's answer.

## Questions for the owner
- Open, unchanged: `decisions/dev-out-of-shipped-repository.md`, `decisions/fork-change-gate-before-eval.md`, `decisions/icmem-path-tilde-form.md`, `decisions/promotion-floor-2-evidence-check.md`.

## Proposals waiting (`../../proposals.md`)
- {icmem}/preferences.md: add "If the plan is wrong, follow the design of record and report it."
