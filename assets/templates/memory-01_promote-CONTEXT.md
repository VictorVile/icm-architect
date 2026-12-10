# 01_promote - judge whether a lesson holds in any project

One job: decide whether a draft lesson goes to the Umbrella or stays in this project. The session that wrote the draft runs this step when `output/` holds one; a small model judges it. Commands run from the workspace root; paths in the text are relative to this file.

## Inputs
- Working (this run): `output/{slug}.md`, one draft, written by `../../_shared/memory-write.md` step 4
- Reference (every run): `../../_shared/install.md` (sets `{icmem}`, the Umbrella folder)
- Reference (every run): `references/promotion-floors.md`
- Reference (every run): `{icmem}/lessons/_index.md`
- Do NOT load: the session's reasoning, this project's other records.

## Process
1. If `output/` holds no draft, stop. With more than one, run this step once per draft.
2. Run the Check below on the draft, through the runner line for your harness. The session never judges its own draft.
3. `pass`: move the draft to `{icmem}/lessons/{slug}.md`, run `python -I _tools/index.py {icmem}/lessons` (with `{icmem}` as `install.md` sets it), and commit both in `{icmem}`.
4. `fail`: the lesson stays in this project. Move it to `../../lessons/{slug}.md`, drop `src.project`, and run `python -I _tools/index.py lessons`.
5. Delete `output/check.md`: the moved lesson is the result.

## Outputs
- `output/check.md`, written by the Check
- the lesson, in `{icmem}/lessons/` or `../../lessons/`

## Check
small model: reads only the draft, `references/promotion-floors.md` and `{icmem}/lessons/_index.md`; never the session, its reasoning or other records. It judges every floor in the floors file and writes `output/check.md`: line 1 `pass` when every floor holds, else `fail: {the first floor that does not hold}`; then one line per floor, quoting the part of the draft it judged. A `fail` stops the promotion, not the lesson: step 4 keeps it in the project, and the owner is not asked.

Runner, from the workspace root, with `{slug}` and `{icmem}` filled in by the session. It reads the draft and writes `output/check.md`, nothing else:
- Claude Code: `claude -p "Judge memory/01_promote/output/{slug}.md as memory/01_promote/CONTEXT.md, Check, says"` {B2: permission flags}
- Codex: `codex exec "Judge memory/01_promote/output/{slug}.md as memory/01_promote/CONTEXT.md, Check, says"` {B2: permission flags}
- Any other LLM with a command line: the same sentence, through its non-interactive mode.
- No command line: the draft waits in `output/`, and the session tells the owner. `AGENTS.md` routes the next session here.
