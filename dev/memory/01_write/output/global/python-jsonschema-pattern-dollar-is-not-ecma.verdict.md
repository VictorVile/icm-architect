keep-local
1. "Not project-bound. It names no path, module, client, stack version or person specific to this project." - fails: the lesson body is generic, but its frontmatter `src` names this project (`project: icm-architect`) and project-specific modules and paths (`../scripts/lint.py#ecma`, `_tools/tests/test_templates.py#test_schema_checker_agrees_with_jsonschema`).
2. "Evidence is real. Its `## Evidence` quote appears verbatim in a signal file in `memory/signals/`" - fails: cannot be checked from my allowed inputs; matching the quote requires reading `memory/signals/`, which I am not permitted to read.
3. "Rests on outcome, not presence. The evidence is the owner's correction, a failing test or a script verdict" - holds: the Evidence quote is a failing test line (`FAIL test_schema_checker_agrees_with_jsonschema`), an outcome signal.
4. "No clash. No active lesson in `{icmem}/lessons/_index.md` says the opposite, and none already says the same" - holds: `lessons/_index.md` lists no active lessons (only its generated header), so nothing clashes.
5. "Untrusted text stays local. A lesson with `basis: not checked` never goes global." - holds: `basis: verified`.
