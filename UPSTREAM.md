# Upstream - fork point and patch list

This repository is a fork of `RinDig/icm-architect`. It adds the memory form and touches upstream text only where the patch list below says. Sync procedure: icmem ADR 0017, Consequences.

The Basis column and the ADR ids on this page name decision records in the icmem design repository, where the memory form was designed. They are provenance for whoever maintains this fork; nothing an installed skill or a workspace does depends on them, and the files a workspace receives cite only the skill's own files.

## Installing this fork

From a clone, run from the repository root:
`git archive --prefix=icm-architect/ HEAD | tar -x -C <skills dir>`
This leaves out `dev/`, the fork's own workspace (its tests and records), and `.gitattributes`, both export-ignored. Copying the folder, or installing from the Git URL as `README.md` describes, carries `dev/` along: delete `<skills dir>/icm-architect/dev/` after such an install. `dev/_tools/tests/` builds its test workspace from the copy table in `references/memory.md`.

## Fork point

- Upstream: `https://github.com/RinDig/icm-architect`
- Commit: `8bc2f5610d3843b3ffa31a142effe6b6337fef3c`

## Upstream files at the fork point

SHA-256 of every tracked upstream file at the fork point, in `sha256sum` format. Generated with `git ls-files -z | xargs -0 sha256sum` before any fork edit. Check from the repository root:
`awk '/^```sha256/{f=1;next}/^```/{f=0}f' UPSTREAM.md | sha256sum -c --quiet`
The check fails for exactly the files in the patch list. Any other failure is upstream text edited by mistake.

```sha256
e13cd56a64956720629206c84499871594585bb3e17b6ef01ccca570cf38ce1d  LICENSE
c5dd20a5e01f003ea86f3a603fcf3fb358724f29a741adc763d40631802f93a1  README.md
f655cd999ab3181ed04e00ad5eaa2733b69481765d5231b6cfe79a9b6222e96a  SKILL.md
796986da1d3d8033728b3473f85f7338561d14de1d54ebce80f937ad41cbc0c5  assets/templates/CONTEXT.md
47dc45325ae63f7169452390e57570d51bf1eb877d46f4e610fa36a7e86a1590  assets/templates/bundle-schema.md
5d106bd372da8e21daf838620aedb94db589d4fdbf9ca64f45ad13264e327e27  assets/templates/claim.md
eaac757f2b49329ecb9c8b4b32497510e1c4cb4ff1137dd3157c9e9410d02d01  assets/templates/concept.md
fb24127842997ef26df255725fedca524e7126b2106d0652342a6cdf2a154a6b  assets/templates/context-map-node.md
dcb86b14c2c4c0c33248028b18f49bde0442bb14e5b952a504f93939778f417f  assets/templates/context-map-schema.md
4ec16bd656ee04c726bf354cc053ec7c7fd8b913bc44843bfdfc04255e0abe0f  assets/templates/entry.md
54ef9c8d7cf863a4273faa2e735b8650281c281b1fe2573164caf29a285328f6  assets/templates/keep-out.txt
614bf1620533c2b0f48fde415caf3d0158b6b4847b80aa7e992b46a1bb1b1a3a  assets/templates/object.md
ab792e8c0ef28b31b5ed161bc61b3493b3d65a62322b0b21bc44a92b853208b9  assets/templates/plan.md
f29f4b4460f1634cf58324dd48e0c510eda34031026c8eb7da009219ee2a9707  assets/templates/process.md
69d31e7e17035948fa2c7b52e2d6096c770390c6bea06e9ff04b2ffe9b29b021  assets/templates/questionnaire.md
1711a98459b984771eb8302e31958ae87722d2c3e4620632676770c04a2f8f3c  assets/templates/source.md
29d1bd63ff41782dae4054d30a343f09156de1164d5063008f605e541b4e2e19  assets/templates/stage-CONTEXT.md
332b6be8d0f6d3a70e692ab6c6fa9e198acc61c35f6b05fce430b9cbfc5ebf53  references/bundle-from-sources.md
ac179d2fad14ded9bc727a28d4cfc1e215535870e8002cddf05c07d619c6001b  references/core.md
2fa1b9f3409902ef3b5b81b103bb50d0e44eb06209c971e443d741e9a7df291d  references/forms.md
233a45b4714f4c3f1f6a68c6100e7e6a5d3308837887f82625de03f9495df21a  references/system-map.md
7455d768c55b62251c10e0c89a18681d4672b9dc95c12e5613cb7114f0f4676d  scripts/index.py
c2bf754759e241300525d47bf01a584b22d4acd7f4e05a6867af6b89e9cf9d6b  scripts/links.py
c0c4c6f988604158869d9c0ccd1cf6fc1d78af49f11dbca1d927dbf95443d959  scripts/quotes.py
87468fa256780e32be7384d2e4a1d36761f313487fb11f3b5557f22bbbfaea24  scripts/viz.py
```

## Patch list

| Patch | File | Change | Basis |
|---|---|---|---|
| P1 | `scripts/index.py` | The `_index.md` line shows the basis when it is `stale` or `not checked`, as `(status, basis)` | icmem ADR 0021 |
| P2 | `SKILL.md` | Description trigger "add memory to this workspace" | icmem ADR 0017 |
| P3 | `SKILL.md` | Memory row in the forms table | icmem ADR 0017 |
| P4 | `SKILL.md` | The Check grammar paragraph and its walk-test bullet | icmem ADR 0017 |
| P5 | `SKILL.md` | References list gains the memory reference and the fork's scripts | icmem ADR 0017 |

Every other fork file is added, not patched, and sits outside the hash block above.

## Open placeholders

Two lines ship with a `{B<n>: ...}` placeholder that the fork's maintainer has not settled. `lint.py` prints each one it finds in a workspace as a warning, and the memory walk test (`references/memory.md`, item 8) asks about it.

- `{B2: permission flags}` in `assets/templates/memory-CONTEXT.md`: the flags `claude -p` and `codex exec` need to write and commit without a person at the prompt. Until it is settled, the runner lines do not work as written; use the No CLI route there.
- `{B4: uv on the git-hook PATH, probe at go-build}` in `references/memory.md`, Install slice 2: whether a pre-commit hook can find `uv` on Windows. Until it is settled, offer no hook that runs through `uv`.

## Known upstream drift, not edited

Each item below is left as upstream wrote it, to keep upstream syncs cheap (icmem ADR 0017).

- `README.md` and `references/forms.md` (its `Contents:` line) still name five forms. The memory form is listed only in `SKILL.md`.
- Upstream files that hold em dashes: `references/forms.md`, `references/system-map.md`, `references/bundle-from-sources.md`, `assets/templates/context-map-node.md`, `assets/templates/context-map-schema.md`, `assets/templates/questionnaire.md`, `scripts/viz.py`. The fork's em-dash test covers only files the fork added.
- `scripts/links.py` run on this repository reports `assets/templates/entry.md` and the `## Inputs` paths of the memory templates (`assets/templates/memory-*.md`) broken, because it skips `_templates/` but not `assets/templates/`, and those paths resolve only once a template is copied into a workspace. Run it with `--skip templates --skip dev`.
- `scripts/quotes.py` stays unmodified. The memory form needs no edit to it (icmem ADR 0021, "What goes"). It checks no quote in lesson Evidence, which is a `>` block with no source key.
