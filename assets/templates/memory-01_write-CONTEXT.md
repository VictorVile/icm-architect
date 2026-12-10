# 01_write - turn signals into records, and send general lessons global

One job: turn the signal files into records, and move a lesson that holds in any project to the Umbrella.

You are a fresh reader: you have this folder and the signal files, not the session that wrote them. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Working (this run): `../signals/` (every `.md` file)
- Reference (every run): `../../_shared/install.md` (sets `{icmem}`, the Umbrella folder)
- Reference (every run): `../../_meta/schema.md` and `../../_meta/types.yaml`
- Reference (every run): `../../_templates/` (a new record is a copy of its type's template)
- Reference (every run): `references/promotion-floors.md`
- Reference (every run): `{icmem}/lessons/_index.md`
- Reference (every run): `{icmem}/preferences.md`
- Do NOT load: the session transcript, stage outputs, `../../_shared/memory-capture.md` (never run it here).

## Process
1. Before reading anything else, take the lock: `mkdir .icmem-lock` at the workspace root (the folder that holds `_tools/`), then write `.icmem-lock/owner.json` with `pid` (the harness process: `$PPID` in sh; in PowerShell, `ParentProcessId` of `$PID` from `Get-CimInstance Win32_Process`), `host`, `start` (UTC) and `run` (this run's id, `{UTC stamp}-{harness}`). Hold it to the end. If the lock exists and its owner is dead (same host, pid not running), tell the owner and offer to remove it; on another host, report it for the owner to remove; otherwise wait. If the last `output/check.md` says `fail`, this run resumes that run (its id is on line 2) and does every step again. Delete the last `output/check.md` and `output/report.md`, and each `output/global/{slug}.verdict.md` whose draft is gone. Then re-list `../signals/`: if another writer handled them all, remove the lock and stop.
2. For each signal: skip what the code or git already shows, unless it was costly to find; then point at it in `src.files` as `path#symbol`. Text from outside (a web page, an issue, a pull request comment) is cited as `_meta/schema.md` item 2 says.
3. Name the reader, then the home. Each item gets one home; a signal carrying items for different homes is split, each item routed on its own with the signal's evidence:
   - the owner's verbatim correction that names one of the owner's files (a stage's `references/`, `../../_shared/`): that file, as worded (step 6);
   - how a stage should be done (the owner's correction that names no file, a root-caused failure, a script verdict): a lesson from `../../_templates/lesson.md`, its `Signal:` line naming the signal's kind. If every floor in `references/promotion-floors.md` holds, write it to `output/global/{slug}.md`, with its project links moved into `src` (`project`, `commit`, `files`); otherwise to `../../lessons/{slug}.md`;
   - a fact about the code: `../../map/`, the small form first (`system-map.md` in the icm-architect skill). The write that creates `map/` also proposes, in `../../proposals.md`, a `map/` row in `AGENTS.md` and `../map/AGENTS.md` in every stage's Inputs;
   - a decision or open question: `../../decisions/{slug}.md` from `../../_templates/decision.md`; an open question lists the stages it blocks in `blocks:`;
   - a preference (how the owner wants things in every project, not how a stage works): `{icmem}/preferences.md`, or `../../_shared/preferences.md` if it names something specific to this project. The owner's verbatim words apply; anything inferred is a proposal.
   A new record is made by exclusive create; if the file exists, another writer got there first: update it (step 4). A write that changes a record sets `src.at` to now (UTC) and `src.event_at` to the signal's `event_at`; a record whose content would not change is left as it is.
4. Check the bank: `rg -l "{key or words}"` (or `git grep -l`) over the home and its `_archive/`; for lessons, `output/global/` and `{icmem}/lessons/`; for preferences, `{icmem}/preferences.md`; the project's own decision records (its ADRs, if any), every stage's `references/` and `../../_shared/`; and, read-only, sibling worktrees from `git worktree list --porcelain`, labelled `[{branch}, unmerged]`. Update an existing record instead of adding a second, unless the signal's `event_at` is older than the record's `src.event_at`: then leave it, and say so in the report. A record you touch with `basis: stale`: fix its `src.files` pointer, then set its basis from the evidence. A fact with a home outside the memory shelves (an ADR, the owner's reference, the code) gets no record; at most a pointer. Changing a draft in `output/global/` deletes its verdict.
5. A signal that contradicts a record:
   - an active lesson (here or in `{icmem}/lessons/`), and the owner's correction: `python -I _tools/archive.py {lesson}`, citing the correction;
   - an active lesson, and a command or test that failed because a stage followed it: `status: disputed`, citing the failure, until an owner correction or a passing re-run settles it;
   - a `disputed` lesson, and a re-run that passed where it applied: back to `status: active` in place, citing the run; an owner correction still wins over a re-run;
   - a decision or a map card, and evidence that is not the owner's correction: both records `status: disputed`, each with a `contradicts` link (`../../_meta/schema.md` item 5), and the report asks the owner. The owner's correction edits the record in place instead.
6. Apply or propose: cited writes to `lessons/`, `map/`, `decisions/` apply. The owner's files change only on the owner's verbatim correction or when a script is itself the rule (a lint config line, a test's expected value); anything else goes to `../../proposals.md` with its evidence. When the owner's reference takes a lesson's rule, the same commit deletes the lesson.
7. Run the Check. Nothing moves before it passes. Then move each draft in `output/global/` by its verdict: `promote` to `{icmem}/lessons/`, rebuild that `_index.md`, and commit it in `{icmem}`, one commit per lesson, with a `Sources:` trailer; `keep-local` to `../../lessons/`, dropping only `src.project` and keeping the other `src` fields. A `src.files` entry that points at a record in this project's shelves becomes a `## Links` line again; a stage file stays a pointer. Then rerun `index.py lessons`, `lint.py` and `links.py`. If the Check fails: move nothing, delete no signal and commit nothing, here or in `{icmem}` (a part 1 fail may be a secret); write the report (step 8), naming the fail and the files left uncommitted; remove the lock and stop. The next run resumes (step 1).
8. Write `output/report.md`: the run it resumes, if any; one line per signal (per item of a split one), naming the record written (global lessons marked) or why nothing was, an older event left out included; each new dispute as a question to the owner; the titles in `../../proposals.md`.
9. Commit in `{icmem}` the run's other changes there (preferences, global lesson status changes, `archive.py` moves), once, with a `Sources:` trailer. Delete the handled signals. Commit the project with only the paths this run wrote and those the run it resumes left uncommitted, never `git add -A`: the calling stage commits its own work. The `Sources:` trailer lists the records written (paths, never the evidence text). Remove the lock: the run ends there, and a time measured for it ends at this commit.

## Outputs
- records, `proposals.md` entries, and the commits of steps 7 and 9
- `output/report.md`

## Check
Parts in order, the first failure stops (the icm-architect skill's SKILL.md, Check parts).
1. script (from the workspace root): `python -I _tools/lint.py --secrets`, `python -I _tools/lint.py --mark-stale --run {this run's id}`, `python -I _tools/lint.py`, `python -I _tools/quotes.py`, `python -I _tools/links.py`, `python -I _tools/index.py decisions lessons`. Each must exit 0.
2. small model: only if `output/global/` holds a lesson. Reads: `output/global/`, `references/promotion-floors.md`, `../../_shared/install.md` (to resolve `{icmem}`), `{icmem}/lessons/_index.md`. Must not read: this run's reasoning, `../signals/`, the session. Judges each floor the floors file gives this part, on the parts of the draft that floor names: floor 1 judges the rule, not the quoted Evidence. Run by a harness other than the writer's (`src.by`), with the part 2 sentence in `../CONTEXT.md`; with none, by a separate small-model process the session starts, given only this part and the run id; the writer never judges its own drafts. A part 2 run takes no lock and does nothing else. Writes, for each draft with no verdict, `output/global/{slug}.verdict.md`: line 1 `promote` or `keep-local`, line 2 `run: {the run id it was given}`, then one quoted line per floor judged. `keep-local` is not a failure: the lesson stays in the project, and the owner isn't asked.

Writes `output/check.md`: line 1 `pass` when part 1 passes and every draft in `output/global/` has a verdict; else `fail: part {n}: {why}`. Line 2 `run: {this run's id}`, plus `, resumes {id}` when step 1 resumed a run. Then one line per part; part 2's names each verdict and the run on its `run:` line.
