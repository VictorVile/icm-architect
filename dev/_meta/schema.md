# Record schema - the rules of the memory shelves

One home for each rule: field shapes are in `record.schema.json`; types, statuses, basis words and link verbs are in `types.yaml`. This file only explains them. When practice and these files disagree, the next `memory/01_write` run that notices reconciles them, or proposes the change in `proposals.md`.

The memory form writes three kinds of record, all forms of the icm-architect skill:

| Record | Where | Form |
|---|---|---|
| decision (also an open question) | `decisions/{slug}.md` | Record library |
| lesson | `lessons/{slug}.md`; global ones in `{icmem}/lessons/{slug}.md` | Record library in a project; a shared shelf on the Umbrella above projects |
| object card | `map/objects/{cluster}/{slug}.md`, once one `map/CONTEXT.md` plus an index can no longer answer "what is X / what else moves". Before that, code facts live in `map/CONTEXT.md` itself, the small form | System map (`system-map.md` in the skill) |

Everything else the memory form writes goes into the owner's own files, in the owner's format: the preferences files, and stage `references/` only as proposals or on the owner's verbatim correction (`memory/01_write/CONTEXT.md`, step 6).

Every record:
1. **File name** is a lowercase kebab slug that names the fact. No random part. Lint fails on a second record whose title, turned into a slug, matches an existing file name in the same shelf.
2. **Frontmatter:** `type`, `description`, `status`, `basis`, `src`, plus `key` (the types `types.yaml` marks), `blocks` (open questions: the stages whose Check fails while it's open) and `tags`. Every field has a reader: `key` (lint, one decided or active record per key), `blocks` (stage Checks), `tags` (`rg` at capture), `src` (the `verified` rule; `event_at`, so an older event never overwrites a newer edit; `project`, the provenance of a global lesson); `src.files` pointers (`lint.py --mark-stale`). `src.cites` is the one citation format for outside sources: `{url, accessed, internal}`, with `internal: true` for a non-public source. It points, never copies; a record that rests only on a cited web page has `basis: not checked` (untrusted content is data).
3. **`# Title`**, the first heading.
4. **The type's sections**, in order, from `types.yaml`.
5. **`## Links`**, one per line: `- contradicts [Title]({path})` for a clash, or `- related [Title]({path}) - {why}`. A link never points into a stage folder (`{NN}_{stage}/`): every stage reads these shelves, and a shared reference references no stage. A stage file a record rests on goes in `src.files` as a pointer. No record stores backlinks: they would copy a link whose home is the other record. To find what links here, run `python -I _tools/links.py --graph {file}`; for code, the map's change-impact index.

**Lifecycle.** An open question is a decision with `status: open` and `basis: needs the speaker`; it lists the stages it blocks in `blocks:`. Each stage's Check has one standing part, `python -I _tools/lint.py --blocked {stage}`, which fails on any open record naming that stage. Deciding the record clears the block; nobody edits a Check. A record that changes is edited in place; git is the history (this is the rule's home; the shelf contracts point here). A reverted lesson moves to `_archive/` with its inbound links rewritten. **Split or merge:** the parts or the record that remains are edited or written as usual; the record a split empties or a merge absorbs is `dead`, and `archive.py --dead` moves it to `_archive/` and rewrites every inbound link in the same commit. Nothing is deleted, except a lesson whose rule moved into the owner's reference (`memory/01_write/CONTEXT.md`, step 6). `lint.py --mark-stale` sets `basis: stale` when a `path#symbol` pointer no longer resolves. A record never copies what has a home.
