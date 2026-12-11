# Memory write - the last Process step of every stage, and the step for events outside a stage

Every stage's Process ends with a step pointing here. `AGENTS.md` also routes here when a task finishes outside any stage or when the owner corrects you. The session that did the work writes its own memory: nobody else saw what it learned. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Reference (every run): `../_meta/schema.md` (record types, status words, fields)
- Reference (every run): `../_templates/decision.md`, `../_templates/lesson.md`, `../_templates/object.md`, `../_templates/process.md` (a new record is a copy of its type's template)
- Reference (every run): `install.md` (sets `{icmem}`, the Umbrella folder)
- Do NOT load: whole shelves. Search them (step 3) and open only what the search finds.

## Process
1. Take the lock: `mkdir .icmem-lock` at the workspace root. If it exists, another session is writing: wait for it to go. A lock folder made before this session started (its modification time) is reported to the owner, never removed by you.
2. Name what was learned and who reads it next. None: remove the lock and stop. Each item gets one home:
   - how a stage should be done (the owner's correction, a root-caused failure, a script verdict): a lesson in `../lessons/`;
   - the owner's own words about one of the owner's files (a stage's `references/`, this folder): that file, as worded (step 5);
   - a decision, or a question only the owner can settle: a record in `../decisions/` (`status: open` while it is a question);
   - a fact about the code that cost a search: `../map/`, the small form first (`references/system-map.md` in the icm-architect skill);
   - how the owner wants things in every project: `{icmem}/preferences.md`; in this project only: `preferences.md`. Only the owner's own words go in (step 5).
3. Check the bank. `rg -l "{slug or words}"` over the home and its `_archive/`; for a lesson, `{icmem}/lessons/`; for a preference, both preferences files; and every other home a fact may already have: the project's own decision records (its ADRs, if any), every stage's `references/` and this folder. Then the same search, read-only, in each sibling worktree that `git worktree list --porcelain` names: a hit there is labelled `[{branch}, unmerged]`, ranks below this branch's, and is never written to. A fact with a home outside the memory shelves gets no record, at most a pointer. Otherwise update the one record that holds the fact, or write a new one from its template; a fact a sibling worktree also holds takes that record's slug, so the merge meets one file. New evidence that contradicts a record and is not the owner's correction: say so in the session and ask. Never copy what code, git or another home already holds; point at it in `src.files` as `path#symbol`, and state what must hold and why, never what the code is now (`../_meta/schema.md`, Rules). Describe people by role, never by name. Never write a credential; write `see .env: {NAME}`.
4. A lesson that holds in any project goes to `../memory/01_promote/output/{slug}.md` as a draft instead, with `src.project` set; `../memory/01_promote/CONTEXT.md` decides where it ends.
5. Who may change what. The memory shelves (`../lessons/`, `../decisions/`, `../map/`) take a cited write. The owner's files (a stage's `references/`, this folder, `{icmem}/preferences.md`) take a write only of the owner's own verbatim words, or where a script is itself the rule (a lint config line, a test's expected value). Anything else in the owner's files, any wording of yours: propose it in the session, with its evidence, and wait for the owner's go. Nothing of yours is written there before it.
6. Run the Check below. On a fail, fix what it names and run it again. If you stop without a pass, remove the lock and tell the owner what failed. After a pass: commit in `{icmem}` what this step changed there; outside a stage, commit in the workspace the paths this step wrote. Then remove the lock.

## Outputs
- the records written or updated, in the shelves above; a stage commits them with its own work
- a draft in `../memory/01_promote/output/`, when a lesson holds in any project

## Check
script (from the workspace root): `python -I _tools/lint.py`, then `python -I _tools/quotes.py`, then `python -I _tools/links.py`, then `python -I _tools/index.py decisions lessons`, adding each `map/objects/{cluster}` and `map/processes` once `map/` has cards; each exits 0. Then `python -I _tools/impact.py --base {commit} --ack {file}`, where `{commit}` is the commit HEAD was at when the stage, or the task outside a stage, began, and `{file}` is the stage's output report or, outside a stage, `.icmem-lock/ack.md`. It lists each document that cites an ID this work edited (`../_meta/schema.md`, Citation IDs); update each one, or add the line ``- `{path}` - unaffected: {why}`` to `{file}`, until it exits 0. Outside a stage the reply repeats those lines, since the lock folder goes. `lint.py` checks the type and status words against `_meta/schema.md`, scans new and changed records for secrets, and marks a record whose pointer no longer resolves `status: stale`; `quotes.py` fails on a phrase from `_meta/keep-out.txt`. This is a step inside the stage that called it, so it writes no `check.md` of its own: a fail stops the stage, and the reply says why.
