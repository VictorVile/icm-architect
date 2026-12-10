#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Check the memory form's records and rules. Exit 1 if there is any problem.

Copy to _tools/ in a workspace that has the memory form and run from the workspace root:
    python -I _tools/lint.py [ROOT]                       the record checks below
    python -I _tools/lint.py [ROOT] --secrets             pattern scan of changed and staged files
    python -I _tools/lint.py [ROOT] --mark-stale [--run ID]
    python -I _tools/lint.py [ROOT] --blocked STAGE
ROOT defaults to the folder that holds _tools/. Standard library only.

Rules come from _meta/types.yaml (types, folders, statuses, key, sections, archived, basis words,
link verbs) and _meta/record.schema.json (field shapes); this script holds none of them.
Records are the .md files in each types.yaml folder and its _archive/, the lesson drafts in
memory/01_write/output/global/, and {icmem}/lessons/ when _shared/install.md sets {icmem}.

The default run checks, per record: UTF-8 text; the frontmatter against the schema, a pattern
matching the whole value (a trailing newline does not pass "$"); type, status per type, basis and
key: required from types.yaml; archived statuses live in _archive/ and only they do; "# Title",
then the type's sections in order, ending "## Links"; each link line is
"- contradicts [T](path)" or "- related [T](path) - why", with no em dash and no link into a stage
folder NN_*/; a lowercase kebab file name ending .md; no {placeholder} of the type's template left
unfilled outside backticks; no title whose slug is another record's file name in the same shelf;
one decided or active record per key in a shelf; description, status and basis read the same
by index.py, which writes them into _index.md (a comment after a quoted value is where they
differ); an open record has basis "needs the speaker" and every stage in its blocks: exists; only
an open record has blocks:.
Across the workspace: every install answer in _shared/install.md is set; each {name}/ path, in
backticks or in a link, has an answer there and exists; _meta/keep-out.txt holds no template
{placeholder} line; each file in memory/signals/ has the signal shape (signal:, stage:, commit:,
event_at: as a date-time, and a "> " evidence line); no line of _shared/preferences.md is
identical to one of {icmem}/preferences.md; every AGENTS.md has 60 lines or fewer; every absolute
path is under 260 characters; each draft lesson's Evidence quote appears verbatim in a file in
memory/signals/; src.project appears only on a draft lesson or in {icmem}/lessons/. A
{B<n>: ...} placeholder left in a contract is printed as a warning: that line does not work
until it is filled.

Frontmatter and types.yaml are read by a small reader for a declared YAML subset: key: value
lines; quoted and plain scalars; flow [...] and {...}, nested, on one line; trailing # comments;
and, in types.yaml only, one indented mapping level. Anything else fails as "outside the
frontmatter subset", as does a plain scalar YAML 1.1 would read as a date, number or yes/no
(quote it). The schema check knows only the keywords record.schema.json uses; any other fails.

--secrets scans the files git reports changed (git status, untracked included) in the workspace
and in {icmem}, every .md file in memory/signals/ (which .gitignore keeps out of git), and the staged copy of each file whose staged text differs from the working copy.
It runs gitleaks with its default rules when gitleaks is on PATH; any non-zero exit, a leak or an
error, fails. Otherwise it uses the built-in list in SECRETS. A hit names the file, line and rule,
never the text. A scan that can't run fails.

--mark-stale writes "basis: stale" on each record (types.yaml folders, not _archive/) whose
src.files pointer path#symbol no longer resolves: the file must exist and the symbol appear in it
as a whole word. It then rebuilds the _index.md of each shelf it marked with index.py (beside this
script), so the stage that runs it reads "(status, stale)" there. A record already stale is a
warning. It holds the memory/01_write lock (.icmem-lock/ at ROOT) while it runs: with --run ID it
runs inside the 01_write run with that id and commits nothing; with no lock it takes the lock and
commits the changed basis: lines and the rebuilt _index.md files with a Sources: trailer; with the
lock held by another run it prints "skipped" and exits 0. A lock with no readable owner.json is
also "skipped", with a line saying it may be orphaned; a lock whose owner.json names a pid on this
host that is not running is orphaned: it prints that and exits 1, and the owner removes it. A record that can't be read or written
exits 1; a held file is reported, never retried.

--blocked STAGE prints "blocked on <path>" for each open record whose blocks: names STAGE, and
exits 1 if there is any.
"""
import datetime
import importlib.util
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

NOT_NOTES = {"_index.md", "index.md", "log.md", "context.md", "agents.md", "claude.md", "gemini.md"}
SKIP = {"node_modules", "_archive", "_templates", "raw", "_tools"}  # links.py's list, plus _tools/
LOCK = ".icmem-lock"
LIVE = {"decided", "active"}  # one record per key in these statuses (_meta/schema.md, Every record, item 2)
AGENTS_MAX = 60  # SKILL.md invariant 2: the entry file stays "Under ~60 lines"; read as 60 or fewer
MAX_PATH = 260  # Win32 MAX_PATH, which counts the terminating NUL, so a path stays under it:
# https://learn.microsoft.com/en-us/windows/win32/fileio/maximum-file-path-limitation
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_LINE = re.compile(r"^- (\S+) \[[^\]]+\]\(([^)]+)\)( - .+)?$")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
TICKS = re.compile(r"`([^`]+)`")
INSTALL = re.compile(r"^\s*-\s+`\{([A-Za-z0-9_-]+)\}`:\s*`([^`]*)`")
EM_DASH = "\u2014"
SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"

# Built-in secret patterns, used only when gitleaks is not on PATH.
# Each regex is copied unchanged from gitleaks' default config, MIT licence, rule id as named,
# https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/config/gitleaks.toml
# Its lengths are the rule's own. Rules whose regex Python can't compile unchanged are left out.
GITLEAKS = {
    "anthropic-api-key": r"""\b(sk-ant-api03-[a-zA-Z0-9_\-]{93}AA)(?:[\x60'"\s;]|\\[nr]|$)""",
    "anthropic-admin-api-key": r"""\b(sk-ant-admin01-[a-zA-Z0-9_\-]{93}AA)(?:[\x60'"\s;]|\\[nr]|$)""",
    "openai-api-key": r"""\b(sk-(?:proj|svcacct|admin)-(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})T3BlbkFJ(?:[A-Za-z0-9_-]{74}|[A-Za-z0-9_-]{58})\b|sk-[a-zA-Z0-9]{20}T3BlbkFJ[a-zA-Z0-9]{20})(?:[\x60'"\s;]|\\[nr]|$)""",
    "aws-access-token": r"""\b((?:A3T[A-Z0-9]|AKIA|ASIA|ABIA|ACCA)[A-Z2-7]{16})\b""",
    "github-pat": r"""ghp_[0-9a-zA-Z]{36}""",
    "github-fine-grained-pat": r"""github_pat_\w{82}""",
    "github-oauth": r"""gho_[0-9a-zA-Z]{36}""",
    "github-app-token": r"""(?:ghu|ghs)_[0-9a-zA-Z]{36}""",
    "github-refresh-token": r"""ghr_[0-9a-zA-Z]{36}""",
    "gitlab-pat": r"""glpat-[\w-]{20}""",
    "slack-bot-token": r"""xoxb-[0-9]{10,13}-[0-9]{10,13}[a-zA-Z0-9-]*""",
    "slack-user-token": r"""xox[pe](?:-[0-9]{10,13}){3}-[a-zA-Z0-9-]{28,34}""",
    "slack-webhook-url": r"""(?:https?://)?hooks.slack.com/(?:services|workflows|triggers)/[A-Za-z0-9+/]{43,56}""",
    "stripe-access-token": r"""\b((?:sk|rk)_(?:test|live|prod)_[a-zA-Z0-9]{10,99})(?:[\x60'"\s;]|\\[nr]|$)""",
    "npm-access-token": r"""(?i)\b(npm_[a-z0-9]{36})(?:[\x60'"\s;]|\\[nr]|$)""",
    "pypi-upload-token": r"""pypi-AgEIcHlwaS5vcmc[\w-]{50,1000}""",
    "huggingface-access-token": r"""\b(hf_(?i:[a-z]{34}))(?:[\x60'"\s;]|\\[nr]|$)""",
    "age-secret-key": r"""AGE-SECRET-KEY-1[QPZRY9X8GF2TVDW0S3JN54KHCE6MUA7L]{58}""",
    "digitalocean-pat": r"""\b(dop_v1_[a-f0-9]{64})(?:[\x60'"\s;]|\\[nr]|$)""",
    "shopify-access-token": r"""shpat_[a-fA-F0-9]{32}""",
}
SECRETS = {
    # RFC 7468 section 2: a PEM encapsulation boundary; the label ends in PRIVATE KEY. Written with
    # -{5} so this line does not match itself.
    "pem-private-key (RFC 7468)": r"-{5}BEGIN [ -~]*PRIVATE KEY-{5}",
    # A credential assigned to a name ending KEY or TOKEN, the shape a .env line has; a {placeholder}, <x> or $VAR value is not one.
    "key-or-token-assignment": r"""\b[A-Z0-9_]*(?:KEY|TOKEN)\s*=\s*['"]?[^\s'"\x60{<$]""",
    **{f"{k} (gitleaks)": v for k, v in GITLEAKS.items()},
}


class Outside(ValueError):
    """Text outside the declared YAML subset or the known JSON Schema keywords: fail closed."""


# ---------------------------------------------------------------- frontmatter (upstream helpers)

def split(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[3:end], text[end + 4:]
    return "", text


def index_field():
    """index.py's own reader for one frontmatter line, loaded from beside this script."""
    spec = importlib.util.spec_from_file_location("index_py", Path(__file__).resolve().with_name("index.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.field


INDEXED = ("description", "status", "basis")  # the fields index.py writes into an _index.md line


# ---------------------------------------------------------------- the YAML subset

# Plain scalars a YAML 1.1 reader turns into something other than a string: PyYAML's implicit
# resolver patterns (yaml/resolver.py, MIT), the reader the dev tests compare against.
YAML11 = re.compile(r"""^(?:yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF
    |[-+]?(?:[0-9][0-9_]*)\.[0-9_]*(?:[eE][-+][0-9]+)?|\.[0-9][0-9_]*(?:[eE][-+][0-9]+)?
    |[-+]?[0-9][0-9_]*(?::[0-5]?[0-9])+\.[0-9_]*|[-+]?\.(?:inf|Inf|INF)|\.(?:nan|NaN|NAN)
    |[-+]?0b[0-1_]+|[-+]?0[0-7_]+|[-+]?(?:0|[1-9][0-9_]*)|[-+]?0x[0-9a-fA-F_]+|[-+]?[1-9][0-9_]*(?::[0-5]?[0-9])+
    |<<|~|null|Null|NULL|=
    |[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]
    |[0-9][0-9][0-9][0-9]-[0-9][0-9]?-[0-9][0-9]?(?:[Tt]|[ \t]+)[0-9][0-9]?:[0-9][0-9]:[0-9][0-9](?:\.[0-9]*)?(?:[ \t]*(?:Z|[-+][0-9][0-9]?(?::[0-9][0-9])?))?)$""", re.X)
KNOWN_PLAIN = {"true": True, "false": False, "null": None, "~": None}
KEY_LINE = re.compile(r"([A-Za-z_][A-Za-z0-9_-]*):(?=\s|$)")
# YAML printable characters minus its other line breaks (NEL, LS, PS, a lone CR), so lines break where YAML breaks them
PRINTABLE = re.compile("[^\n\x20-\x7e\xa0-\u2027\u202a-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]|\r(?!\n)")
ESCAPES = {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}


def plain(text):
    if text in KNOWN_PLAIN:
        return KNOWN_PLAIN[text]
    if re.fullmatch(r"[-+]?(0|[1-9][0-9]*)", text):
        return int(text)
    if YAML11.match(text):
        raise Outside(f"plain {text!r} could be read as a date, number or yes/no: quote it")
    return text


def scalar_end(s, i, flow):
    j = i
    while j < len(s):
        c = s[j]
        if c == "#" and s[j - 1] == " ":
            break
        if c == ":" and (j + 1 == len(s) or s[j + 1] == " " or (flow and s[j + 1] in ",[]{}")):
            if not flow:
                raise Outside("': ' inside a plain value: quote it")
            break
        if flow and c in ",[]{}":
            break
        j += 1
    return j


def node(s, i, flow):
    """Read one value of line s from index i; return (value, index after it)."""
    c = s[i]
    if c == "[":
        out, i = [], skip(s, i + 1)
        if s[i:i + 1] == "]":
            return out, i + 1
        while True:
            v, i = node(s, i, True)
            out.append(v)
            i = skip(s, i)
            if s[i:i + 1] == ",":
                i = skip(s, i + 1)
                continue
            if s[i:i + 1] == "]":
                return out, i + 1
            raise Outside("unclosed [ or a key: value inside [...]")
    if c == "{":
        out, i = {}, skip(s, i + 1)
        if s[i:i + 1] == "}":
            return out, i + 1
        while True:
            if s[i:i + 1] in ("", ",", "}", "[", "{"):
                raise Outside("empty or unusual key in {...}")
            k, i = node(s, i, True)
            if not isinstance(k, str) or k in out:
                raise Outside(f"key {k!r} in {{...}} is not a new string")
            i = skip(s, i)
            v = None
            if s[i:i + 1] == ":":
                i = skip(s, i + 1)
                if s[i:i + 1] not in (",", "}"):
                    v, i = node(s, i, True)
                    i = skip(s, i)
            out[k] = v
            if s[i:i + 1] == ",":
                i = skip(s, i + 1)
                continue
            if s[i:i + 1] == "}":
                return out, i + 1
            raise Outside("unclosed {")
    if c == '"':
        out, j = [], i + 1
        while j < len(s) and s[j] != '"':
            if s[j] == "\\":
                e = s[j + 1:j + 2]
                # YAML's \u escape takes four hex digits; D800 to DFFF are UTF-16 surrogates, not characters
                if e == "u" and re.fullmatch(r"[0-9a-fA-F]{4}", s[j + 2:j + 6]):
                    code = int(s[j + 2:j + 6], 16)
                    if 0xD800 <= code <= 0xDFFF:
                        raise Outside("surrogate \\u escape")
                    out.append(chr(code))
                    j += 6
                    continue
                if e not in ESCAPES:
                    raise Outside(f"escape \\{e} in a double-quoted value")
                out.append(ESCAPES[e])
                j += 2
                continue
            out.append(s[j])
            j += 1
        if j >= len(s):
            raise Outside("double quote not closed on its line")
        return "".join(out), j + 1
    if c == "'":
        out, j = [], i + 1
        while True:
            k = s.find("'", j)
            if k == -1:
                raise Outside("single quote not closed on its line")
            out.append(s[j:k])
            if s[k + 1:k + 2] == "'":
                out.append("'")
                j = k + 2
                continue
            return "".join(out), k + 1
    if c in "&*!|>%@`?:#,]}" or (c == "-" and s[i + 1:i + 2] in ("", " ")):
        raise Outside(f"value starting with {c!r}")
    j = scalar_end(s, i, flow)
    text = s[i:j].rstrip(" ")
    if not text:
        raise Outside("empty plain value")
    return plain(text), i + len(text)


def skip(s, i):
    while i < len(s) and s[i] == " ":
        i += 1
    return i


def value(s, i):
    """The value after 'key:' at s[i:], or None if empty; nothing but a comment may follow."""
    i = skip(s, i)
    if i == len(s) or s[i] == "#":
        return None, True
    v, i = node(s, i, False)
    rest = s[i:]
    if rest.strip(" ") and not re.match(r"\s+#", rest):
        raise Outside(f"text after the value: {rest.strip()!r}")
    return v, False


def parse_yaml(text, nested=False):
    """Parse the declared subset into dicts, lists, str, int, bool and None; raise Outside."""
    try:
        return parse_lines(text, nested)
    except RecursionError:
        raise Outside("[...] or {...} nested deeper than this reader can follow") from None


def parse_lines(text, nested):
    bad = PRINTABLE.search(text.replace("\r\n", "\n"))
    if bad:
        raise Outside(f"character {bad.group()!r} (tabs and control characters are outside)")
    data, open_key, inner, indent = {}, None, None, None
    for n, line in enumerate(text.split("\n"), 1):
        line = line[:-1] if line.endswith("\r") else line
        s = line.lstrip(" ")
        if not s or s.startswith("#"):
            continue
        try:
            ind = len(line) - len(s)
            if ind:
                if not nested or (inner is None and open_key is None):
                    raise Outside("indented line")
                if inner is None:
                    inner = data[open_key] = {}
                indent = indent or ind
                if ind != indent:
                    raise Outside("a second indent level")
                target = inner
            else:
                if s.startswith(("---", "...")):
                    raise Outside("document marker")
                target, inner, open_key = data, None, None
            m = KEY_LINE.match(s)
            if not m or m.group(1).lower() in ("yes", "no", "on", "off", "true", "false", "null"):
                raise Outside("not a key: value line")
            k = m.group(1)
            if k in target:
                raise Outside(f"key {k} twice")
            target[k], empty = value(s, m.end())
            if empty and target is data:
                open_key = k
        except (Outside, IndexError) as e:
            raise Outside(f"line {n}: {e}") from None
    if not data:
        raise Outside("no key: value lines")
    return data


# ---------------------------------------------------------------- the JSON Schema subset

CHECKS = {"type", "enum", "const", "pattern", "required", "additionalProperties", "properties",
          "items", "allOf", "if", "then", "format"}
NOTES = {"$schema", "$id", "title", "description"}
TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


def schema_keywords(s, where="schema"):
    """Fail closed on any keyword, type or format this checker does not implement."""
    if not isinstance(s, dict):
        raise Outside(f"{where} is not an object")
    for k, v in s.items():
        if k not in CHECKS | NOTES:
            raise Outside(f"{where}: keyword {k} is not implemented")
        shape = dict if k == "properties" else list if k in ("allOf", "required", "enum") else None
        if shape and not isinstance(v, shape):
            raise Outside(f"{where}: {k} must be a JSON {'object' if shape is dict else 'array'}")
        if k == "pattern":
            try:
                re.compile(ecma(v))
            except (re.error, TypeError) as e:
                raise Outside(f"{where}: pattern {v!r} does not compile: {e}") from None
        if k == "properties":
            for p, sub in v.items():
                schema_keywords(sub, f"{where}.{p}")
        elif k in ("items", "if", "then") or (k == "additionalProperties" and not isinstance(v, bool)):
            schema_keywords(v, f"{where}/{k}")
        elif k == "allOf":
            for n, sub in enumerate(v):
                schema_keywords(sub, f"{where}/allOf/{n}")
        elif k == "type" and any(t not in TYPES and t not in ("integer", "number") for t in ([v] if isinstance(v, str) else v)):
            raise Outside(f"{where}: type {v} is not implemented")
        elif k == "format" and v not in ("date", "date-time"):
            raise Outside(f"{where}: format {v} is not implemented")


def is_type(x, t):
    if t == "integer":
        return isinstance(x, int) and not isinstance(x, bool)
    if t == "number":
        return isinstance(x, (int, float)) and not isinstance(x, bool)
    return isinstance(x, TYPES[t]) and (t == "boolean" or not isinstance(x, bool))


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return type(a) is type(b) and a == b
    return a == b


def date_ok(v, with_time):
    if not with_time:
        m = re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)
        text = v
    else:  # RFC 3339 section 5.6 date-time; second 60 is a leap second
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(\.\d+)?([Zz]|[+-]\d{2}:\d{2})", v)
        if m:
            sec = "59" if m.group(4) == "60" else m.group(4)
            text = f"{m.group(1)}T{m.group(2)}:{m.group(3)}:{sec}{m.group(6).upper().replace('Z', '+00:00')}"
    if not m:
        return False
    try:
        (datetime.datetime if with_time else datetime.date).fromisoformat(text)
        return True
    except ValueError:
        return False


def ecma(pattern):
    """A JSON Schema pattern for Python's re: ECMA-262's $ (no multiline flag) matches only at the
    very end, where Python's $ also matches before a final newline, so each $ becomes \\Z."""
    out, i, cls = [], 0, False
    while i < len(pattern):
        c = pattern[i]
        if c == "\\":
            out.append(pattern[i:i + 2])
            i += 2
            continue
        if c == "[" and not cls:
            cls = True
        elif c == "]" and cls:
            cls = False
        out.append(r"\Z" if c == "$" and not cls else c)
        i += 1
    return "".join(out)


def validate(x, s, at="frontmatter"):
    """Errors of instance x against schema s, as text lines."""
    errs = []
    if "type" in s:
        ts = [s["type"]] if isinstance(s["type"], str) else s["type"]
        if not any(is_type(x, t) for t in ts):
            return [f"{at}: {x!r} is not of type {s['type']}"]
    if "enum" in s and not any(same(x, e) for e in s["enum"]):
        errs.append(f"{at}: {x!r} is not one of {s['enum']}")
    if "const" in s and not same(x, s["const"]):
        errs.append(f"{at}: {x!r} is not {s['const']!r}")
    if isinstance(x, str):
        if "pattern" in s and not re.search(ecma(s["pattern"]), x):
            errs.append(f"{at}: {x!r} does not match {s['pattern']}")
        if "format" in s and not date_ok(x, s["format"] == "date-time"):
            errs.append(f"{at}: {x!r} is not a {s['format']}")
    if isinstance(x, dict):
        for r in s.get("required", []):
            if r not in x:
                errs.append(f"{at}: {r} is required")
        props = s.get("properties", {})
        for k, v in x.items():
            if k in props:
                errs += validate(v, props[k], f"{at}.{k}")
            elif s.get("additionalProperties") is False:
                errs.append(f"{at}: {k} is not an allowed field")
            elif isinstance(s.get("additionalProperties"), dict):
                errs += validate(v, s["additionalProperties"], f"{at}.{k}")
    if isinstance(x, list) and "items" in s:
        for n, v in enumerate(x):
            errs += validate(v, s["items"], f"{at}[{n}]")
    for sub in s.get("allOf", []):
        errs += validate(x, sub, at)
    if "if" in s and not validate(x, s["if"], at) and "then" in s:
        errs += validate(x, s["then"], at)
    return errs


# ---------------------------------------------------------------- the workspace

def read(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


def read_strict(path):
    """A record's text, CRLF read as LF; bytes that are not UTF-8 raise ValueError, so lint and --mark-stale agree."""
    return path.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def rel(root, path):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def rules(root):
    types = parse_yaml(read(root / "_meta/types.yaml"), nested=True)
    if not isinstance(types.get("types"), dict) or not types["types"]:
        raise Outside("_meta/types.yaml: types: must be a mapping of one or more types")
    for k in ("archived", "basis", "link_types"):
        if not (isinstance(types.get(k), list) and all(isinstance(v, str) for v in types[k])):
            raise Outside(f"_meta/types.yaml: {k}: must be a [...] list of words")
    schema = json.loads(read(root / "_meta/record.schema.json"))
    if not isinstance(schema, dict) or schema.get("$schema") != SCHEMA_URI:
        raise Outside(f"record.schema.json $schema is not {SCHEMA_URI}")
    schema_keywords(schema)
    for name, t in types["types"].items():
        if not (isinstance(t, dict) and isinstance(t.get("folder"), str)
                and isinstance(t.get("statuses"), list) and isinstance(t.get("sections"), list)
                and all(isinstance(v, str) for v in t["statuses"] + t["sections"])):
            raise Outside(f"_meta/types.yaml: type {name} needs folder, statuses and sections")
    return types, schema


def install_answers(root):
    """{name: value} from _shared/install.md, and the problems found reading it."""
    f = root / "_shared/install.md"
    if not f.is_file():
        return {}, ["_shared/install.md: missing; the {placeholder} answers have no home"]
    answers, problems = {}, []
    for line in read(f).splitlines():
        m = INSTALL.match(line)
        if m:
            v = m.group(2)
            if v == "~" or v.startswith("~/"):  # under the owner's home folder, which stays unwritten
                v = Path(v).expanduser().as_posix()
            answers[m.group(1)] = v
            if "{" in v:
                problems.append(f"_shared/install.md: {{{m.group(1)}}} is not set yet")
            elif not Path(v).is_absolute():
                problems.append(f"_shared/install.md: {{{m.group(1)}}} is neither an absolute path nor one starting ~/")
    return answers, problems


def umbrella(answers):
    v = answers.get("icmem", "")
    return Path(v) if v and "{" not in v and Path(v).is_absolute() and Path(v).is_dir() else None


def shelves(root, types, icmem):
    """(shelf folder, type that belongs there or None for any, archive folder) for every shelf."""
    out = []
    for name, t in types["types"].items():
        folder = str(t["folder"])
        dirs = sorted(d for d in root.glob(folder) if d.is_dir()) if "*" in folder else [root / folder]
        out += [(d, name) for d in dirs if d.is_dir()]
    g = root / "memory/01_write/output/global"
    if g.is_dir():
        out.append((g, "lesson"))
    if icmem and (icmem / "lessons").is_dir():
        out.append((icmem / "lessons", "lesson"))
    return out


def notes(folder):
    """The records in folder: every *.md in any letter case, so a misnamed .MD is checked too."""
    if not folder.is_dir():
        return []
    return sorted(f for f in folder.iterdir()
                  if f.suffix.lower() == ".md" and f.name.lower() not in NOT_NOTES
                  and not f.name.lower().endswith(".verdict.md"))


def load(path):
    text = read_strict(path)
    if not text.startswith(("---\n", "---\r\n")):
        raise Outside("no frontmatter (the file must start with a --- line)")
    front, body = split(text)
    return parse_yaml(front), body


def lines_outside_fences(text):
    fence = None
    for line in text.splitlines():
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            continue
        if fence is None:
            yield line


def section(body, name):
    out, inside = [], False
    for line in lines_outside_fences(body):
        if line.startswith("## "):
            inside = line[3:].strip() == name
            continue
        if inside:
            out.append(line)
    return out


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def stage_exists(root, stage):
    return (root / stage / "CONTEXT.md").is_file() or (root / "stages" / stage / "CONTEXT.md").is_file()


def text_of(fm, name):
    v = fm.get(name)
    return v if isinstance(v, str) else None


def stages_of(fm):
    v = fm.get("blocks")
    return [s for s in v if isinstance(s, str)] if isinstance(v, list) else []


def fill_ins(root, t):
    """The {placeholder} spans of the type's template in _templates/, which a record must replace."""
    f = root / "_templates" / str(t.get("template", ""))
    if not t.get("template") or not f.is_file():
        return set()
    return set(re.findall(r"\{[^{}\n]+\}", TICKS.sub("", read(f))))


def check_record(root, path, fm, body, types, schema, expected, archived):
    p = []
    p += validate(fm, schema)
    t = types["types"].get(text_of(fm, "type"))
    if t is None:
        return p + [f"type {fm.get('type')!r} is not in _meta/types.yaml"], ""
    text = TICKS.sub("", read(path))
    p += [f"template placeholder {x} is still there: fill it in or delete the line"
          for x in sorted(fill_ins(root, t)) if x in text]
    if expected and fm["type"] != expected:
        p.append(f"a {fm['type']} record in a {expected} shelf")
    if fm.get("status") not in t["statuses"]:
        p.append(f"status {fm.get('status')!r} is not one of {t['statuses']} for {fm['type']}")
    if fm.get("basis") not in types["basis"]:
        p.append(f"basis {fm.get('basis')!r} is not one of {types['basis']}")
    if t.get("key") == "required" and "key" not in fm:
        p.append(f"key: is required for {fm['type']}")
    if archived != (fm.get("status") in types["archived"]):
        p.append(f"only {types['archived']} records live in _archive/, and they always do")
    if not SLUG.match(path.stem) or path.suffix != ".md":
        p.append("the file name must be a lowercase kebab slug")
    if fm.get("status") == "open":
        if fm.get("basis") != "needs the speaker":
            p.append("an open record has basis: needs the speaker")
        for stage in stages_of(fm):
            if not stage_exists(root, stage):
                p.append(f"blocks: names {stage}, which has no CONTEXT.md")
    elif "blocks" in fm:
        p.append("only an open record has blocks:")
    lines = [l for l in lines_outside_fences(body)]
    first = next((l for l in lines if l.strip()), "")
    if not first.startswith("# "):
        p.append("the body must start with '# Title'")
    heads = [l[3:].strip() for l in lines if l.startswith("## ")]
    if heads != list(t["sections"]) + ["Links"]:
        p.append(f"sections {heads}, expected {list(t['sections']) + ['Links']}")
    for line in section(body, "Links"):
        if not line.strip():
            continue
        m = LINK_LINE.match(line)
        if EM_DASH in line:
            p.append(f"em dash in link line {line!r}: use ' - '")
        elif not m or m.group(1) not in types["link_types"]:
            p.append(f"link line {line!r}: '- <verb> [Title](path)', verb one of {types['link_types']}")
        elif m.group(1) == "related" and not m.group(3):
            p.append(f"link line {line!r}: related needs ' - why'")
        if m and any(re.match(r"^[0-9]{2}_", part) for part in m.group(2).split("/")):
            p.append(f"link line {line!r} points into a stage folder (NN_*/): use src.files")
    return p, (first[2:].strip() if first.startswith("# ") else "")


def lint(root):
    problems = []
    try:
        types, schema = rules(root)
    except (OSError, ValueError) as e:
        print(f"_meta: {e}")
        print("0 records checked, 1 problems")
        return 1
    answers, install_problems = install_answers(root)
    problems += install_problems
    icmem = umbrella(answers)
    if "icmem" in answers and not install_problems and icmem is None:
        problems.append(f"_shared/install.md: {{icmem}} {answers['icmem']} is not a folder")
    count, indexed = 0, index_field()
    for shelf, expected in shelves(root, types, icmem):
        stems, titles, keys = {}, {}, {}
        files = [(f, False) for f in notes(shelf)] + [(f, True) for f in notes(shelf / "_archive")]
        for f, archived in files:
            stems[f.stem] = f
        for f, archived in files:
            count += 1
            name = rel(root, f)
            try:
                fm, body = load(f)
            except UnicodeDecodeError as e:
                problems.append(f"{name}: not UTF-8 text: {e}")
                continue
            except (OSError, ValueError) as e:
                problems.append(f"{name}: outside the frontmatter subset: {e}")
                continue
            found, title = check_record(root, f, fm, body, types, schema, expected, archived)
            problems += [f"{name}: {x}" for x in found]
            front = split(read(f))[0]
            for k in INDEXED:
                if isinstance(fm.get(k), str) and indexed(front, k) != fm[k]:
                    problems.append(f"{name}: index.py reads {k} as {indexed(front, k)!r}, not {fm[k]!r}: "
                                    f"drop the comment after the quoted value")
            other = stems.get(slugify(title))
            if title and other and other != f:
                problems.append(f"{name}: its title's slug is the file name of {rel(root, other)}")
            if text_of(fm, "status") in LIVE and text_of(fm, "key") and not archived:
                if fm["key"] in keys:
                    problems.append(f"{name}: key {fm['key']} already has a {fm['status']} record, {keys[fm['key']]}")
                keys.setdefault(fm["key"], name)
            if shelf == root / "memory/01_write/output/global":
                problems += [f"{name}: {x}" for x in evidence(root, body)]
            elif isinstance(fm.get("src"), dict) and "project" in fm["src"] and not (icmem and shelf == icmem / "lessons"):
                problems.append(f"{name}: src.project is a global lesson's provenance: a record on a project shelf drops it")
    problems += placeholders(root, answers)
    problems += keep_out(root)
    problems += signal_shapes(root)
    problems += preferences(root, icmem)
    problems += sizes(root, icmem)
    for x in problems:
        print(x)
    for x in open_items(root):
        print(f"warning: {x}")
    print(f"{count} records checked, {len(problems)} problems")
    return 1 if problems else 0


def evidence(root, body):
    quotes = [l.lstrip(">").strip() for l in section(body, "Evidence") if l.startswith(">")]
    quotes = [q for q in quotes if q]
    if not quotes:
        return ["a draft lesson's Evidence holds no '>' quote"]
    signals = root / "memory/signals"
    texts = [read(f) for f in signals.rglob("*") if f.is_file() and "_archive" not in f.relative_to(signals).parts]
    return [f"Evidence quote not found verbatim in memory/signals/: {q!r}" for q in quotes
            if not any(q in t for t in texts)]


def walk(root):
    for dirpath, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in files:
            yield Path(dirpath) / name


def workspace_md(root):
    """The workspace's .md files outside dot-folders and SKIP, as links.py walks them."""
    for f in sorted(root.rglob("*.md")):
        if any(part.startswith(".") or part in SKIP for part in f.relative_to(root).parts[:-1]):
            continue
        if f.is_file():
            yield f


def placeholders(root, answers):
    names = {k: v for k, v in answers.items() if "{" not in v}
    out, use = [], re.compile(r"\{(" + "|".join(map(re.escape, names)) + r")\}[^\s`'\"()<>\]]*") if names else None
    for f in workspace_md(root):
        try:
            text = read(f)
        except OSError as e:
            out.append(f"{rel(root, f)}: cannot read: {e}")
            continue
        for line in lines_outside_fences(text):
            spans = [m.group(1) for m in TICKS.finditer(line)] + [m.group(1) for m in LINK.finditer(line)]
            for m in (re.match(r"\{([a-z][a-z0-9_-]*)\}/", span) for span in spans):
                if m and m.group(1) not in answers:
                    out.append(f"{rel(root, f)}: {{{m.group(1)}}}/ is a path, but _shared/install.md has no "
                               f"- `{{{m.group(1)}}}`: line to set it")
            for span in spans if use else []:
                for m in use.finditer(span):
                    token = m.group(0).rstrip(".,;:")
                    path = names[m.group(1)] + token[len(m.group(1)) + 2:]
                    if "{" in path:  # a fill-in such as {slug}: its folder must exist
                        path = path[:path.index("{")].rsplit("/", 1)[0] or "/"
                    if not Path(path).exists():
                        out.append(f"{rel(root, f)}: {token} resolves to {path}, which does not exist")
    return sorted(set(out))


def keep_out(root):
    f = root / "_meta/keep-out.txt"
    if not f.is_file():
        return ["_meta/keep-out.txt: missing; the install writes the owner's names, home-folder path and client names there"]
    return [f"_meta/keep-out.txt: the template line {l.strip()} is still there; the install replaces it "
            f"with the owner's names, home-folder path and client names" for l in read(f).splitlines()
            if re.fullmatch(r"\s*\{[^}]*\}\s*", l)]


SIGNAL_KEYS = ("signal", "stage", "commit", "event_at")


def signal_shapes(root):
    """Each signal file: its key lines, event_at a date-time, and one '> ' evidence line (_shared/memory-capture.md)."""
    out, folder = [], root / "memory/signals"
    if not folder.is_dir():
        return out
    for f in sorted(folder.iterdir()):
        if f.name.startswith(".") or not f.is_file():
            continue
        name = rel(root, f)
        try:
            text = read_strict(f)
        except (OSError, ValueError) as e:
            out.append(f"{name}: cannot read: {e}")
            continue
        for k in SIGNAL_KEYS:
            m = re.search(rf"^{k}:[ \t]*(\S.*)$", text, re.M)
            if not m:
                out.append(f"{name}: a signal needs a {k}: line")
            elif k == "event_at" and not date_ok(m.group(1).strip().strip('"'), True):
                out.append(f"{name}: event_at {m.group(1).strip()!r} is not a UTC date-time")
        if not re.search(r"^>[ \t]*\S", text, re.M):
            out.append(f"{name}: a signal needs the evidence, verbatim, on a '> ' line")
    return out


def open_items(root):
    """{B<n>: ...} placeholders the skill left for its maintainer to settle, outside backticks."""
    out = []
    for f in workspace_md(root):
        try:
            lines = read(f).splitlines()
        except OSError:
            continue  # placeholders() reports it
        for n, line in enumerate(lines, 1):
            for m in re.finditer(r"\{B\d+:[^}]*\}", TICKS.sub("", line)):
                out.append(f"{rel(root, f)}:{n}: unsettled placeholder {m.group(0)}; this line does not work as written until it is filled")
    return out


def preferences(root, icmem):
    mine, theirs = root / "_shared/preferences.md", icmem / "preferences.md" if icmem else None
    if not (mine.is_file() and theirs and theirs.is_file()):
        return []

    def items(f):  # one preference per list line (preferences.md template); a bare {placeholder} is not one
        lines = [re.sub(r"^[-*]\s+", "", l.strip()) for l in read(f).splitlines() if re.match(r"\s*[-*]\s", l)]
        return {l for l in lines if l and not re.fullmatch(r"\{[^}]*\}", l)}

    return [f"_shared/preferences.md: {l!r} is also in {{icmem}}/preferences.md; keep one home"
            for l in sorted(items(mine) & items(theirs))]


def sizes(root, icmem):
    out = []
    for top in [root] + ([icmem] if icmem else []):
        for f in walk(top):
            full = str(f.resolve())
            if len(full) >= MAX_PATH:
                out.append(f"{rel(root, f)}: absolute path is {len(full)} characters; Windows MAX_PATH is {MAX_PATH}")
            if f.name == "AGENTS.md":
                n = len(read(f).splitlines())
                if n > AGENTS_MAX:
                    out.append(f"{rel(root, f)}: {n} lines; an entry file routes only, in {AGENTS_MAX} or fewer (SKILL.md invariant 2)")
    return out


# ---------------------------------------------------------------- --blocked

def blocked(root, stage):
    try:
        types, _ = rules(root)
    except (OSError, ValueError) as e:
        print(f"_meta: {e}")
        return 1
    hits = []
    for shelf, _ in shelves(root, types, None):
        for f in notes(shelf):
            try:
                fm, _ = load(f)
            except (OSError, ValueError) as e:
                hits.append(f"cannot read {rel(root, f)}: {e}")
                continue
            if fm.get("status") == "open" and stage in stages_of(fm):
                hits.append(f"blocked on {rel(root, f)}")
    for h in hits:
        print(h)
    if not hits:
        print(f"ok: no open record blocks {stage}")
    return 1 if hits else 0


# ---------------------------------------------------------------- --secrets

def changed(root):
    """Files git reports changed or untracked under root: (path, None) for each working copy, and
    (path, bytes) for each staged copy whose bytes differ from the working copy."""
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True)
    if top.returncode:
        raise OSError(top.stderr.strip() or "not a git repository")
    top = Path(top.stdout.strip())
    st = subprocess.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", "."],
                        cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if st.returncode:
        raise OSError(st.stderr.strip())
    out, items = [], st.stdout.split("\0")
    i = 0
    while i < len(items):
        entry = items[i]
        i += 1
        if len(entry) < 4:  # porcelain v1: two status letters, a space, then the path
            continue
        if entry[0] in "RC":
            i += 1  # the rename's source path follows
        path = top / entry[3:]
        if path.is_file():
            out.append((path, None))
        if entry[0] in "AMRC":  # staged: the commit takes the staged copy, which may differ
            blob = subprocess.run(["git", "show", f":{entry[3:]}"], cwd=top, capture_output=True)
            if blob.returncode:
                raise OSError(blob.stderr.decode("utf-8", "replace").strip())
            if not path.is_file() or path.read_bytes() != blob.stdout:
                out.append((path, blob.stdout))
    return out


def as_text(data):
    """Text of a file's bytes, or None for a binary file. A UTF-16 byte-order mark is text."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    if b"\0" in data:
        return None
    return data.decode("utf-8", errors="replace")


def secrets(root):
    answers, _ = install_answers(root)
    problems, scanned = [], 0
    tops = [root]
    if "icmem" in answers:
        icmem = umbrella(answers)
        if icmem is None:
            problems.append("cannot scan {icmem}: _shared/install.md does not set it to a folder")
        else:
            tops.append(icmem)
    gitleaks = shutil.which("gitleaks")
    compiled = {k: re.compile(v) for k, v in SECRETS.items()}
    for top in tops:
        try:
            files = changed(top)
        except OSError as e:
            problems.append(f"cannot list changed files in {top.as_posix()}: {e}")
            continue
        if top == root and (root / "memory/signals").is_dir():  # git-ignored, so git status leaves them out
            listed = {f.resolve() for f, staged in files if staged is None}
            files += [(f, None) for f in sorted((root / "memory/signals").glob("*.md"))
                      if f.is_file() and f.resolve() not in listed]
        for f, staged in files:
            scanned += 1
            name = f.as_posix() + (" (staged)" if staged is not None else "")
            if gitleaks:
                with tempfile.TemporaryDirectory() as tmp:
                    target = f
                    if staged is not None:
                        target = Path(tmp) / f.name
                        target.write_bytes(staged)
                    r = subprocess.run([gitleaks, "dir", "--no-banner", "--redact", str(target)],
                                       capture_output=True, text=True, encoding="utf-8", errors="replace")
                if r.returncode:  # --redact keeps the secret out of gitleaks' own output
                    said = " | ".join((r.stdout + r.stderr).strip().splitlines())
                    problems.append(f"{name}: gitleaks exit {r.returncode}: {said}")
                continue
            text = as_text(f.read_bytes() if staged is None else staged)
            if text is None:
                continue  # binary
            for n, line in enumerate(text.splitlines(), 1):
                for rule, rx in compiled.items():
                    if rx.search(line):
                        problems.append(f"{name}:{n}: matches {rule}")
    for x in problems:
        print(x)
    print(f"{scanned} changed or staged files scanned with {'gitleaks' if gitleaks else 'the built-in list'}, {len(problems)} problems")
    return 1 if problems else 0


# ---------------------------------------------------------------- --mark-stale

def resolves(root, pointer):
    path, _, symbol = pointer.partition("#")
    target = root / path
    if not symbol:
        return target.exists()
    if not target.is_file():
        return False
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(symbol)}(?![A-Za-z0-9_])", read(target)) is not None


def with_stale(text):
    """text with the frontmatter's basis: line set to stale; every other byte kept."""
    bom = 1 if text.startswith("\ufeff") else 0
    end = text.find("\n---", bom + 3)
    if end == -1:
        raise Outside("no frontmatter")
    new, n = re.subn(r"(?m)^basis:[^\r\n]*", "basis: stale", text[bom:end], count=1)
    if not n:
        raise Outside("no basis: line")
    return text[:bom] + new + text[end:]


def replace(path, text):
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        os.replace(tmp, path)  # PermissionError: the file is held open; reported, not retried
    finally:
        if tmp.exists():
            tmp.unlink()


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")


def index_lines_ok(root, index, records):
    """True when _index.md differs from HEAD only in lines that link to the given record files."""
    head = git(root, "show", f"HEAD:./{index}")
    if head.returncode:
        return False
    names = {urllib.parse.quote(Path(r).name) for r in records}
    now = (root / index).read_text(encoding="utf-8").splitlines()
    for line in set(now) ^ set(head.stdout.splitlines()):
        m = re.search(r"\]\(([^)]+)\)", line)
        if not m or m.group(1) not in names:
            return False
    return True


def commit(root, paths, indexes):
    """Commit only the basis: lines and the index lines they change: a file with any other
    uncommitted edit is left for its writer."""
    ready = []
    for p in paths:
        head = git(root, "show", f"HEAD:./{p}")
        if head.returncode:
            print(f"not committed: {p} is not in HEAD yet; its writer commits it")
        elif with_stale(head.stdout) != (root / p).read_text(encoding="utf-8", errors="replace"):
            print(f"not committed: {p} has other uncommitted edits; its writer commits it")
        else:
            ready.append(p)
    for index, records in indexes.items():
        in_head = [r for r in records if r in ready or not git(root, "diff", "--quiet", "HEAD", "--", r).returncode]
        if git(root, "diff", "--quiet", "HEAD", "--", index).returncode == 0:
            continue  # already as committed
        if index_lines_ok(root, index, in_head):
            ready.append(index)
        else:
            print(f"not committed: {index} has other uncommitted lines; its writer commits it")
    if ready:
        msg = "Mark stale pointers (lint.py --mark-stale)\n\nSources: " + ", ".join(ready) + "\n"
        r = git(root, "commit", "--only", "-m", msg, "--", *ready)
        print(f"committed basis: stale and its index lines: {', '.join(ready)}" if r.returncode == 0
              else f"not committed: {(r.stderr or r.stdout).strip()}")


def alive(pid):
    """Whether a process with this id runs on this machine. os.kill(pid, 0) would end it on Windows."""
    if os.name == "nt":
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.OpenProcess.restype = ctypes.c_void_p
        k32.GetExitCodeProcess.argtypes = (ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong))
        k32.CloseHandle.argtypes = (ctypes.c_void_p,)
        handle = k32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return k32.GetLastError() == 5  # ERROR_ACCESS_DENIED: it exists, owned by another user
        code = ctypes.c_ulong()
        k32.GetExitCodeProcess(handle, ctypes.byref(code))
        k32.CloseHandle(handle)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def mark_stale(root, run):
    lock, took = root / LOCK, False
    try:
        os.mkdir(lock)
        took = True
    except FileExistsError:
        try:
            data = json.loads((lock / "owner.json").read_text(encoding="utf-8"))
            data = data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            data = {}
        if run is None or data.get("run") != run:
            if not data:
                print(f"skipped: {LOCK}/ has no readable owner.json. A memory/01_write run writes it just after "
                      f"taking the lock; if none is starting, the lock is orphaned: tell the owner, who removes "
                      f"{LOCK}/. Stale marking is off until then")
                return 0
            if data.get("host") == socket.gethostname() and isinstance(data.get("pid"), int) and not alive(data["pid"]):
                print(f"orphaned lock: {LOCK}/ names run {data.get('run')}, pid {data['pid']} on this host, which is "
                      f"not running. Tell the owner, who removes {LOCK}/; then run this step again")
                return 1
            print("skipped: memory/01_write holds the lock; it runs this check before it releases it")
            return 0
    if took and run is not None:
        lock.rmdir()
        print(f"no memory/01_write run holds the lock, so --run {run} has no run to join; "
              "a stage runs --mark-stale without --run")
        return 1
    try:
        if took:
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            (lock / "owner.json").write_text(json.dumps({"pid": os.getpid(), "host": socket.gethostname(),
                                                         "start": stamp, "run": f"{stamp}-lint"}), encoding="utf-8")
        return mark(root, commit_after=run is None)
    finally:
        if took:
            (lock / "owner.json").unlink(missing_ok=True)
            lock.rmdir()


def mark(root, commit_after):
    try:
        types, _ = rules(root)
    except (OSError, ValueError) as e:
        print(f"_meta: {e}")
        return 1
    failed, marked, indexes = 0, [], {}
    for shelf, _ in shelves(root, types, None):
        if shelf == root / "memory/01_write/output/global":
            continue  # drafts: their pointers are provenance into one project, not a reader's path
        stale_here, rebuild = [], False
        for f in notes(shelf):
            name = rel(root, f)
            try:
                fm, _ = load(f)
            except (OSError, ValueError) as e:
                print(f"cannot read {name}: {e}")
                failed += 1
                continue
            src = fm.get("src") if isinstance(fm.get("src"), dict) else {}
            files = src.get("files") or []
            if not (isinstance(files, list) and all(isinstance(p, str) for p in files)):
                print(f"cannot read {name}: src.files is not a [...] list of path#symbol pointers")
                failed += 1
                continue
            broken = [p for p in files if not resolves(root, p)]
            if not broken:
                continue
            if fm.get("basis") == "stale":
                print(f"warning: already stale: {name} ({', '.join(broken)})")
                stale_here.append(name)
                index = shelf / "_index.md"
                shown = f"]({urllib.parse.quote(f.name)})"
                rebuild |= not any(shown in l and ", stale)" in l for l in
                                   (index.read_text(encoding="utf-8").splitlines() if index.is_file() else []))
                continue
            try:
                with f.open(encoding="utf-8", newline="") as fh:  # newline="": CRLF stays CRLF
                    text = fh.read()
                replace(f, with_stale(text))
            except (OSError, ValueError) as e:
                print(f"cannot write {name}: {e}; not retried, the next run tries again")
                failed += 1
                continue
            marked.append(name)
            stale_here.append(name)
            rebuild = True
            print(f"marked stale: {name} ({', '.join(broken)})")
        if rebuild:
            if reindex(root, shelf):
                indexes[rel(root, shelf / "_index.md")] = stale_here
            else:
                failed += 1
    if (marked or indexes) and commit_after:
        commit(root, marked, indexes)
    print(f"{len(marked)} marked stale, {failed} could not be read or written")
    return 1 if failed else 0


def reindex(root, shelf):
    """Rebuild shelf/_index.md with index.py beside this script, so the stale line shows where it is read."""
    tool = Path(__file__).resolve().parent / "index.py"
    if not tool.is_file():
        print(f"cannot rebuild {rel(root, shelf)}/_index.md: no index.py beside lint.py")
        return False
    r = subprocess.run([sys.executable, "-I", str(tool), str(shelf)], cwd=root, capture_output=True, text=True)
    if r.returncode:
        print(f"cannot rebuild {rel(root, shelf)}/_index.md: {(r.stderr or r.stdout).strip()}")
        return False
    print(f"rebuilt {rel(root, shelf)}/_index.md")
    return True


def main():
    args = sys.argv[1:]
    mode, value_of = None, {}
    for flag in ("--secrets", "--mark-stale", "--blocked", "--run"):
        if flag in args:
            i = args.index(flag)
            if flag in ("--blocked", "--run"):
                if i + 1 >= len(args) or args[i + 1].startswith("-"):
                    sys.exit(__doc__)
                value_of[flag] = args[i + 1]
                del args[i:i + 2]
            else:
                del args[i]
            if flag != "--run":
                if mode:
                    sys.exit(__doc__)
                mode = flag
    if len(args) > 1 or (args and args[0].startswith("-")) or ("--run" in value_of and mode != "--mark-stale"):
        sys.exit(__doc__)
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    if mode == "--secrets":
        sys.exit(secrets(root))
    if mode == "--mark-stale":
        sys.exit(mark_stale(root, value_of.get("--run")))
    if mode == "--blocked":
        stage = Path(value_of["--blocked"].replace("\\", "/").rstrip("/")).name  # ./01_build/ and 01_build agree
        sys.exit(blocked(root, stage))
    sys.exit(lint(root))


if __name__ == "__main__":
    main()
