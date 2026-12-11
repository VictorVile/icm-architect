# Record schema - the words and fields of the memory shelves

What a memory record holds, in prose. Each record is a copy of its template in `_templates/`, and the template shows the shape; this file names the words. `_tools/lint.py` reads the table below: a record's `type:` must be a word in its first column, and its `status:` a word in the `status:` column of that type's row. When practice and this file disagree, the session proposes the change to the owner and this file is edited.

## Record types

| `type:` | `status:` | Lives at | Template | Form |
|---|---|---|---|---|
| `decision` | `open`, `verified`, `speaker's account`, `not checked`, `stale` | `decisions/{slug}.md`: a decision, or an open question only the owner can settle | `_templates/decision.md` | Record library |
| `lesson` | `verified`, `speaker's account`, `not checked`, `stale` | `lessons/{slug}.md`; global ones in `{icmem}/lessons/{slug}.md`; a draft bound for global in `memory/01_promote/output/` | `_templates/lesson.md` | Record library |
| `object` | `stub`, `verified`, `stale` | `map/objects/{cluster}/{slug}.md`, once `map/CONTEXT.md` alone can no longer answer "what is X, what else moves". Before that, code facts live in `map/CONTEXT.md` itself | `_templates/object.md` | System map |
| `process` | `stub`, `verified`, `stale` | `map/processes/{slug}.md`, only for a movement that actually runs, once object cards exist | `_templates/process.md` | System map |

The sections of a `decision` or `lesson` are the headings of its template, in order, then `## Links`. An `object` or `process` card is the System map form's own card, its template copied unchanged from the skill (`references/system-map.md` in the icm-architect skill, Object card); its fields and sections are that form's.

## Status words

One `status:` line per record. `_index.md` shows it, so a reader sees it before opening the record.

- `verified`, `speaker's account`, `not checked`: as the claim template of the icm-architect skill defines them (`assets/templates/claim.md`, Status words). A record that rests only on a web page or a pull request comment is `not checked`.
- `stale`: a `src.files` pointer no longer resolves; `_tools/lint.py` writes it (`references/system-map.md` in the skill, Nouns: "`stale` is allowed"). The session that next touches the record fixes the pointer and sets the status from the evidence.
- `open`: a decision record that is still a question only the owner can settle (the claim template's "needs the speaker"). It shows as `(open)` in `decisions/_index.md`; deciding it sets one of the words above.
- `stub`: a map card with frontmatter only, as the System map form starts one (`references/system-map.md` in the skill, slice 1).

An archived record keeps its status and lives in its shelf's `_archive/`: the folder says it is archived.

## Fields

- `type`, `status`: the words above.
- `description`: one line; `_index.md` shows it.
- `tags`: words a later `rg` search might use.
- `src`: where the record came from, and the pointers it rests on, on one line as the template writes it. `at` (UTC date-time of the write), `commit`, and `files`, each a `path#symbol` pointer from the workspace root, inside its git repository, that `_tools/lint.py` follows. A global lesson adds `project`, and only a global lesson. An outside source is a plain `url`; it points, never copies.

## Rules

- File names are lowercase kebab slugs that name the fact; the slug is a record's only id.
- A record never copies what code, git or another home already holds; it points at it.
- A record states what must hold and why, never what the code is now. Write "the report opener needs WAL, because readers run while the writer holds the lock", not "`db.connect` uses WAL". A rollback, a revert or a branch switch can undo the code; it does not undo the reason. `src.files` says where it holds when the record is written, and the code is the home of what it is today.
- `## Links` lines read `- related [{title}]({relative path}) - {why}`. A link never points into a stage folder; a stage file a record rests on goes in `src.files`.
- A project lesson that overrides a global one says so in its `## Links`: `- related [{title}]({icmem}/lessons/{slug}.md) - overridden in this project: {why}`.
- A correction edits the one record in place; git is the history.
- A record that no longer holds moves to its shelf's `_archive/` by hand, never on the session's own say: the session proposes the move in the session, with every link to it it found, and moves it after the owner's go (the icm-architect skill's `SKILL.md`, Restructure mode, steps 4 and 5). The move and the updated links are one change; `python -I _tools/links.py` checks it.

## Citation IDs

`_tools/impact.py` reads the block below to find which IDs a change edited, then lists every document that cites one. A line is a regex that matches the line defining an ID, such as a table row or a heading; `path: {regex}` matches a file name instead. Group 1, or else the whole match, is the ID. A record's slug needs no line: `impact.py` knows it. The block ships with examples only. When the session sees documents cite an ID form with no line here, it proposes one to the owner, as this file's first paragraph says.

```ids
# ^\|\s*(D\d+)\b            a decision table row: | D5 | ...
# path: adr/(\d{4})-         an ADR file: adr/0021-*.md
```
