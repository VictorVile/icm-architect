# Change: memory/01_write contract gaps from its first fresh-reader runs

Step 1 (`lint.py --mark-stale`): 0 marked stale. `lint.py --blocked 01_build`: ok. The Check's scripts ran before the commit, so `check.md` goes in the same commit; capture (step 7) ran after it.

## Acceptance
1. One home per rule, in `assets/templates/`:
   - Floor 2 is the Check's script part (`lint.py`, which already checks each draft's Evidence against the signals); part 2 judges the floors the floors file gives it and its verdict says nothing on floor 2 (`promotion-floors.md` floor 2; contract Check part 2).
   - Floor 1 judges title, `description`, `key`, `tags` and body; `src` is provenance and not judged (`promotion-floors.md` floor 1).
   - A failed Check moves nothing, deletes no signal and commits nothing, here or in `{icmem}`; drafts, verdicts and records stay in the working tree; the report names the fail and the uncommitted files; the lock is removed (contract step 7). The next run resumes: it does every step again, step 4 finds what the failed run wrote (`output/global/` added to the bank check), step 1 keeps a verdict whose draft is still there, a changed draft loses its verdict (step 4), and step 9 commits what the resumed run left (contract steps 1, 4, 9).
   - A signal with items for different homes is split by item; the report gives each item a line (steps 3, 8).
   - keep-local drops only `src.project`; `src.commit`, `src.files` and the rest stay; a `src.files` entry that points at a project record becomes a `## Links` line again, and with none nothing is restored (step 7). `lint.py` fails `src.project` on a project shelf.
   - `check.md` line 2 is `run: {id}`, plus `, resumes {id}`; part 2's line names each verdict and the run on its `run:` line, which is the verdict's line 2 (contract Check).
   - Part 2's runner: another harness first; with none, a separate small-model process started by the session, given only that part and the run id; the writer never judges its own drafts. `{B2: permission flags}` stays.
   - `references/memory.md` walk test item 7: a failed part 2 and its resumed run.
   `cmp` of each template with its `dev/` copy: silent.
2. Fault `project-on-project-shelf` against the HEAD `lint.py`: `FAIL test_lint_fails_on_each_fault: project-on-project-shelf: lint.py exits 0`; passes after. `test_memory_stages` asserts the floor 2 owner, the resume and fail rule, the keep-local field rule and floor 1's `src` exclusion.
3. `grep -E '[AB][0-9]\.[0-9]+|ADR [0-9]{4}|SPEC|plan G|<em dash>'` over the changed shipped files: no hit. The hash check fails for exactly `SKILL.md` and `scripts/index.py`.
4. `test_templates.py` 31 passed, `pytest` 31 passed; from `dev/`: `lint.py` 0 problems (2 B2 warnings), `--secrets` 0, `links.py` 0 broken, `quotes.py` ok, `index.py decisions lessons` unchanged; root `scripts/links.py --skip templates --skip dev` 0 broken; `cmp scripts/*.py dev/_tools/` silent; `git archive HEAD` holds 0 `dev/` paths.

## Files
- `assets/templates/memory-01_write-CONTEXT.md`, `assets/templates/promotion-floors.md`, `references/memory.md`, `scripts/lint.py`.
- `dev/` copies: `memory/01_write/CONTEXT.md`, `memory/01_write/references/promotion-floors.md`, `_tools/lint.py`; `_tools/tests/test_templates.py`.
