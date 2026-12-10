# Preferences

The owner's file, in the owner's format. Written once at install; later changes come from `memory/01_write` (step 3: the owner's verbatim words apply, anything inferred is a proposal). The global file `{icmem}/preferences.md` holds preferences for every project; a project's `_shared/preferences.md` holds only the ones specific to that project. Every stage lists both; a project line with the same key wins. A project line identical to a global one is a copy, and `lint.py` fails it.

<!-- One preference per line, as a "- " list item, with an example. -->
