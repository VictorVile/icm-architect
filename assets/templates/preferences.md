# Preferences

The owner's file, in the owner's format. Written by the setup questionnaire ("ask once, never again", ICM A6.11); later corrections arrive under icmem ADR 0014. The global file `{icmem}/preferences.md` holds preferences for every project; a project's `_shared/preferences.md` holds only the ones specific to that project (ADR 0019). Every stage lists both; a project line with the same key wins. A project line identical to a global one is a copy, and `lint.py` fails it.

- {one preference per line, with an example}
