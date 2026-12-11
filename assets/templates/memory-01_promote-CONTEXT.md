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
3. Take the write lock as `../../_shared/memory-write.md` step 1 says. Before anything moves, `python -I _tools/lint.py` and `python -I _tools/quotes.py` exit 0 with the draft still here, so no secret and no phrase from `_meta/keep-out.txt` reaches the Umbrella. On a fail, remove the lock, fix the draft, and start again at step 2.
4. Move the draft by line 1 of `output/check.md`:
   - `pass`: to `{icmem}/lessons/{slug}.md`, then `python -I _tools/index.py {icmem}/lessons` (with `{icmem}` as `install.md` sets it). A file already at that path is never overwritten: tell the owner and stop there.
   - `fail` on floor 4, `same as` a global lesson: that lesson is the fact's one home, and a second is never kept. Delete the draft. If its `## Evidence` quote is not in that lesson yet, add the quote and its `Learned from:` line there, in place.
   - any other `fail`: the lesson stays in this project. Move it to `../../lessons/{slug}.md`, drop `src.project`, and run `python -I _tools/index.py lessons`.
5. Keep line 1 of `output/check.md` for the commit messages, then delete `output/check.md`. `python -I _tools/lint.py` and `python -I _tools/links.py` exit 0. Commit in `{icmem}` what step 4 changed there, and in the workspace the draft's removal, the removal of `output/check.md` if it was committed, and what step 4 wrote, each commit message quoting the line 1 kept above: git keeps the verdict, and no deletion is left uncommitted.
6. Remove the lock. The reply tells the owner where the lesson went, and the verdict line.

## Outputs
- `output/check.md`, written by the Check
- the lesson, in `{icmem}/lessons/` or `../../lessons/`, or folded into the global lesson it repeats

## Check
small model: reads only the draft, `references/promotion-floors.md` and `{icmem}/lessons/_index.md`; never the session, its reasoning or other records. It judges every floor in the floors file and writes `output/check.md`: line 1 `pass` when every floor holds, else `fail: {the first floor that does not hold}`, and for floor 4 also `same as {icmem}/lessons/{slug}.md` or `opposite of {icmem}/lessons/{slug}.md`; then one line per floor, quoting the part of the draft it judged. A `fail` stops the promotion, not the lesson: step 4 keeps it in the project or in the global lesson it repeats, and the owner is not asked.

Runner, from the workspace root, with `{slug}` and `{icmem}` filled in by the session. It reads the draft and writes `output/check.md`, nothing else:
- Claude Code: `claude -p "Judge memory/01_promote/output/{slug}.md as memory/01_promote/CONTEXT.md, Check, says"` {B2: permission flags}
- Codex: `codex exec "Judge memory/01_promote/output/{slug}.md as memory/01_promote/CONTEXT.md, Check, says"` {B2: permission flags}
- Any other LLM with a command line: the same sentence, through its non-interactive mode.
- No command line: the draft waits in `output/`, and the session tells the owner. `AGENTS.md` routes the next session here.
