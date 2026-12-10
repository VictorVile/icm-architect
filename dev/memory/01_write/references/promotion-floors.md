# Promotion floors

A lesson goes global only if every floor holds. Each floor names the condition it guarantees; there are no scores and no counts (icmem ADR 0018).

1. **Not project-bound.** It names no path, module, client, stack version or person specific to this project. Guarantees: a stage in another project can act on it as written.
2. **Evidence is real.** Its `## Evidence` quote appears verbatim in a signal file in `memory/signals/`; `lint.py` checks the draft against them in the Check, before the signals are cleared. Guarantees: it rests on something that happened, not on the writer's summary.
3. **Rests on outcome, not presence.** The evidence is the owner's correction, a failing test or a script verdict, not "the session went well with it loaded". Guarantees: credit comes from outcome signals only.
4. **No clash.** No active lesson in `{icmem}/lessons/_index.md` says the opposite, and none already says the same (if one does: keep it local and link the two). Guarantees: one home per fact; no global contradiction.
5. **Untrusted text stays local.** A lesson with `basis: not checked` never goes global. Guarantees: a web page or PR comment can't become a rule in every project.

Not judged: whether the lesson was "followed", how well it is written, or how often it came up.
