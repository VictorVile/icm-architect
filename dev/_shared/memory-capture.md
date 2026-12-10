# Memory capture - the last Process step of every stage, and the step for events outside a stage

Every stage's Process ends with a step pointing here. `AGENTS.md` also routes here when a task finishes outside any stage or when the owner corrects you. This step only **flags**. The writing is done by a fresh reader of `memory/01_write/`, so your working context stays small. Commands run from the workspace root.

## Inputs
- Reference (step 4 only): `../memory/CONTEXT.md`, its runner commands.
- Working (step 5 only): `../memory/01_write/output/report.md`, written by the fresh reader.
- Do NOT load: records, indexes, or `../memory/01_write/CONTEXT.md` (the fresh reader's job, not yours).

## Process
1. Did this stage or session see a signal? The owner's correction (quote it verbatim), a failing test once root-caused, an answer that cost a search, an adopted decision, a question only the owner can settle, a re-run that passed where a `disputed` lesson applied. If none, stop. Say nothing.
2. Write one signal file per signal: `memory/signals/{UTC stamp}-{your harness}.md`, by exclusive create (a new file never overwrites one; if the name is taken, add `-2`, then `-3`, before `.md`). Its shape:
   ```
   signal: {one of the kinds in step 1}
   stage: {the stage folder, or none}
   commit: {HEAD's commit}
   event_at: "{UTC date-time the event happened, like 2026-12-10T14:03:00Z}"

   > {the owner's words or the evidence, verbatim}

   {any code it rests on, as a pointer path#symbol, never a copy}
   ```
   Describe people by role ("the owner", "a reviewer"), never by name. Never write a credential; write `see .env: {NAME}`.
3. Run the Check below. On a fail, stop here and say why in your reply: nothing is handed off.
4. Hand off to a fresh reader: run the command for your harness from `memory/CONTEXT.md` ("Run memory/01_write/CONTEXT.md"). Wait for it: it returns when `01_write` is done, so nothing moves before its Check. With no command-line runner, stop here: `AGENTS.md` routes the next session to `memory/01_write/`.
5. Read `memory/01_write/output/report.md` and relay it in your reply: one line per write, each new dispute as a question to the owner, and the titles waiting in `proposals.md`.

## Outputs
- `memory/signals/{stamp}-{harness}.md`, one per signal
- the relayed report lines in your reply

## Check
1. script (from the workspace root): `python -I _tools/lint.py`, `python -I _tools/lint.py --secrets` and `python -I _tools/quotes.py` each exit 0: `lint.py` checks each signal file's shape, `--secrets` scans it for a credential, and `quotes.py` fails it on a phrase from `_meta/keep-out.txt`. This is a step inside the stage that called it, so it writes no `check.md` of its own: a fail stops the hand-off, and the reply says why.
