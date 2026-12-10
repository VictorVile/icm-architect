# 01_write report - run 20261210T204351Z-claude-code

Check: fail at part 2 (no small-model runner; see `check.md`). Part 1 passed. Nothing moved from `global/`: both drafts wait there, and their two signals stay on disk, unhandled, so the next run's Check can still match their Evidence (floor 2).

## Signals
- `20261210T204318Z-claude-code.md` (adopted decision, `{icmem}` ~/ form): `decisions/icmem-path-tilde-form.md`, open, since signal -6 asks the owner whether it stands. The rule's wording already lives in `_shared/install.md` and `../assets/templates/install.md`; the record holds the failure and the question.
- `20261210T204318Z-claude-code-2.md` (adopted decision, owner-correction route): `decisions/owner-correction-goes-to-the-named-file.md`, decided. The rule text stays in `../assets/templates/memory-01_write-CONTEXT.md`; the record holds the why.
- `20261210T204318Z-claude-code-3.md` (adopted decision, signals never committed): `decisions/signals-deleted-never-committed.md`, decided. The rule text stays in `../assets/templates/memory-root-CONTEXT.md`.
- `20261210T204318Z-claude-code-4.md` (failing test root-caused, CRLF): global lesson draft `global/normalize-crlf-after-a-strict-bytes-decode.md` (global), not promoted: no Check verdict. Signal kept.
- `20261210T204318Z-claude-code-5.md` (answer that cost a search, jsonschema `$`): global lesson draft `global/python-jsonschema-pattern-dollar-is-not-ecma.md` (global), not promoted: no Check verdict. Signal kept.
- `20261210T204318Z-claude-code-6.md` (owner question, dev/ in the shipped repository): `decisions/dev-out-of-shipped-repository.md`, open; its second question (the ~/ form) is in `decisions/icmem-path-tilde-form.md`.

No edit was skipped as older. No dispute was opened.

## Questions for the owner
- Is the install note in `../UPSTREAM.md` (git archive, or delete `dev/` after a copy or Git URL install) enough, or should `dev/` leave the shipped repository (another branch or repository)? (`decisions/dev-out-of-shipped-repository.md`)
- Should the `{icmem}` answer keep the `~/` form when the Umbrella is under the owner's home folder? (`decisions/icmem-path-tilde-form.md`)
- Neither open question names a stage it blocks, so `blocks: []`; add a stage if one should wait.

## Proposals waiting (`../../proposals.md`)
- {icmem}/preferences.md: add "If the plan is wrong, follow the design of record and report it."
