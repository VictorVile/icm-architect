# Install answers

Written once when memory is added (`references/memory.md` in the icm-architect skill, Install, slice 1); never asked again. Contracts write these as `{name}` placeholders, so this is their one home. One answer per line: the placeholder, a colon, then its value in backticks. `lint.py` reads `{icmem}` from its line.

- `{icmem}`: `{the Umbrella folder, with / on every OS; start it with ~/ when it is under the owner's home folder}`

`{icmem}` is the Umbrella folder above all projects. It holds the global `lessons/` shelf and `preferences.md`, and is its own git repository, local only (its `AGENTS.md` states the rule). A value starting `~/` keeps the home-folder path, which is on `_meta/keep-out.txt`, out of the workspace.

`links.py` skips `{placeholder}` paths; the memory walk test checks that each one resolves (`references/memory.md` in the skill).
