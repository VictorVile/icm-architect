# Record schema - the words and fields of the memory shelves

What a memory record holds, in prose. Each record is a copy of its template in `_templates/`, and the template shows the shape; this file names the words. `_tools/lint.py` checks only that each record's `type:` and `status:` words appear here in backticks. When practice and this file disagree, the session proposes the change to the owner and this file is edited.

## Record types

| `type:` | Lives at | Template | Form |
|---|---|---|---|
| `decision` | `decisions/{slug}.md`: a decision, or an open question only the owner can settle | `_templates/decision.md` | Record library |
| `lesson` | `lessons/{slug}.md`; global ones in `{icmem}/lessons/{slug}.md`; a draft bound for global in `memory/01_promote/output/` | `_templates/lesson.md` | Record library |
| `object` | `map/objects/{cluster}/{slug}.md`, once `map/CONTEXT.md` alone can no longer answer "what is X, what else moves". Before that, code facts live in `map/CONTEXT.md` itself | `_templates/map-object.md` | System map (`references/system-map.md` in the icm-architect skill) |

The sections of each type are the headings of its template, in order, then `## Links`.

## Status words

One `status:` line per record. `_index.md` shows it, so a reader sees it before opening the record.

- `verified`, `speaker's account`, `not checked`: as the claim template of the icm-architect skill defines them (`assets/templates/claim.md`, Status words). A record that rests only on a web page or a pull request comment is `not checked`.
- `stale`: a `src.files` pointer no longer resolves; `_tools/lint.py` writes it (`references/system-map.md` in the skill, Nouns: "`stale` is allowed"). The session that next touches the record fixes the pointer and sets the status from the evidence.
- `open`: a decision record that is still a question only the owner can settle (the claim template's "needs the speaker"). It shows as `(open)` in `decisions/_index.md`; deciding it sets one of the words above.

An archived record keeps its status and lives in its shelf's `_archive/`: the folder says it is archived.

## Fields

- `type`, `status`: the words above.
- `description`: one line; `_index.md` shows it.
- `key`: what the record governs, like `python.run-command`; a project lesson with the same key as a global one wins.
- `tags`: words a later `rg` search might use.
- `src`: where the record came from, and the pointers it rests on. `by` (the agent), `at` (UTC date-time of the write), `commit`, and `files`, each a `path#symbol` pointer from the workspace root that `_tools/lint.py` follows. A global lesson adds `project`. An outside source goes in `cites` as `{url, accessed, internal}`, with `internal: true` for a non-public source; it points, never copies.

## Rules

- File names are lowercase kebab slugs that name the fact.
- A record never copies what code, git or another home already holds; it points at it.
- `## Links` lines read `- related [{title}]({relative path}) - {why}`. A link never points into a stage folder; a stage file a record rests on goes in `src.files`.
- A correction edits the one record in place; git is the history.
- A record that no longer holds moves to its shelf's `_archive/` by hand, with every link to it updated in the same change (the icm-architect skill's `SKILL.md`, Restructure mode, step 4); `python -I _tools/links.py` checks it.
