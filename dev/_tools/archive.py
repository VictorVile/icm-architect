#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Archive one record: set its status, move it to its folder's _archive/, rewrite the links to it.

Copy to _tools/ in a workspace that has the memory form and run from the workspace root:
    python -I _tools/archive.py RECORD          a reverted lesson: status reverted
    python -I _tools/archive.py RECORD --dead   a record emptied by a split or absorbed by a merge
RECORD is relative to the current folder or to the workspace root (the folder that holds _tools/).
Standard library only.

The status must be one of the archived statuses in _meta/types.yaml and allowed for the record's
type there. The record moves to _archive/ next to it by exclusive create: a file already there is
an error, and nothing changes. Inbound links are found by running links.py --graph (beside this
script) over the git repository that holds the record, plus the files in every _archive/ there,
which links.py skips. Each markdown link to the record is rewritten to the archived path, so it
keeps resolving; the record's own relative links, a link to itself included, are rewritten for
its new folder. A [[wikilink]] is left as it is: it resolves by file name, which the move keeps,
and links.py does not check it. A file that
links to the record in any other way, such as a backticked path in a contract's Inputs list
(links.py checks those, but its graph holds only markdown links), stops the run before anything
is written: a contract's Inputs are the owner's to change. The shelf's
_index.md is rebuilt with index.py, which skips _archive/.

It acts only inside the repository that holds the record: a link from another repository, such
as a project's {icmem} path to a global lesson, is not rewritten (lint.py checks those paths).
It does not commit: git status shows the move and the rewritten files, and the run that called
it commits them once (memory/01_write, its commit step).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ARCHIVE = "_archive"
LINK = re.compile(r"(\[[^\]]*\]\()(<[^>]+>|[^)\s]+)(\))")  # links.py's link pattern, with the parts kept
NOT_LOCAL = re.compile(r"^[a-z]+:")  # web links, mailto: and the like


def split(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[3:end], text[end + 4:]
    return "", text


def field(front, name):
    m = re.search(rf"^{name}:\s*(.+)$", front, re.M)
    if not m:
        return ""
    v = m.group(1).strip()
    if v[:1] not in "\"'":
        v = re.split(r"\s+#", v, maxsplit=1)[0]  # drop a YAML comment
    if len(v) > 1 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)  # YAML double quotes allow \u escapes
        except ValueError:
            return v[1:-1]
    return v[1:-1] if len(v) > 1 and v[0] == v[-1] == "'" else v


def read(path):
    return path.read_bytes().decode("utf-8")  # strict, and line endings kept as they are


def flow_list(text, pattern):
    m = re.search(pattern, text, re.M)
    return [v.strip().strip("\"'") for v in m.group(1).split(",")] if m else None


def allowed(root, kind, status):
    """None if types.yaml lets a record of this type be archived with this status, else why not."""
    f = root / "_meta/types.yaml"
    if not f.is_file():
        return "_meta/types.yaml is missing"
    text = read(f)
    archived = flow_list(text, r"^archived:\s*\[([^\]]*)\]")
    statuses = flow_list(text, rf"^\s+{re.escape(kind)}:\s*\{{.*?\bstatuses:\s*\[([^\]]*)\]")
    if archived is None or status not in archived:
        return f"{status} is not an archived status in _meta/types.yaml"
    if statuses is None:
        return f"type {kind!r} is not in _meta/types.yaml"
    if status not in statuses:
        return f"{status} is not a status of type {kind} in _meta/types.yaml"
    return None


def with_status(text, status):
    bom = 1 if text.startswith("﻿") else 0
    end = text.find("\n---", bom + 3)
    new, n = re.subn(r"(?m)^status:[^\r\n]*", f"status: {status}", text[bom:end], count=1)
    if end == -1 or not n:
        raise ValueError("no status: line in the frontmatter")
    return text[:bom] + new + text[end:]


def lines_outside_fences(text):
    """(line, outside a fence) for each line, line endings kept."""
    fence = None
    for line in text.splitlines(keepends=True):
        s = line.lstrip()
        if s.startswith("```") or s.startswith("~~~"):
            mark = s[:3]
            fence = None if fence == mark else (fence or mark)
            yield line, False
            continue
        yield line, fence is None


def relink(text, here, there, change):
    """text with each local markdown link, read from folder here, passed through change(target path)
    and written from folder there. Returns (new text, links changed)."""
    count = 0

    def one(m):
        nonlocal count
        raw = m.group(2)
        target = raw[1:-1] if raw.startswith("<") else raw
        if NOT_LOCAL.match(target) or target.startswith("#") or "{" in target:
            return m.group(0)  # web link, anchor, or a {placeholder}: links.py skips them too
        path, hash_, anchor = target.partition("#")
        new = change((here / urllib.parse.unquote(path)).resolve())
        if new is None:
            return m.group(0)
        count += 1
        out = Path(os.path.relpath(new, there)).as_posix() + hash_ + anchor
        return m.group(1) + (f"<{out}>" if raw.startswith("<") else out) + m.group(3)

    out = "".join(LINK.sub(one, line) if outside else line for line, outside in lines_outside_fences(text))
    return out, count


def inbound(repo, record):
    """Files in repo that link to record: links.py's graph, plus the files in every _archive/, which links.py skips."""
    fd, graph = tempfile.mkstemp(suffix=".jsonl")
    os.close(fd)
    try:
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parent / "links.py"),
                            str(repo), "--graph", graph], capture_output=True, text=True)
        lines = Path(graph).read_text(encoding="utf-8").splitlines()
        if not lines:
            raise OSError(f"links.py wrote no graph: {(r.stderr or r.stdout).strip()}")
        edges = [json.loads(l)["edge"] for l in lines if '"edge"' in l]
    finally:
        os.unlink(graph)
    found = {(repo / a).resolve() for a, b in edges if (repo / b).resolve() == record}
    for f in repo.rglob(f"{ARCHIVE}/*.md"):
        if f.is_file() and not any(p.startswith(".") for p in f.relative_to(repo).parts[:-1]):
            if relink(read(f), f.parent, f.parent, lambda p: p if p == record else None)[1]:
                found.add(f.resolve())
    return sorted(found)


SKIP = {"node_modules", "_archive", "_templates", "raw"}  # links.py's list
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
TICK = re.compile(r"`([^`\s]+)`")


def input_referrers(repo, record):
    """Files whose Inputs list names record as a backticked path, resolved as links.py resolves it:
    relative to the file, or to the root links.py ran on."""
    found = []
    for f in sorted(repo.rglob("*.md")):
        if any(p.startswith(".") or p in SKIP for p in f.relative_to(repo).parts[:-1]) or not f.is_file():
            continue
        in_inputs = False
        for line, outside in lines_outside_fences(f.read_text(encoding="utf-8", errors="replace")):
            h = HEADING.match(line.rstrip("\r\n"))
            if outside and h:
                in_inputs = h.group(2).strip().lower() == "inputs"
                continue
            if outside and in_inputs and re.match(r"\s*[-*]\s", line):
                for m in TICK.finditer(line):
                    if record in ((f.parent / m.group(1)).resolve(), (repo / m.group(1)).resolve()):
                        found.append(f)
                        break
    return found


def replace(path, text):
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as out:
            out.write(text)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def main():
    args = sys.argv[1:]
    status = "dead" if "--dead" in args else "reverted"
    args = [a for a in args if a != "--dead"]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    root = Path(__file__).resolve().parent.parent
    record = (Path(args[0]) if Path(args[0]).is_file() else root / args[0]).resolve()
    if not record.is_file() or record.suffix != ".md":
        print(f"{args[0]}: no such record")
        return 1
    if record.parent.name == ARCHIVE:
        print(f"{args[0]}: already in {ARCHIVE}/")
        return 1
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=record.parent, capture_output=True, text=True)
    if top.returncode:
        print(f"{args[0]}: not in a git repository ({top.stderr.strip()})")
        return 1
    repo = Path(top.stdout.strip()).resolve()
    name = record.relative_to(repo).as_posix()

    text = read(record)
    kind = field(split(text.lstrip("﻿"))[0], "type")
    why = allowed(root, kind, status)
    if why:
        print(f"{name}: {why}")
        return 1
    dest = record.parent / ARCHIVE / record.name
    if dest.exists():
        print(f"{name}: {dest.relative_to(repo).as_posix()} already exists; nothing changed")
        return 1
    try:
        moved = relink(with_status(text, status), record.parent, dest.parent, lambda p: dest if p == record else p)[0]
        index = (record.parent / "_index.md").resolve()
        listed = input_referrers(repo, record)
        if listed:
            for f in listed:
                print(f"{f.relative_to(repo).as_posix()}: lists {name} in its Inputs; that contract changes first; nothing changed")
            return 1
        edits = {}
        for f in inbound(repo, record):
            if f == index:
                continue  # generated: rebuilt below, never edited
            new, n = relink(read(f), f.parent, f.parent, lambda p: dest if p == record else None)
            if not n:
                print(f"{f.relative_to(repo).as_posix()}: links to {name} other than by a markdown link; nothing changed")
                return 1
            edits[f] = (new, n)
    except (OSError, ValueError) as e:
        print(f"{name}: {e}; nothing changed")
        return 1

    dest.parent.mkdir(exist_ok=True)
    try:
        fd = os.open(dest, os.O_CREAT | os.O_EXCL | os.O_WRONLY)  # exclusive create: never overwrites
    except FileExistsError:
        print(f"{name}: {dest.relative_to(repo).as_posix()} already exists; nothing changed")
        return 1
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as out:
        out.write(moved)
    record.unlink()
    print(f"archived {name} as {status}: {dest.relative_to(repo).as_posix()}")
    failed = 0
    for f, (new, n) in edits.items():
        try:
            replace(f, new)
            print(f"rewrote {n} link{'s' * (n != 1)} in {f.relative_to(repo).as_posix()}")
        except OSError as e:
            print(f"cannot write {f.relative_to(repo).as_posix()}: {e}; its link to {name} is broken")
            failed += 1
    if index.is_file():
        r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parent / "index.py"), str(record.parent)],
                           capture_output=True, text=True)
        print((r.stdout or r.stderr).strip())
        failed += 1 if r.returncode else 0
    print("not committed: the calling run commits the move and the rewritten files")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
