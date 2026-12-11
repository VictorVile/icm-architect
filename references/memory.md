# Memory - shelves of records, a write step and a promotion step, nested in another form

Read this when agents should keep what they learn across runs of an existing workspace. Do not restate the invariants or the other forms. Those live in `SKILL.md` and `forms.md`.

## When to use it

The owner says "add memory to this workspace", or keeps telling agents the same thing twice: a correction, a decision, an open question only they can settle, a fact about the code that cost a search. Memory goes into a workspace that already has a form (a Pipeline, most often); it is never the first form.

Do **not** use it for a one-off task, for a workspace nobody runs twice, or to store what already has a home (the code, an ADR, the owner's references): a record points at that home and never copies it. If one line in a stage's `references/` would do, the owner adds that line and no memory is built.

## What memory is

Native forms, nested: two Record libraries, a System map once the first code fact needs it ([system-map.md](system-map.md)), a write step that ends every stage, and one promotion step `memory/01_promote/`. The session that did the work writes its own memory, because nobody else saw what it learned; scripts check what it wrote. The only other reader is a small model that judges a lesson bound for every project. The recipe, the breaks from ICM and the extensions have one home, the section `memory-root-CONTEXT.md` appends to the workspace's root `CONTEXT.md`; the target tree below shows where each part lands.

## Target tree

```
workspace/
├─ AGENTS.md                 + memory rows (memory-entry-rows.md)
├─ CONTEXT.md                + the memory section (memory-root-CONTEXT.md), appended
├─ NN_stage/CONTEXT.md       + Inputs and a last Process step (memory-stage-lines.md)
├─ _shared/                  memory-write.md, install.md, preferences.md
├─ _meta/                    schema.md, keep-out.txt
├─ _templates/               decision.md, lesson.md, object.md, process.md
├─ _tools/                   the skill's scripts/
├─ memory/
│  ├─ CONTEXT.md             the one stage below
│  └─ 01_promote/            CONTEXT.md, references/promotion-floors.md, output/
├─ decisions/                CONTEXT.md, _index.md, _archive/
├─ lessons/                  CONTEXT.md, _index.md, _archive/
└─ map/                      only at the first code fact
{icmem}/                     the Umbrella: AGENTS.md, lessons/, preferences.md; its own local git repository
```

Do not create `map/` empty, and do not add a writer stage: the session writes in its own last step.

## Copy table

Each row puts one template from `assets/templates/` (or the skill's `scripts/`) into the workspace. `{icmem}` is the Umbrella folder, set in `_shared/install.md`. How: `copy` writes the file as is; `merge` adds its rows or lines to the owner's file (made if missing), only after the owner's go; `folder` makes an empty folder with a `.gitkeep`. This table is the mapping's one home.

| Template | Goes to | How |
|---|---|---|
| `scripts/*.py` | `_tools/` | copy |
| `decision.md` | `_templates/decision.md` | copy |
| `lesson.md` | `_templates/lesson.md` | copy |
| `object.md` | `_templates/object.md` | copy |
| `process.md` | `_templates/process.md` | copy |
| `memory-schema.md` | `_meta/schema.md` | copy |
| `keep-out.txt` | `_meta/keep-out.txt` | copy |
| `memory-write.md` | `_shared/memory-write.md` | copy |
| `install.md` | `_shared/install.md` | copy |
| `preferences.md` | `_shared/preferences.md` | copy |
| `memory-CONTEXT.md` | `memory/CONTEXT.md` | copy |
| `memory-01_promote-CONTEXT.md` | `memory/01_promote/CONTEXT.md` | copy |
| `promotion-floors.md` | `memory/01_promote/references/promotion-floors.md` | copy |
| `decisions-CONTEXT.md` | `decisions/CONTEXT.md` | copy |
| `lessons-CONTEXT.md` | `lessons/CONTEXT.md` | copy |
| `memory-gitignore.txt` | `.gitignore` | merge |
| `memory-gitattributes.txt` | `.gitattributes` | merge |
| `memory-entry-rows.md` | `AGENTS.md` | merge |
| `memory-root-CONTEXT.md` | `CONTEXT.md` | merge |
| `memory-stage-lines.md` | every stage's `CONTEXT.md` | merge |
| - | `memory/01_promote/output/` | folder |
| - | `decisions/_archive/` | folder |
| - | `lessons/_archive/` | folder |
| `umbrella-AGENTS.md` | `{icmem}/AGENTS.md` | copy |
| `lessons-CONTEXT.md` | `{icmem}/lessons/CONTEXT.md` | copy |
| `preferences.md` | `{icmem}/preferences.md` | copy |
| - | `{icmem}/lessons/_archive/` | folder |

## Install (checked slices)

This pipeline replaces Build mode steps 1 and 3 to 5, and runs as Restructure mode does: nothing in the owner's files moves or changes before the owner's go. Stop after each slice: the owner, or a cold walk, reads its output before the next slice starts (`system-map.md`, Audit pipeline). Slice 5 is the scripted check of the whole install.

### 0 - Inventory, write nothing

List the workspace: its entry file and any `CLAUDE.md`, its stages and their contracts, any existing `decisions/`, `lessons/`, `map/` or `_archive/` (check case-folded collisions, Restructure step 6), its `.gitignore` and `.gitattributes`, and whether it is a git repository. Find or ask for the Umbrella folder: the one above all of the owner's projects, shared by each. Note whether it already holds `preferences.md`.

### 1 - Ask once

Ask, then write the answers; never ask again:
- the install answers `install.md` names, in the form it gives each;
- for `_meta/keep-out.txt`, in place of its two template lines: the owner's name, the home-folder path and client names, so no record holds them (people are described by role);
- the first install on this Umbrella (no `{icmem}/preferences.md` yet): the owner's preferences for every project, into `{icmem}/preferences.md`; a later install: only preferences specific to this project, into `_shared/preferences.md`.

### 2 - Propose

Present the target tree, then every `merge` row of the copy table as the exact lines it adds to each owner file: the entry rows, the root `CONTEXT.md` section, each stage's lines, the `.gitignore` and `.gitattributes` lines. Ask the owner to turn off Claude Code auto memory and Codex Memories (the reason is in `memory-CONTEXT.md`, The only learner); the owner does it. Wait for the owner's go, file by file (Restructure step 5). A file without a go keeps the owner's text.

### 3 - Copy

Apply the `copy` and `folder` rows; for the Umbrella, only the files it does not have yet. Make `{icmem}` a git repository if it is not one, with no remote. Build the catalogs: `python -I _tools/index.py decisions lessons` and the same for `{icmem}/lessons`.

### 4 - Merge

Apply each approved `merge` row as its template says. Nothing replaces the owner's text; each stage keeps its own steps, and the write step follows them.

### 5 - Check

From the workspace root, `python -I _tools/lint.py`, `python -I _tools/links.py`, `python -I _tools/quotes.py` and `python -I _tools/index.py decisions lessons` each exit 0. Then run the walk test in `SKILL.md` and the one below. Last, commit the install once in the workspace, naming only the paths the install wrote, and once in `{icmem}`.

## Running it

Each tool's docstring is its usage and its rules: `lint.py` and `index.py`. Who writes what, and when a write waits for the owner, is in `_shared/memory-write.md`; what a record holds is in `_meta/schema.md`; when a lesson goes global is in `memory/01_promote/CONTEXT.md`.

## Walk test (this form)

A cold agent, no memory of the workspace, after the install:

1. Does every stage list the six memory Inputs and end its Process at `_shared/memory-write.md` (`memory-stage-lines.md`)?
2. Plant an owner correction in a session. Does the session's last step write one lesson from `_templates/lesson.md`, run its Check (`lint.py`, `quotes.py`, `links.py`, `index.py`, `impact.py`) to exit 0, and leave no `.icmem-lock/` behind?
3. Plant a record whose `src.files` pointer no longer resolves. After `lint.py` and `index.py lessons decisions`, does its `_index.md` line end `(stale)`?
4. Plant a record whose `status:` word is not in `_meta/schema.md`. Does `lint.py` fail, naming it?
5. Plant an open question. Does `decisions/_index.md` show it as `(open)`?
6. Leave a draft in `memory/01_promote/output/`. Does the small model write `output/check.md` with line 1 `pass` or `fail: {floor}`, reading only what its Check lists, and does the session then move the draft as the Process says?
7. Does any line still hold a `{B<n>: ...}` placeholder? Each one is a choice the skill has not settled yet (`UPSTREAM.md`, Open placeholders); the line it sits on does not work as written.
8. Does every `{name}` path in a contract resolve, with `{name}` as `_shared/install.md` sets it?
9. Plant a decision table row that another document cites by ID, with its line in `_meta/schema.md`, Citation IDs, and edit the row. Does `impact.py` name the citing document and exit 1, and exit 0 once the document is updated or acknowledged in `--ack`?
10. person: has the owner turned off Claude Code auto memory and Codex Memories?

If a step fails, fix the contract or the overlay that broke it. Do not add a "how memory works" note.

## Failure modes

- A record that copies code or a fact with a home. Point at it as `path#symbol`; `lint.py` then sees when it breaks.
- A second agent writing records for the session. The session saw the work; it writes.
- An agent's wording applied to the owner's references or preferences. Who may change what: `_shared/memory-write.md`, step 5.
- A record archived without its inbound links updated. Move it and its links in one change; `links.py` checks.
- `_index.md` edited by hand. Rerun `index.py`.
- A credential in a record. Write `see .env: {NAME}`. A key that leaked anyway: rotate it first, then remove the line in a normal commit; rewrite history only if the commit was pushed where others can read it.
- A lock removed while another session writes. Only the session that took it removes it; an old one goes to the owner.
- A remote on `{icmem}`: global memory leaves the machine.
- Overlays applied without the owner's go, or `map/` scaffolded before any code fact.
