# 02_verify - check the whole fork, end to end

One job: run every check of the fork once, from a clean tree, and write one line per step.

## Inputs
- Working (this run): the committed tree at `../../` (`git status` is clean before step 3)
- Reference (every run): `../../UPSTREAM.md` (fork point, upstream hashes, patch list)
- Reference (every run): `../../references/memory.md` (the memory form's own walk test)
- Reference (every run): `../_shared/install.md` (sets `{icmem}`, the Umbrella folder the next two lines start with)
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson with the same key wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's preferences for every project)
- Reference (every run): `../_shared/preferences.md` (this project's preferences; a line with the same key wins)

Do NOT load: `../01_build/output/`, the build plan, the icmem design repository except the audit step 11 names.

## Process
Commands run from the workspace root (`dev/`); `..` is the fork root. Each step from 4 on writes one line to `output/report.md`: `pass` or `fail`, the step number, and the evidence (a count, an exit code, the first failing path).
1. Run `python -I _tools/lint.py --mark-stale` (a script, no model): a record whose `path#symbol` pointer no longer resolves gets `basis: stale`, and its shelf's `_index.md` is rebuilt, so this stage reads `(decided, stale)` there.
2. If an input is missing or empty, stop and say which.
3. If `git status --porcelain` prints anything, stop: verify a committed tree only.
4. Walk test (ICM A1.22): a fresh agent given only `AGENTS.md` answers the walk-test bullets of `../SKILL.md`, the Check-part bullet included. Pass if it orients within the entry plus two reads.
5. The memory form's walk test: every item under "Walk test (this form)" in `../references/memory.md`. The System map walk test (`../references/system-map.md`) only if `map/` exists.
6. Links: `python -I _tools/links.py` and `python -I ../scripts/links.py .. --skip templates --skip dev` each report 0 broken.
7. Lint: `python -I _tools/lint.py`, `--secrets` and `--mark-stale` each exit 0. Then `python -I _tools/tests/scaffold.py {temp}/ws` and `python -I {temp}/ws/_tools/lint.py` exit 0.
8. Tests: `python -I _tools/tests/test_templates.py` and `python -m pytest _tools/tests -q` pass (the fault fixtures run here).
9. Upstream hashes: from `..`, the `sha256sum -c` line in `../UPSTREAM.md` fails for exactly the patch-list files, and `git diff --stat` from the fork point lists only those plus added files.
10. Copies current: `for f in ../scripts/*.py; do cmp "$f" "_tools/${f##*/}"; done` prints nothing.
11. No-copy audit: rerun the sweep of icmem's `design/NO-COPY-AUDIT.md` over the fork's added files. The lines of the added shipped `.md` files, less blank, heading, rule and table lines, have no duplicate (`sort | uniq -d`), or each one is a pointer. Status and basis word lists appear only in `../assets/templates/types.yaml`.
12. Numbers: every number in the added files (`grep -noE '\b[0-9]+\b'`, less ids, dates and paths) is listed in `output/report.md` with its floor or source. A number with no basis fails.
13. Em dashes and roles: no added file and nothing under `dev/` holds an em dash, except upstream files copied unedited (their hash is in `../UPSTREAM.md`, such as `_tools/viz.py`); `python -I _tools/quotes.py` exits 0; `grep -rnw Sy` over the added shipped files prints nothing.
14. Sizes (`wc -l`): every added contract under 80 lines, every added reference under 200 (ICM B2.18), every `AGENTS.md` 60 or fewer.
15. Install: `git archive HEAD | tar -t` from `..` holds no `dev/` path and holds `SKILL.md`, `UPSTREAM.md`, `references/memory.md` and `scripts/lint.py`.
16. Leftovers: `grep -rnE 'stale\.py|path@|superseded|supersedes|merges|splits|02_promote|mint\.py|redact\.py|_memory/|\.icm/'` over the added files and `dev/` prints nothing (the leftover list of the icmem design, v1 and rejected names).
17. Placeholders: `grep -rn '{B[234]:'` lists only the marked lines, and `lint.py` reports no unset install answer.
18. Run `../_shared/memory-capture.md`.

## Outputs
- `report.md` -> `output/`
- step 1's commit, only when it marked a record: the `basis: stale` lines and the `_index.md` lines they change, with a `Sources:` trailer

## Check
Ordered parts; the first failure stops (the Check grammar in SKILL.md).
1. script (from the workspace root): `python -I _tools/lint.py --blocked 02_verify` fails while any open `decisions/` record has `02_verify` in its `blocks:`, printing `blocked on decisions/{slug}.md`; `check.md` then says `fail: part 1: blocked on decisions/{slug}.md`.
2. script: every line of `output/report.md` starts `pass`. Writes `output/check.md`, line 1 `pass` or `fail: part 2: {first failing step}`.
3. person: the owner confirms that Claude Code auto memory and Codex Memories are off (icmem SPEC 11).
4. person: `{B3: E1 gate result, once the scenarios exist}`.
