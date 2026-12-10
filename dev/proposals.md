# Proposals waiting for the owner

Judgment-only edits to the owner's files (icmem ADR 0014). `memory/01_write` lists the waiting titles in `output/report.md`, and the capture step relays them in its reply; nothing here is applied until the owner says so. One entry per proposal; delete an entry once it's applied or declined (git keeps it). Applying a proposal that hardens a lesson also deletes that lesson, in the same commit.

<!-- Entry shape:
## {target file}: {one-line change}
- Evidence: {what was seen, with a `path#symbol` pointer, a commit or a session}
- Basis: {a basis word from _meta/types.yaml}
```diff
{the change}
```
-->

## {icmem}/preferences.md: add "If the plan is wrong, follow the design of record and report it."
- Evidence: the coordinator's WP5 brief, "Rules (Sy's)", verbatim: "If the plan is wrong, follow the design of record and report it." The coordinator's words for Sy's rule, not Sy's own message, so it waits for Sy (icmem ADR 0014). Instance: the plan followed icmem ADR 0021 over the brief on `quotes.py` (`../UPSTREAM.md`, "Known upstream drift").
- Basis: speaker's account
```diff
+- If the plan is wrong, follow the design of record and report it.
```
