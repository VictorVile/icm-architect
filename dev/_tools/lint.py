#!/usr/bin/env python3
"""Check the memory form's records. Exit 1 if there is any problem.

    python -I _tools/lint.py [ROOT]

ROOT defaults to the workspace root (the folder that holds _tools/). Run it from there, inside the
write step's lock (_shared/memory-write.md). Three jobs, no others:

1. Words: each record's type: and status: words appear, in backticks, in _meta/schema.md.
2. Secrets: each record and preferences file git reports new or changed (untracked included), in
   the workspace and in {icmem}, is scanned with the patterns in SECRETS. A hit names the file, line
   and rule, never the text. Outside a git repository every one of them is scanned.
3. Pointers: a record in the workspace's shelves (not _archive/) whose src.files pointer
   path#symbol no longer resolves gets its status: line set to "status: stale" in place: the file
   must exist under ROOT and the symbol appear in it as a whole word. Marking is not a problem;
   rerun index.py so _index.md shows (stale).

Records are the notes in SHELVES under ROOT, and in {icmem}/lessons/ when _shared/install.md sets
{icmem}. Frontmatter is read by index.py's own reader (beside this script), so lint and _index.md
see the same words. Standard library only.
"""
import importlib.util
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

_spec = importlib.util.spec_from_file_location("index", Path(__file__).resolve().parent / "index.py")
INDEX = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(INDEX)

# Where records live: the "Lives at" column of _meta/schema.md, Record types.
SHELVES = ("decisions", "lessons", "map", "memory/01_promote/output")
INSTALL = re.compile(r"^\s*-\s+`\{icmem\}`:\s*`([^`]*)`")  # the answer line shape install.md gives
WORD = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"  # path#symbol: the symbol as a whole word

# Secret patterns. Each regex is copied unchanged from gitleaks' default config, MIT licence, rule id
# as named, https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/config/gitleaks.toml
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
    # A credential assigned to a name ending KEY or TOKEN, the shape a .env line has; a {placeholder},
    # <x> or $VAR value is not one, so "see .env: {NAME}" (_shared/memory-write.md, step 3) passes.
    "key-or-token-assignment": r"""\b[A-Z0-9_]*(?:KEY|TOKEN)\s*=\s*['"]?[^\s'"\x60{<$]""",
    **{f"{k} (gitleaks)": v for k, v in GITLEAKS.items()},
}


def read(path):
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        return f.read()


def rel(root, path):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def umbrella(root):
    """{icmem} from _shared/install.md, when it names a folder that exists."""
    f = root / "_shared/install.md"
    if not f.is_file():
        return None
    for line in read(f).splitlines():
        m = INSTALL.match(line)
        if m and "{" not in m.group(1):
            p = Path(m.group(1)).expanduser()
            return p if p.is_dir() else None
    return None


def records(folder):
    """Notes in a shelf, as index.py counts them, in every subfolder."""
    if not folder.is_dir():
        return []
    return sorted(f for f in folder.rglob("*.md") if f.is_file() and f.name.lower() not in INDEX.NOT_NOTES
                  and f.name != "check.md")


def changed(top):
    """Files git reports new or changed under top, or None when top is not in a git repository."""
    r = subprocess.run(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--", "."],
                       cwd=top, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        return None
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=top, capture_output=True, text=True)
    base, out, items, i = Path(root.stdout.strip()), set(), r.stdout.split("\0"), 0
    while i < len(items):
        entry = items[i]
        i += 1
        if len(entry) < 4:  # porcelain v1: two status letters, a space, then the path
            continue
        if entry[0] in "RC":
            i += 1  # the rename's source path follows
        out.add((base / entry[3:]).resolve())
    return out


def words(root, files):
    schema = root / "_meta/schema.md"
    if not schema.is_file():
        return ["_meta/schema.md: missing; the type and status words have no home"]
    known = read(schema)
    problems = []
    for f in files:
        front, _ = INDEX.split(read(f))
        for name in ("type", "status"):
            value = INDEX.field(front, name)
            if not value:
                problems.append(f"{rel(root, f)}: no {name}:")
            elif f"`{value}`" not in known:
                problems.append(f"{rel(root, f)}: {name} '{value}' is not in _meta/schema.md")
    return problems


def secrets(root, tops):
    rules = {k: re.compile(v) for k, v in SECRETS.items()}
    problems = []
    for top, files in tops:
        new = changed(top)
        for f in files:
            if new is not None and f.resolve() not in new:
                continue
            for n, line in enumerate(read(f).splitlines(), 1):
                for rule, rx in rules.items():
                    if rx.search(line):
                        problems.append(f"{rel(root, f)}:{n}: matches {rule}")
    return problems


def resolves(root, pointer):
    path, _, symbol = pointer.partition("#")
    target = root / path
    if not symbol:
        return target.exists()
    return target.is_file() and re.search(WORD.format(re.escape(symbol)), read(target)) is not None


def pointers(front):
    src = INDEX.field(front, "src")
    m = re.search(r"\bfiles:\s*\[([^\]]*)\]", src)
    return [p.strip().strip("\"'") for p in m.group(1).split(",") if p.strip()] if m else []


def mark_stale(root, files):
    marked = []
    for f in files:
        if "_archive" in f.relative_to(root).parts:
            continue
        text = read(f)
        front, _ = INDEX.split(text)
        if INDEX.field(front, "status") == "stale":
            continue
        broken = [p for p in pointers(front) if "{" not in p and not resolves(root, p)]
        if not broken:
            continue
        end = len(front) + 3
        new, n = re.subn(r"(?m)^status:[^\r\n]*", "status: stale", text[:end], count=1)
        if n:
            with open(f, "w", encoding="utf-8", newline="") as out:
                out.write(new + text[end:])
            marked.append(f"{rel(root, f)}: marked stale, {', '.join(broken)} no longer resolves")
    return marked


def main():
    args = sys.argv[1:]
    if len(args) > 1 or (args and args[0].startswith("-")):
        sys.exit(__doc__)
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    local = [f for shelf in SHELVES for f in records(root / shelf)]
    icmem = umbrella(root)
    shared = records(icmem / "lessons") if icmem else []
    problems = words(root, local + shared)
    scan = [(root, local + [p for p in [root / "_shared/preferences.md"] if p.is_file()])]
    if icmem:
        scan.append((icmem, shared + [p for p in [icmem / "preferences.md"] if p.is_file()]))
    problems += secrets(root, scan)
    marked = mark_stale(root, local)
    for line in problems + marked:
        print(line)
    print(f"{len(local) + len(shared)} records, {len(problems)} problems, {len(marked)} marked stale")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
