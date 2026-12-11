#!/usr/bin/env python3
"""Check the memory form's records. Exit 1 if there is any problem.

    python -I _tools/lint.py [ROOT]

ROOT defaults to the workspace root (the folder that holds _tools/). Run it from there, inside the
write step's lock (_shared/memory-write.md). Three jobs, no others:

1. Words: each record's type: is a word in the first column of the Record types table of
   _meta/schema.md, and its status: a word in the status: column of that type's row. A record is
   also a problem when it still holds template text (a {placeholder with spaces} in a heading, the
   body or the description, tags or src line) or a src that is not one {...} line.
2. Secrets: each record and preferences file git reports new or changed (untracked included), in
   the workspace and in {icmem}, is scanned with the patterns in SECRETS. A hit names the file, line
   and rule, never the text. Outside a git repository every one of them is scanned.
3. Pointers: a record in the workspace's shelves (not _archive/) whose src.files pointer
   path#symbol no longer resolves gets its status: line set to "status: stale" in place: the file
   must exist inside ROOT's git repository (inside ROOT when ROOT is not in one) and the symbol
   appear in it as a whole word. Marking is not a problem; rerun index.py so _index.md shows
   (stale). The rewrite changes that one line and keeps the file's own line endings and any UTF-8
   BOM. A record that is not UTF-8 is never rewritten: it is a problem instead.

Records are the .md notes in SHELVES under ROOT, subfolders included (index.py lists one folder at a
time), and in {icmem}/lessons/. {icmem} is the answer line of _shared/install.md; a relative value
is read from ROOT. A missing, unfilled or mistyped answer, or one that names no folder, is a
problem. A symlink in a shelf is never read or written: it is reported as a problem. Frontmatter is
read by index.py's own reader (beside this script), so lint and _index.md see the same words.
Standard library only.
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

sys.dont_write_bytecode = True  # no _tools/__pycache__/ left in the owner's workspace
_spec = importlib.util.spec_from_file_location("index", Path(__file__).resolve().parent / "index.py")
INDEX = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(INDEX)

# Where records live: the "Lives at" column of _meta/schema.md, Record types.
SHELVES = ("decisions", "lessons", "map", "memory/01_promote/output")
INSTALL = re.compile(r"^\s*-\s+`\{icmem\}`:\s*`([^`]*)`")  # the answer line shape install.md gives
PLACEHOLDER = re.compile(r"\{[^{}\n]*\s[^{}\n]*\}")  # template text: a {placeholder} with a space in it
SRC_PLACEHOLDER = re.compile(r"\{[^{}:\n]*\s[^{}:\n]*\}")  # the same inside src, whose own {at: ...} map has colons
WORD = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"  # path#symbol: the symbol as a whole word

# Secret patterns. Each regex is copied unchanged from gitleaks' default config, MIT licence, rule id
# as named, https://github.com/gitleaks/gitleaks/blob/5f6ec56cfa6f8c67648d863582c7ae2f206d5c1c/config/gitleaks.toml
# Its lengths are the rule's own. The list is a selection, not all of gitleaks: the providers whose keys
# an agent session is likely to hold (model APIs, code hosts, chat, cloud, package registries, file
# encryption). A key from a provider not listed here passes unless the assignment rule below sees it.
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
    # The fork's own rule, no outside source: a value assigned to an upper-case name ending KEY, TOKEN,
    # SECRET or PASSWORD, the shape a .env line has, when the value mixes letters and digits as
    # generated credentials do. A {placeholder}, <x> or $VAR value is not one, so "see .env: {NAME}"
    # (_shared/memory-write.md, step 3) passes, and so do PRIMARY_KEY = id and MAX_TOKEN=4096.
    # Known misses: a value of letters only or digits only, and a lower-case name (api_key=...).
    "key-or-token-assignment": r"""\b[A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)\s*=\s*['"]?"""
                               r"""(?=[^\s'"\x60{<$]*[0-9])(?=[^\s'"\x60{<$]*[A-Za-z])[^\s'"\x60{<$]""",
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
    """({icmem} from _shared/install.md, None) when it names a folder; else (None, the problem)."""
    f = root / "_shared/install.md"
    if not f.is_file():
        return None, "_shared/install.md: missing; {icmem}, the Umbrella folder, has no answer"
    for line in read(f).splitlines():
        m = INSTALL.match(line)
        if not m:
            continue
        if "{" in m.group(1) or not m.group(1).strip():
            return None, "_shared/install.md: the {icmem} answer is not filled in"
        p = Path(m.group(1)).expanduser()
        p = p if p.is_absolute() else (root / p).resolve()
        if not p.is_dir():
            return None, f"_shared/install.md: {{icmem}} is {m.group(1)}, which is not a folder"
        return p, None
    return None, "_shared/install.md: no {icmem} answer line in the shape - `{icmem}`: `folder`"


def records(folder, root, links):
    """Notes in a shelf and its subfolders; a symlink is added to links, never read."""
    if not folder.is_dir():
        return []
    found = []
    for f in sorted(folder.rglob("*.md")):
        if f.name.lower() in INDEX.NOT_NOTES or f.name == "check.md":
            continue
        if f.is_symlink() or any(p.is_symlink() for p in f.parents if folder in p.parents or p == folder):
            links.append(f"{rel(root, f)}: a symlink, not read or written; a record lives in its shelf")
        elif f.is_file():
            found.append(f)
    return found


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


def vocabulary(text):
    """{type: {status words}} from the Record types table of _meta/schema.md."""
    part = text.split("## Record types", 1)[-1].split("\n## ", 1)[0] if "## Record types" in text else ""
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in part.splitlines() if l.lstrip().startswith("|")]
    if len(rows) < 3 or "`status:`" not in rows[0]:
        return {}
    col = rows[0].index("`status:`")
    known = {}
    for cells in rows[2:]:
        name = re.fullmatch(r"`([^`]+)`", cells[0])
        if name and col < len(cells):
            known[name.group(1)] = set(re.findall(r"`([^`]+)`", cells[col]))
    return known


def leftovers(front, body):
    """Template text a record still holds, as (line text) found."""
    found = []
    for name in ("description", "tags"):
        found += PLACEHOLDER.findall(INDEX.field(front, name))
    found += SRC_PLACEHOLDER.findall(INDEX.field(front, "src"))
    fenced = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced:
            found += PLACEHOLDER.findall(re.sub(r"`[^`]*`", "", line))
    return found


def words(root, files):
    schema = root / "_meta/schema.md"
    if not schema.is_file():
        return ["_meta/schema.md: missing; the type and status words have no home"]
    known = vocabulary(read(schema))
    if not known:
        return ["_meta/schema.md: no Record types table with `type:` and `status:` columns"]
    problems = []
    for f in files:
        front, body = INDEX.split(read(f))
        kind, status = INDEX.field(front, "type"), INDEX.field(front, "status")
        if not kind:
            problems.append(f"{rel(root, f)}: no type:")
        elif kind not in known:
            problems.append(f"{rel(root, f)}: type '{kind}' is not in _meta/schema.md, Record types")
        if not status:
            problems.append(f"{rel(root, f)}: no status:")
        elif kind in known and status not in known[kind]:
            problems.append(f"{rel(root, f)}: status '{status}' is not in _meta/schema.md for type '{kind}'")
        src = re.search(r"(?m)^src:[ \t]*(.*)$", front)
        if src and not src.group(1).startswith("{"):
            problems.append(f"{rel(root, f)}: src is not one {{...}} line as the template writes it, so its pointers can't be read")
        left = leftovers(front, body)
        if left:
            problems.append(f"{rel(root, f)}: template text left in place: {left[0]}")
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


def repository(root):
    """The folder a pointer must stay inside: ROOT's git repository, or ROOT outside one."""
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root, capture_output=True, text=True)
    return Path(r.stdout.strip()).resolve() if r.returncode == 0 and r.stdout.strip() else root


def resolves(root, inside, pointer):
    path, _, symbol = pointer.partition("#")
    target = (root / path).resolve()
    if target != inside and inside not in target.parents:
        return False
    if not symbol:
        return target.exists()
    return target.is_file() and re.search(WORD.format(re.escape(symbol)), read(target)) is not None


def pointers(front):
    src = INDEX.field(front, "src")
    m = re.search(r"\bfiles:\s*\[([^\]]*)\]", src)
    return [p.strip().strip("\"'") for p in m.group(1).split(",") if p.strip()] if m else []


def mark_stale(root, files):
    marked, problems, inside = [], [], repository(root)
    for f in files:
        if "_archive" in f.relative_to(root).parts:
            continue
        text = read(f)
        front, _ = INDEX.split(text)
        if INDEX.field(front, "status") == "stale":
            continue
        broken = [p for p in pointers(front) if "{" not in p and not resolves(root, inside, p)]
        if not broken:
            continue
        data = f.read_bytes()
        bom = data.startswith(b"\xef\xbb\xbf")
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            problems.append(f"{rel(root, f)}: not UTF-8, so it can't be marked stale ({', '.join(broken)} "
                            "no longer resolves); save it as UTF-8")
            continue
        end = len(front) + 3
        new, n = re.subn(r"(?m)^status:[^\r\n]*", "status: stale", text[:end], count=1)
        if n:
            with open(f, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as out:
                out.write(new + text[end:])
            marked.append(f"{rel(root, f)}: marked stale, {', '.join(broken)} no longer resolves")
    return marked, problems


def main():
    args = sys.argv[1:]
    if len(args) > 1 or (args and args[0].startswith("-")):
        sys.exit(__doc__)
    root = Path(args[0]).resolve() if args else Path(__file__).resolve().parent.parent
    links = []
    local = [f for shelf in SHELVES for f in records(root / shelf, root, links)]
    icmem, missing = umbrella(root)
    shared = records(icmem / "lessons", root, links) if icmem else []
    problems = ([missing] if missing else []) + links + words(root, local + shared)
    scan = [(root, local + [p for p in [root / "_shared/preferences.md"] if p.is_file() and not p.is_symlink()])]
    if icmem:
        scan.append((icmem, shared + [p for p in [icmem / "preferences.md"] if p.is_file() and not p.is_symlink()]))
    problems += secrets(root, scan)
    marked, unwritten = mark_stale(root, local)
    problems += unwritten
    for line in problems + marked:
        print(line)
    print(f"{len(local) + len(shared)} records, {len(problems)} problems, {len(marked)} marked stale")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
