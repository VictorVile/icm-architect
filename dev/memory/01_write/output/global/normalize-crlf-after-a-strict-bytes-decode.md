---
type: lesson
description: "Reading text as bytes and decoding keeps CRLF that read_text turned into LF: normalize CRLF to LF on read, and write with newline='' to keep CRLF on disk"
status: active
basis: verified
key: python.strict-text-read
tags: [crlf, lf, newline, read_bytes, read_text, decode, utf-8, frontmatter, line-endings, universal-newlines]
src: {by: claude-code, project: icm-architect, commit: 3c2f726, files: [../scripts/lint.py#read_strict, ../scripts/lint.py#mark, _tools/tests/test_templates.py#test_mark_stale_keeps_crlf_and_run_needs_a_lock], at: "2026-12-10T20:46:07Z", event_at: "2026-12-10T20:43:18Z"}
---
# Normalize CRLF after a strict bytes decode

## Lesson
When a Python reader moves from `read_text()` to a strict `read_bytes().decode(...)`, replace CRLF with LF after decoding, since only `read_text()` translates newlines; when it writes the file back, open it with `newline=""` so CRLF files stay CRLF on disk.

## Applies when
Code decodes file bytes itself (to fail on bad encodings) and then parses line-based text such as frontmatter, or rewrites files that may have CRLF endings.

## Evidence
> FAIL test_mark_stale_keeps_crlf_and_run_needs_a_lock: cannot read decisions/pointer-check.md: character '\r' (tabs and control characters are outside)

Root cause from the same failure: the frontmatter ended in a lone CR. Re-checked 2026-12-10: `read_text()` returns `'a: 1\n---\n'` for CRLF bytes, `read_bytes().decode("utf-8")` returns `'a: 1\r\n---\r\n'`.

## Links
