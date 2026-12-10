# icmem - the Umbrella above every project

Global memory shared by every project that has the memory form. A local git repository (the one rule, below).

## Where things live

| Folder | What it holds |
|---|---|
| `lessons/` | lessons that hold in any project: `lessons/_index.md` is the catalog, `lessons/CONTEXT.md` the shelf contract |
| `preferences.md` | the owner's preferences for every project, in the owner's format |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| a stage needs global lessons | `lessons/_index.md` | the lesson it names |
| a stage needs the owner's preferences | `preferences.md` | the end of the file |
| a lesson should go here | a project's `memory/01_promote/CONTEXT.md` | its Check passes |
| a preference should go here | a project's `_shared/memory-write.md` | its Check passes |

## The one rule

Only a project's memory steps write here: a lesson after `memory/01_promote` passes, a preference in the owner's own words. This repository has no remote and nothing here is pushed: global memory stays on this machine.
