# Promotion floors

A lesson goes global only if every floor holds. Each floor names the condition it guarantees; there are no scores and no counts.

1. **Not project-bound.** The rule, which is the title, `description`, `key`, `tags`, `## Lesson` and `## Applies when`, names no path, module, client, stack version or person specific to this project. `src` is not judged: it is provenance, and the write step puts the project's name and pointers there on purpose. The `## Evidence` section is not judged either: it quotes what happened (floor 2), so it may name this project's paths. Guarantees: a stage in another project can act on it as written.
2. **Evidence is quoted.** `## Evidence` is a verbatim `>` quote of the owner's words or of a check's output, not the writer's summary of them. Guarantees: it rests on something that happened.
3. **Rests on outcome, not presence.** The evidence, by the `Signal:` line under its quote, is the owner's correction, a failing test or a script verdict, not "the session went well with it loaded". Guarantees: credit comes from outcomes only.
4. **No clash.** No lesson in `{icmem}/lessons/_index.md` says the opposite, and none already says the same. A fail names that lesson, `same as` or `opposite of` it. Guarantees: one home per fact; no global contradiction.
5. **Untrusted text stays local.** A lesson with `status: not checked` never goes global. Guarantees: a web page or a pull request comment can't become a rule in every project.

Not judged: whether the lesson was "followed", how well it is written, or how often it came up.
