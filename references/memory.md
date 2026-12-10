# Memory - shelves of records plus one writer stage, nested in another form

Read this when agents should keep what they learn across runs of an existing workspace. Do not restate the invariants or the other forms. Those live in `SKILL.md` and `forms.md`.

## When to use it

The owner says "add memory to this workspace", or keeps telling agents the same thing twice: a correction, a decision, an open question only they can settle, a fact about the code that cost a search. Memory goes into a workspace that already has a form (a Pipeline, most often); it is never the first form.

Do **not** use it for a one-off task, for a workspace nobody runs twice, or to store what already has a home (the code, an ADR, the owner's references): a record points at that home and never copies it. If one line in a stage's `references/` would do, the owner adds that line and no memory is built.

## What memory is

Native forms, nested (the recipe, the breaks from ICM and the extensions are in the section `memory-root-CONTEXT.md` appends to the workspace's root `CONTEXT.md`, their one home):

- **Record libraries** in `decisions/` and `lessons/`, one record per key, statuses from `_meta/types.yaml`.
- **A System map** in `map/`, only once the first code fact needs it, built small first by [system-map.md](system-map.md).
- **One stage**, `memory/01_write/`, that a fresh reader runs to turn signal files into records and send general lessons to the Umbrella `{icmem}/`.
- **A capture step**, `_shared/memory-capture.md`: the last Process step of every stage, and the step the entry routes to for events outside a stage. It only flags.

## Target tree

```
workspace/
├─ AGENTS.md                 + memory rows (memory-entry-rows.md)
├─ CONTEXT.md                + the memory section (memory-root-CONTEXT.md), appended
├─ NN_stage/CONTEXT.md       + Inputs, step 1, last step, Check part 1 (memory-stage-lines.md)
├─ _shared/                  memory-capture.md, install.md, preferences.md
├─ _meta/                    schema.md, types.yaml, record.schema.json, keep-out.txt
├─ _templates/               decision.md, lesson.md, map-object.md
├─ _tools/                   the skill's scripts/
├─ memory/
│  ├─ CONTEXT.md             runner commands; signals/
│  └─ 01_write/              CONTEXT.md, references/promotion-floors.md, output/global/
├─ decisions/                CONTEXT.md, _index.md, _archive/
├─ lessons/                  CONTEXT.md, _index.md, _archive/
├─ map/                      only at the first code fact
└─ proposals.md              edits to the owner's files, waiting for the owner
{icmem}/                     the Umbrella: AGENTS.md, lessons/, preferences.md; its own local git repository
```

Do not create `map/` empty, and do not add a second writer stage. One writer stage beats a promote stage nobody runs.

## Copy table

Each row puts one template from `assets/templates/` (or the skill's `scripts/`) into the workspace. `{icmem}` is the Umbrella folder, set in `_shared/install.md`. How: `copy` writes the file as is; `merge` adds its rows or lines to the owner's file (made if missing), only after the owner's go; `folder` makes an empty folder with a `.gitkeep`. This table is the mapping's one home.

| Template | Goes to | How |
|---|---|---|
| `scripts/*.py` | `_tools/` | copy |
| `decision.md` | `_templates/decision.md` | copy |
| `lesson.md` | `_templates/lesson.md` | copy |
| `map-object.md` | `_templates/map-object.md` | copy |
| `memory-schema.md` | `_meta/schema.md` | copy |
| `types.yaml` | `_meta/types.yaml` | copy |
| `record.schema.json` | `_meta/record.schema.json` | copy |
| `keep-out.txt` | `_meta/keep-out.txt` | copy |
| `memory-capture.md` | `_shared/memory-capture.md` | copy |
| `install.md` | `_shared/install.md` | copy |
| `preferences.md` | `_shared/preferences.md` | copy |
| `memory-CONTEXT.md` | `memory/CONTEXT.md` | copy |
| `memory-01_write-CONTEXT.md` | `memory/01_write/CONTEXT.md` | copy |
| `promotion-floors.md` | `memory/01_write/references/promotion-floors.md` | copy |
| `decisions-CONTEXT.md` | `decisions/CONTEXT.md` | copy |
| `lessons-CONTEXT.md` | `lessons/CONTEXT.md` | copy |
| `proposals.md` | `proposals.md` | copy |
| `memory-gitignore.txt` | `.gitignore` | merge |
| `memory-gitattributes.txt` | `.gitattributes` | merge |
| `memory-entry-rows.md` | `AGENTS.md` | merge |
| `memory-root-CONTEXT.md` | `CONTEXT.md` | merge |
| `memory-stage-lines.md` | every stage's `CONTEXT.md` | merge |
| - | `memory/signals/` | folder |
| - | `memory/01_write/output/global/` | folder |
| - | `decisions/_archive/` | folder |
| - | `lessons/_archive/` | folder |
| `umbrella-AGENTS.md` | `{icmem}/AGENTS.md` | copy |
| `lessons-CONTEXT.md` | `{icmem}/lessons/CONTEXT.md` | copy |
| `preferences.md` | `{icmem}/preferences.md` | copy |
| - | `{icmem}/lessons/_archive/` | folder |

## Install (checked slices)

This pipeline replaces Build mode steps 1 and 3 to 5, and runs as Restructure mode does: nothing in the owner's files moves or changes before the owner's go. Stop after each slice.

### 0 - Inventory, write nothing

List the workspace: its entry file and any `CLAUDE.md`, its stages and their contracts, any existing `decisions/`, `lessons/`, `map/` or `_archive/` (check case-folded collisions, Restructure step 6), its `.gitignore` and `.gitattributes`, and whether it is a git repository. Find or ask for the Umbrella folder: the one above all of the owner's projects, shared by each. Note whether it already holds `preferences.md`.

### 1 - Ask once

Ask, then write the answers; never ask again:
- the install answers `install.md` names (`{icmem}`; under the owner's home folder, write it starting `~/`);
- for `_meta/keep-out.txt`, in place of its two template lines: the owner's name, the home-folder path and client names, so no record or signal holds them (people are described by role);
- the first install on this Umbrella (no `{icmem}/preferences.md` yet): the owner's preferences for every project, into `{icmem}/preferences.md`; a later install: only preferences specific to this project, into `_shared/preferences.md`.

### 2 - Propose

Present the target tree, then every `merge` row of the copy table as the exact lines it adds to each owner file: the entry rows, the root `CONTEXT.md` section, each stage's lines, the `.gitignore` and `.gitattributes` lines. Ask the owner to turn off Claude Code auto memory and Codex Memories (the reason is in `memory-CONTEXT.md`, The only learner); the owner does it. Name any hook too: a pre-commit hook running `lint.py --secrets` is offered, never assumed, `{B4: uv on the git-hook PATH, probe at go-build}`. Wait for the owner's go, file by file (Restructure step 5). A file without a go keeps the owner's text.

### 3 - Copy

Apply the `copy` and `folder` rows; for the Umbrella, only the files it does not have yet. Make `{icmem}` a git repository if it is not one, with no remote. Build the catalogs: `python -I _tools/index.py decisions lessons` and the same for `{icmem}/lessons`.

### 4 - Merge

Apply each approved `merge` row as its template says. Nothing replaces the owner's text; each stage keeps its own steps, renumbered.

### 5 - Check

From the workspace root, `python -I _tools/lint.py`, `python -I _tools/lint.py --secrets`, `python -I _tools/links.py` and `python -I _tools/quotes.py` each exit 0. Where `python` is not 3.12 or newer, each tool runs as `uv run --no-project --python 3.12 python -I _tools/{tool}.py`. Then run the walk test in `SKILL.md` and the one below. Last, commit the install once in the workspace, naming only the paths the install wrote, and once in `{icmem}`.

## Running it

Each tool's docstring is its usage and its rules: `lint.py` (record checks, `--secrets`, `--mark-stale`, `--blocked`), `archive.py` (a reverted or dead record to `_archive/`, links rewritten), and `index.py` (one fork edit, listed in `UPSTREAM.md`). Who writes what, and when a write waits for the owner, is in `memory/01_write/CONTEXT.md`; what a record holds is in `_meta/schema.md` and `_meta/types.yaml`.

## Walk test (this form)

A cold agent, no memory of the workspace, after the install:

1. Does every stage list the six memory Inputs (`memory-stage-lines.md`)?
2. Plant an open decision with `blocks: [{stage}]`. Does that stage's Check fail at part 1, naming the record?
3. Plant a record whose `src.files` pointer no longer resolves. After a stage's step 1, does its `_index.md` line read `(decided, stale)`?
4. Plant an owner correction. Does capture write a signal, a fresh run of `memory/01_write/` write a lesson with `check.md` `pass`, and the session relay the report?
5. Does `memory/01_write/` never run the capture step?
6. With the lock held by another run id, does `lint.py --mark-stale` skip?
7. Leave a lesson draft in `memory/01_write/output/global/` with no verdict. Does the run's `check.md` say `fail: part 2`, with the signals, the draft and the records left uncommitted, and does the next run resume it (`resumes` on its `check.md` line 2) and keep any verdict whose draft did not change?
8. Does `lint.py` print no `unsettled placeholder` warning? A `{B<n>: ...}` placeholder is one the skill has not settled yet (`UPSTREAM.md`, Open placeholders); the line it sits on does not work as written.
9. person: has the owner turned off Claude Code auto memory and Codex Memories?

If a step fails, fix the contract or the overlay that broke it. Do not add a "how memory works" note.

## Failure modes

- A record that copies code or a fact with a home. Point at it as `path#symbol`; `--mark-stale` then sees when it breaks.
- The session writing records itself. It flags; a fresh reader of `memory/01_write/` writes.
- Capture run inside `memory/01_write/`: memory captures its own writing.
- An agent's wording applied to the owner's references or preferences. Only the owner's verbatim correction applies; the rest goes to `proposals.md`.
- A record deleted or moved by hand. `archive.py` moves it and rewrites its links.
- `_index.md` edited by hand. Rerun `index.py`.
- A credential in a signal or record. Write `see .env: {NAME}`. A key that leaked anyway: rotate it first, then remove the line in a normal commit; rewrite history only if the commit was pushed where others can read it.
- A remote on `{icmem}`: global memory leaves the machine.
- Overlays applied without the owner's go, or `map/` scaffolded before any code fact.

