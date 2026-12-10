# Install answers

Written by the setup questionnaire when memory is added ("ask once, never again", ICM A6.11). Contracts write these as `{name}` placeholders, so this is their one home. One answer per line: the placeholder, a colon, then its value in backticks. `lint.py` reads the value from that line and fails while it still holds `{`.

- `{icmem}`: `{absolute path of the Umbrella folder, with / on every OS}`

`{icmem}` is the Umbrella folder above all projects. It holds the global `lessons/` shelf and `preferences.md` (icmem ADR 0018, 0019), and is its own git repository, local only: no remote and no push (ADR 0018).

`links.py` skips `{placeholder}` paths, so `lint.py` resolves each one from this file and fails if the target is missing.
