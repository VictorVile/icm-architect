# Memory - shelves of records plus one writer stage, nested in another form

Read this when agents should keep what they learn across runs of an existing workspace. Do not restate the invariants or the other forms. Those live in `SKILL.md` and `forms.md`.

## Copy table

Each row puts one template from `assets/templates/` (or the skill's `scripts/`) into the workspace. `{icmem}` is the Umbrella folder, set in `_shared/install.md`. How: `copy` writes the file as is; `append` adds its lines to the end of the file; `merge` adds its rows or lines to the owner's file, only after the owner's go; `folder` makes an empty folder with a `.gitkeep`. `dev/_tools/tests/scaffold.py` reads this table.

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
| `memory-gitignore.txt` | `.gitignore` | append |
| `memory-gitattributes.txt` | `.gitattributes` | append |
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
