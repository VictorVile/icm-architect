# Memory lines for a stage contract

What the memory form adds to each of the owner's stage contracts, only after the owner's go (`references/memory.md` in the icm-architect skill, Install). Every other line of the contract stays the owner's. Paths are written for a stage folder at the workspace root (`../` reaches the root); for a stage under `stages/`, each leading `../` becomes `../../`.

## Inputs

Add these Reference lines:
- Reference (every run): `../_shared/install.md` (sets `{icmem}`, the Umbrella folder the lines below start with)
- Reference (every run): `../decisions/_index.md` (jump from it to a record; never crawl the folder)
- Reference (every run): `../lessons/_index.md` (this project's lessons)
- Reference (every run): `{icmem}/lessons/_index.md` (global lessons; a project lesson that links one as overridden wins)
- Reference (every run): `{icmem}/preferences.md` (the owner's preferences for every project)
- Reference (every run): `../_shared/preferences.md` (this project's preferences)

When the first code fact creates `map/`, the session proposes `../map/AGENTS.md` as one more line the same way, and waits for the owner's go.

## Process

A new last step, after the owner's steps:
- Run `../_shared/memory-write.md`.
