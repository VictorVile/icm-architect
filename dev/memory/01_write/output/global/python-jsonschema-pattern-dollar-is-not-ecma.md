---
type: lesson
description: "python-jsonschema checks pattern with re.search, so $ also matches before a final newline; ECMA-262's $ does not. Turn $ into \\Z, and leave such values out of a differential test against it"
status: active
basis: verified
key: jsonschema.pattern-anchor
tags: [jsonschema, pattern, regex, ecma-262, re.search, dollar, "\\Z", trailing-newline, differential-test, oracle]
src: {by: claude-code, project: icm-architect, commit: 3c2f726, files: [../scripts/lint.py#ecma, _tools/tests/test_templates.py#test_schema_checker_agrees_with_jsonschema], at: "2026-12-10T20:46:07Z", event_at: "2026-12-10T20:43:18Z"}
---
# Python jsonschema pattern dollar is not ECMA

## Lesson
A JSON Schema `pattern` follows ECMA-262, where `$` (no multiline flag) matches only at the very end; Python's `$` also matches before a final newline. A checker that runs patterns through Python's `re` turns each `$` outside a character class into `\Z`, and a test that uses python-jsonschema as its oracle leaves out values ending in a newline, because python-jsonschema keeps Python's `$`.

## Applies when
Validating JSON Schema `pattern` keywords in Python, or comparing a hand-written schema checker against python-jsonschema.

## Evidence
> FAIL test_schema_checker_agrees_with_jsonschema: lint.py says invalid, jsonschema disagrees: {'type': 'lesson', 'description': 'Run tools through uv\n',

Re-checked 2026-12-10 with jsonschema 4.26.0: its `pattern` keyword runs `re.search(patrn, instance)`, and `'abc\n'` is valid against `^[^\n]+$`.

## Links
