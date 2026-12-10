---
type: lesson
description: "A check that picks its files from git status never sees git-ignored files: keep what it must cover out of .gitignore, or add those files by path"
status: verified
key: "git.status-driven-scan"
tags: [git, status, porcelain, untracked, gitignore, ignored, scan, secrets, lint, changed-files]
src: {by: claude-code, project: icm-architect, commit: 0fdf7d4, files: [../scripts/lint.py#changed], at: "2026-12-10T21:56:15Z"}
---
# A scan driven by git status misses ignored files

## Lesson
A check that limits itself to new or changed files by asking `git status` never sees a git-ignored file, even with untracked files listed. Keep the files it must cover out of `.gitignore`, or add them to the scan by path.

## Applies when
Writing or changing a scan (secrets, lint, format) that takes its file list from git, or adding an ignore rule for files such a scan must cover.

## Evidence
> 2 changed or staged files scanned with the built-in list, 0 problems

Signal: a script verdict that passed wrongly: the secret scan, run on a scratch repository holding a token in a git-ignored file, root-caused to the ignore rule. Re-checked 2026-12-10: in a scratch repository, `git status --porcelain=v1 --untracked-files=all` lists an untracked file and leaves out an ignored one.

## Links
