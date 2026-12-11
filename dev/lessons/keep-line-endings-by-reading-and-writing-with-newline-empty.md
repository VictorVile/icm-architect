---
type: lesson
description: "Text read with newline='' or decoded from bytes keeps its CR: parse lines with patterns that stop at CR as well as LF, never normalize, and write back with newline='' so each file keeps its own endings"
status: verified
tags: [crlf, lf, cr, newline, read_bytes, read_text, decode, utf-8, bom, frontmatter, line-endings, universal-newlines]
src: {commit: b4bc761, files: [../scripts/lint.py#read, ../scripts/lint.py#mark_stale, _tools/tests/test_templates.py#test_mark_stale_keeps_line_endings_and_bom], at: "2026-12-11T00:18:27Z"}
---
# Keep line endings by reading and writing with newline empty

## Lesson
When code reads a file it may rewrite, read it with `newline=''` (or decode its bytes), so CR stays in the text; make every line pattern stop at CR as well as LF (`[^\r\n]*`) and strip parsed values, instead of turning CRLF into LF; write it back with `newline=''`, so a CRLF, LF or mixed file changes only where the code meant it to.

## Applies when
Code parses line-based text such as frontmatter from files that may have CRLF or mixed endings, or rewrites such files in place.

## Evidence
> FAIL test_mark_stale_keeps_crlf_and_run_needs_a_lock: cannot read decisions/pointer-check.md: character '\r' (tabs and control characters are outside)

Learned from: a failing test, root-caused to a frontmatter value that kept the CR a bytes decode leaves in the text. The fix that keeps each file's endings is checked by the test this record points at, which passes at the commit in `src`.

## Links
