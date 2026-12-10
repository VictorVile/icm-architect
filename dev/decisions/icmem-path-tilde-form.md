---
type: decision
description: "Open: should the {icmem} install answer keep the ~/ form under the owner's home folder? The build uses it by default"
status: open
key: memory.icmem-path-form
tags: [icmem, install, umbrella, tilde, home-folder, keep-out, quotes, expanduser]
src: {by: claude-code, at: "2026-12-10T21:55:32Z", commit: 3c2f726, files: [../scripts/lint.py#umbrella, ../assets/templates/install.md]}
---
# Icmem path tilde form

## Decision
Open: should the `{icmem}` answer in `_shared/install.md` start with `~/` when the Umbrella is under the owner's home folder? The build uses this default: the template asks for the `~/` form, `lint.py` expands a `~/` value itself, and `links.py` never reads it.

## Context
With the home-folder path on `_meta/keep-out.txt`, as the install now asks, quotes.py failed the scaffold workspace: "_shared/install.md: contains a phrase from _meta/keep-out.txt", because install.md held the absolute Umbrella path. The build adopted the `~/` form (2026-12-10T20:43:18Z, commit 3c2f726), and the same run asked the owner whether it should stand.

## Rejected
- none yet: the question is open.

## Consequences
- Another answer changes `../assets/templates/install.md` and `lint.py#umbrella`.

## Links
- related [Dev out of shipped repository](dev-out-of-shipped-repository.md) - the same owner question asked both
