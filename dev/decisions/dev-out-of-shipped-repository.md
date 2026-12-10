---
type: decision
description: "Open: is UPSTREAM.md's install note (git archive, or delete dev/ after a copy) enough, or should dev/ leave the shipped repository?"
status: open
basis: needs the speaker
key: fork.shipped-tree
blocks: []
tags: [dev, install, readme, upstream, git-archive, gemini, skills-dir, branch, repository]
src: {by: claude-code, at: "2026-12-10T20:46:07Z", event_at: "2026-12-10T20:43:18Z", commit: 3c2f726, files: [../UPSTREAM.md]}
---
# Dev out of shipped repository

## Decision
Open: `README.md` is upstream text and stays unedited, so `../UPSTREAM.md` now says how to install without `dev/` (`git archive`) and to delete `dev/` after a folder or Git URL install. Is that enough, or should `dev/` leave the shipped repository (another branch or repository)? The build uses this default: the note in `../UPSTREAM.md`.

## Context
README says "Put the `icm-architect/` folder in" a skills dir, or "install it with `gemini skills install` and this repo's Git URL", and both carry `dev/` (signal of 2026-12-10T20:43:18Z).

## Rejected
- none yet: the question is open.

## Consequences
- Blocks no stage: the signal names none. Moving `dev/` out would change the decided fork workspace record.

## Links
- related [Fork workspace in dev](fork-workspace-in-dev.md) - the owner's choice this question would revisit
- related [Icmem path tilde form](icmem-path-tilde-form.md) - the same owner question asked both
