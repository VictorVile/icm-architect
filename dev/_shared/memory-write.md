# Memory write - the last Process step of every stage, and the step for events outside a stage

Every stage's Process ends with a step pointing here. `AGENTS.md` also routes here when a task finishes outside any stage or when the owner corrects you. The session that did the work writes its own memory: nobody else saw what it learned. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Reference (every run): `../_meta/schema.md` (record types, status words, fields)
- Reference (every run): `../_templates/` (a new record is a copy of its type's template)
- Reference (every run): `install.md` (sets `{icmem}`, the Umbrella folder)
- Do NOT load: whole shelves. Search them (step 3) and open only what the search finds.

## Process
1. Take the lock: `mkdir .icmem-lock` at the workspace root. If it exists, another session is writing: wait for it to go. A lock older than this session is reported to the owner, never removed by you.
2. Name what was learned and who reads it next. None: remove the lock and stop. Each item gets one home:
   - how a stage should be done (the owner's correction, a root-caused failure, a script verdict): a lesson in `../lessons/`;
   - a decision, or a question only the owner can settle: a record in `../decisions/` (`status: open` while it is a question);
   - a fact about the code that cost a search: `../map/`, the small form first (`references/system-map.md` in the icm-architect skill);
   - how the owner wants things in every project: `{icmem}/preferences.md`; in this project only: `preferences.md`. Only the owner's own words go in.
3. Check the bank: `rg -l "{key or words}"` over the home, its `_archive/` and, for lessons, `{icmem}/lessons/`. Update the one record that already holds the fact, or write a new one from its template. Never copy what code, git or another home already holds; point at it in `src.files` as `path#symbol`. Describe people by role, never by name. Never write a credential; write `see .env: {NAME}`.
4. A lesson that holds in any project goes to `../memory/01_promote/output/{slug}.md` as a draft instead, with `src.project` set; `../memory/01_promote/CONTEXT.md` decides where it ends.
5. A change to the owner's files (a stage's `references/`, this folder): propose it in the session, with its evidence, and wait for the owner's go. Nothing is written there before it.
6. Run the Check below. On a fail, fix what it names and run it again. Then remove the lock.

## Outputs
- the records written or updated, in the shelves above; the stage commits them with its own work
- a draft in `../memory/01_promote/output/`, when a lesson holds in any project

## Check
script (from the workspace root): `python -I _tools/lint.py`, then `python -I _tools/links.py`, then `python -I _tools/index.py decisions lessons`; each exits 0. `lint.py` checks the type and status words against `_meta/schema.md`, scans new and changed records for secrets, and marks a record whose pointer no longer resolves `status: stale`. This is a step inside the stage that called it, so it writes no `check.md` of its own: a fail stops the stage, and the reply says why.
