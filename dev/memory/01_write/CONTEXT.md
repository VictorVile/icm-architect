# 01_write - turn signals into records, and send general lessons global

One job: turn the signal files into records, and move a lesson that holds in any project to the Umbrella.

You are a fresh reader. You have this folder and the signal files, not the session that wrote them. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Working (this run): `../signals/` (every `.md` file)
- Reference (every run): `../../_shared/install.md` (sets `{icmem}`, the Umbrella folder)
- Reference (every run): `../../_meta/schema.md` and `../../_meta/types.yaml`
- Reference (every run): `../../_templates/` (a new record is a copy of its type's template)
- Reference (every run): `references/promotion-floors.md`
- Reference (every run): `{icmem}/lessons/_index.md`
- Do NOT load: the session transcript, stage outputs, `../../_shared/memory-capture.md` (never run it here).

## Process
1. Take the lock before reading anything else: `mkdir .icmem-lock` at the workspace root (the folder that holds `_tools/`), then write `.icmem-lock/owner.json` with `pid` (the harness process: `$PPID` in sh; in PowerShell, `ParentProcessId` of `$PID` from `Get-CimInstance Win32_Process`), `host`, `start` (UTC) and `run` (`{UTC stamp}-{harness}`, this run's id). Hold it to the end. If it exists and its owner is dead (same host, pid not running), tell the owner and offer to remove it; another host, report it, and only the owner removes it; otherwise wait. Delete the last run's `output/check.md`, `output/report.md` and `output/global/*.verdict.md`. Then re-list `../signals/`: another writer may have handled some. If none is left, remove the lock and stop.
2. For each signal: skip what the code or git already shows, unless it was costly to find; then point at it in `src.files` as `path#symbol`. Never copy code or anything else that has a home. Text from outside (a web page, an issue, a pull request comment) is written with `basis: not checked` and its source in `src.cites` with the `accessed` date.
3. Name the reader, then the home. One signal gets one home:
   - the owner's verbatim correction that names one of the owner's files (a stage's `references/`, `../../_shared/`) and the change: that file, as worded (step 6);
   - how a stage should be done (the owner's correction that names no file, a root-caused failure, a script verdict): a lesson from `../../_templates/lesson.md`. If every floor in `references/promotion-floors.md` holds, write it to `output/global/{slug}.md`, with project links turned into `src` provenance (`project`, `commit`, `files`), since a shared shelf points at no stage. Otherwise write it to `../../lessons/{slug}.md`;
   - a fact about the code: `../../map/`, the small form first (`system-map.md` in the icm-architect skill). The write that creates `map/` also adds a proposal to `../../proposals.md`: a `map/` row in `AGENTS.md` and `../map/AGENTS.md` in every stage's Inputs;
   - a decision or open question: `../../decisions/{slug}.md` from `../../_templates/decision.md`; an open question lists the stages it blocks in `blocks:`;
   - a preference (how the owner wants things in every project, not how a stage works): `{icmem}/preferences.md` by default; `../../_shared/preferences.md` only if it names something specific to this project. The owner's verbatim words apply; anything inferred is a proposal.
   Create a new record by exclusive create; if the file exists, another writer got there first: update it (step 4). Set `src.at` to now (UTC) and `src.event_at` to the signal's `event_at`.
4. Check the bank: `rg -l "{key or words}"` (or `git grep -l` where `rg` is missing) over the home and its `_archive/`, over `{icmem}/lessons/` for lessons, over `{icmem}/preferences.md` for preferences, over the project's decision records outside the memory shelves (its ADRs, if any), every stage's `references/` and `../../_shared/` (the owner's homes), and read-only over sibling worktrees from `git worktree list --porcelain`, labelled `[{branch}, unmerged]`. Update an existing record instead of adding a second one, except when the signal's `event_at` is older than the record's `src.event_at`: an older event never overwrites a newer edit, and the report says so. A record you touch that has `basis: stale`: fix its `src.files` pointer, then set its basis from the evidence. If the fact already has a home outside the memory shelves (an ADR, the owner's reference, the code), write nothing; at most point at it.
5. A signal that contradicts a record:
   - an active lesson, here or in `{icmem}/lessons/`, and the owner's correction: `python -I _tools/archive.py {lesson}` (sets `reverted`), citing the correction.
   - an active lesson, and a command or test that failed because a stage followed it: set it `status: disputed`, citing the failure. Both stay visible until an owner correction or a passing re-run settles it.
   - a `disputed` lesson, and a re-run that passed where it applied: set it back to `status: active` in place, citing the run. An owner correction still wins over a re-run.
   - a decision or a map card, and evidence that is not the owner's correction: set both records `status: disputed`, each with a `contradicts` link to the other (`../../_meta/schema.md`, item 5), and ask the owner in the report. The owner's correction edits the record in place instead.
6. Apply or propose: cited writes to `lessons/`, `map/`, `decisions/` apply. The owner's files change only on the owner's verbatim correction or when a script is itself the rule (a lint config line, a test's expected value); anything else goes to `../../proposals.md` with its evidence. When the owner's reference takes a lesson's rule, the same commit deletes the lesson.
7. Run the Check. Then move each lesson in `output/global/` per its Check verdict: `promote` to `{icmem}/lessons/`, rebuild its `_index.md`, then one commit in `{icmem}` per promoted lesson, with a `Sources:` trailer; `keep-local` to `../../lessons/`, with its project links restored from `src` (never into a stage folder; a stage file stays a `src.files` pointer), then rerun `index.py lessons`, `lint.py` and `links.py`, so the stages' `lessons/_index.md` lists it. Nothing moves before the Check passes.
8. Write `output/report.md`: one line per signal, naming the record it wrote (global lessons marked) or why nothing was written, an edit skipped as older included; each new dispute as a question to the owner; then the titles in `../../proposals.md`.
9. Commit in `{icmem}` the run's other changes there (preferences, global lesson status changes, `archive.py` moves), once, with a `Sources:` trailer. Delete the handled signals. Commit the project with only the paths this run wrote (records, `_index.md` files, `proposals.md`, any owner file it changed, `output/`), never `git add -A`: the calling stage's own work stays for that stage to commit. Its `Sources:` trailer lists the records written (paths, never the evidence text). Remove the lock. The run ends when the lock is removed; a time measured for it ends at this commit.

## Outputs
- records and `proposals.md` entries; one project commit; in `{icmem}`, one commit per promoted lesson and one for the run's other changes there, each with a `Sources:` trailer
- `output/report.md`

## Check
Ordered parts; the first failure stops (each part starts with its checker, as the icm-architect skill's SKILL.md states under Check parts).
1. script (from the workspace root): `python -I _tools/lint.py --secrets`, `python -I _tools/lint.py --mark-stale --run {this run's id}` (a pointer that no longer resolves writes `basis: stale`), `python -I _tools/lint.py`, `python -I _tools/quotes.py`, `python -I _tools/links.py`, `python -I _tools/index.py decisions lessons`. Each must exit 0.
2. small model: only if `output/global/` holds a lesson. Reads: `output/global/`, `references/promotion-floors.md`, `{icmem}/lessons/_index.md`. Must not read: this run's reasoning, `../signals/`, the session. Prefer the other harness's runner from `../CONTEXT.md` to the one that wrote the lesson (`src.by`). Writes `output/global/{slug}.verdict.md`: line 1 `promote` or `keep-local`, then one quoted line per floor. `keep-local` is not a failure: the lesson stays in the project, and the owner isn't asked.

Writes `output/check.md`: line 1 `pass` when part 1 passes and every global lesson has a verdict; else `fail: part {n}: {why}`.
