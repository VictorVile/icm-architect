---
type: lesson
description: "Before proposing a mechanism, search the decision records and ADRs for it by name; one already rejected is raised as a reversal with its old reason, not as a new idea"
status: verified
tags: [brainstorm, proposal, mechanism, adr, rejected, known-limit, reversal, hash, pin, stale]
src: {project: icm-architect, at: "2026-12-11T06:40:00Z"}
---
# Search decisions before proposing a mechanism

## Lesson
Before recommending a mechanism, search the decision records, ADRs and their Known limit sections for it by name and by what it does. If one rejected it, present the proposal as a reversal: quote the old reason and say what new evidence answers it.

## Applies when
A session brainstorms or recommends a design change for a project that already has decision records or ADRs.

## Evidence
> Supersedes D6 and the `stale.py` part of 0013, 0017 and 0018. ... What goes: `stale.py`; `path@blob12`; the 12-hex collision floor

> Code that changes under a pointer that still resolves is not flagged ... Accepted as a known limit (Sy, card G2, 2026-12-10 16:02 UTC); a git-diff flag was rejected as noise

Learned from: a root-caused failure. The stale-memory brainstorm of 2026-12-11 recommended content pins and a stage-start check, the owner approved building it, and only the build found the two quotes above (icmem ADR 0021 and its Known limit). The owner had to be asked again.

## Links
