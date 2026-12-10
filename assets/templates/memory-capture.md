# Memory capture - the last Process step of every stage, and the step for events outside a stage

Every stage's Process ends with a step pointing here (icmem ADR 0013). `AGENTS.md` also routes here when a task finishes outside any stage or when the owner corrects you. This step only **flags**. The writing is done by a fresh reader of `memory/01_write/` (ADR 0018), so your working context stays small. Commands run from the workspace root.

## Inputs
- Reference (step 3 only): `../memory/CONTEXT.md`, its runner commands.
- Working (step 4 only): `../memory/01_write/output/report.md`, written by the fresh reader.
- Do NOT load: records, indexes, or `../memory/01_write/CONTEXT.md` (the fresh reader's job, not yours).

## Process
1. Did this stage or session see a signal? The owner's correction (quote it verbatim), a failing test once root-caused, an answer that cost a search, an adopted decision, a question only the owner can settle, a re-run that passed where a `disputed` lesson applied (ADR 0018). If none, stop. Say nothing.
2. Write one signal file per signal: `memory/signals/{UTC stamp}-{your harness}.md`, exclusive create (a new file never overwrites one). Shape: `signal:`, `stage:`, `commit:`, the owner's words or the evidence verbatim, and any code it rests on as a pointer `path#symbol`, never a copy (ADR 0021). Never write a credential; write `see .env: {NAME}`.
3. Hand off to a fresh reader: run the command for your harness from `memory/CONTEXT.md` ("Run memory/01_write/CONTEXT.md"). Wait for it: it returns when `01_write` is done, so nothing moves before its Check (A6.7). With no command-line runner, stop here: `AGENTS.md` routes the next session to `memory/01_write/`.
4. Read `memory/01_write/output/report.md` and relay it in your reply: one line per write, and the titles waiting in `proposals.md`.

## Outputs
- `memory/signals/{stamp}-{harness}.md`, one per signal
- the relayed report lines in your reply

## Check
Each signal file exists and names a `signal:` and verbatim evidence. Nothing else is written by this step.
