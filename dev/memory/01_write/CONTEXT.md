# 01_write - turn signals into records, and send general lessons global (icmem ADR 0018)

One job: turn the signal files into records, and move a lesson that holds in any project to the Umbrella.

You are a fresh reader. You have this folder and the signal files, not the session that wrote them. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Working (this run): `../signals/` (every file outside `_archive/`)
- Reference (every run): `../../_meta/schema.md`
- Reference (every run): `references/promotion-floors.md`
- Reference (every run): `{icmem}/lessons/_index.md`
- Do NOT load: the session transcript, stage outputs, `../../_shared/memory-capture.md` (never run it here).

## Process
1. Take the lock before reading anything else: `mkdir .icmem-lock` at the workspace root (the folder that holds `_tools/`), then write `.icmem-lock/owner.json` with `pid` (the harness process: `$PPID` in sh; in PowerShell, `ParentProcessId` of `$PID` from `Get-CimInstance Win32_Process`), `host`, `start` (UTC) and `run` (`{UTC stamp}-{harness}`, this run's id). Hold it to the end. If it exists and its owner is dead (same host, pid not running), tell the owner and offer to remove it; another host, report it, and only the owner removes it; otherwise wait. Then re-list `../signals/`: another writer may have handled some. If none is left, remove the lock and stop.
2. For each signal: skip what the code or git already shows, unless it was costly to find; then point at it in `src.files` as `path#symbol`. Never copy code or anything else that has a home (A1.8, ADR 0021).
3. Name the reader, then the home (route by reader):
   - how a stage should be done: a lesson from `../../_templates/lesson.md`. If every floor in `references/promotion-floors.md` holds, write it to `output/global/{slug}.md`, with project links turned into `src` provenance (`project`, `commit`, `files`), since a shared shelf points at no stage (ICM B2.3). Otherwise write it to `../../lessons/{slug}.md`;
   - a fact about the code: `../../map/` (small form first, ICM A4.2, A4.6);
   - a decision or open question: `../../decisions/{slug}.md`; an open question lists the stages it blocks in `blocks:`;
   - a preference: `{icmem}/preferences.md` by default (the owner's file, ADR 0019); `../../_shared/preferences.md` only if it names something specific to this project. The owner's verbatim words apply; anything inferred is a proposal (ADR 0014).
4. Check the bank: `rg -l "{key or words}"` (or `git grep -l` where `rg` is missing) over the home and its `_archive/`, over `{icmem}/lessons/` for lessons, over `{icmem}/preferences.md` for preferences, over the project's decision records outside the memory shelves (its ADRs, if any), every stage's `references/` and `../../_shared/` (the owner's homes), and read-only over sibling worktrees from `git worktree list --porcelain`, labelled `[{branch}, unmerged]` (ADR 0012). Update an existing record instead of adding a second one. If the fact already has a home outside the memory shelves (an ADR, the owner's reference, the code), write nothing; at most point at it.
5. A signal that contradicts an active lesson, here or in `{icmem}/lessons/`:
   - the owner's correction: `python -I _tools/archive.py {lesson}` (sets `reverted`), citing the correction.
   - a command or test that failed because a stage followed the lesson: set the lesson `status: disputed`, citing the failure. Both stay visible (A5.15) until an owner correction or a passing re-run settles it.
   - a re-run that passed where a `disputed` lesson applied: set it back to `status: active` in place, citing the run. An owner correction still wins over a re-run.
6. Apply or propose (ADR 0014): cited writes to `lessons/`, `map/`, `decisions/` apply. The owner's files change only on the owner's verbatim correction or when a script is itself the rule; anything else goes to `../../proposals.md` with its evidence. When the owner's reference takes a lesson's rule, the same commit deletes the lesson; git keeps it.
7. Run the Check. Then move each lesson in `output/global/` per its Check verdict: `promote` to `{icmem}/lessons/`, rebuild its `_index.md`, commit in `{icmem}` with a `Sources:` trailer; `keep-local` to `../../lessons/`, with its project links restored from `src` (never into a stage folder; a stage file stays a `src.files` pointer), then rerun `index.py lessons` so the stages' `lessons/_index.md` lists it. Nothing moves before the Check passes (A6.7).
8. Write `output/report.md`: one line per write (global lessons marked), plus the titles in `../../proposals.md`.
9. Clear the handled signals: their evidence now lives once, in the record (B5.6; git keeps them). Commit the project, report included, with a `Sources:` trailer that lists the records written (paths, never the evidence text). Remove the lock. The run ends when the lock is removed; a time measured for it ends at this commit.

## Outputs
- records and `proposals.md` entries; one project commit and, if a lesson or preference went global, one `{icmem}` commit, each with a `Sources:` trailer
- `output/report.md`

## Check
Ordered parts; the first failure stops (the Check grammar in SKILL.md).
1. script (from the workspace root): `python -I _tools/lint.py --secrets`, `python -I _tools/lint.py --mark-stale --run {this run's id}` (a pointer that no longer resolves writes `basis: stale`, ADR 0021), `python -I _tools/lint.py`, `python -I _tools/quotes.py`, `python -I _tools/links.py`, `python -I _tools/index.py decisions lessons`. Each must exit 0.
2. small model: only if `output/global/` holds a lesson. Reads: `output/global/`, `references/promotion-floors.md`, `{icmem}/lessons/_index.md`. Must not read: this run's reasoning, `../signals/`, the session. Prefer the other harness's runner from `../CONTEXT.md` to the one that wrote the lesson (`src.by`). Writes `output/global/{slug}.verdict.md`: line 1 `promote` or `keep-local`, then one quoted line per floor. `keep-local` is not a failure: the lesson stays in the project, and the owner isn't asked.

Writes `output/check.md`: line 1 `pass` when part 1 passes and every global lesson has a verdict; else `fail: part {n}: {why}`.
