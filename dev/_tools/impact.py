#!/usr/bin/env python3
"""List the documents that cite what this change edited. Exit 1 while one is not accounted for.

    python -I _tools/impact.py [--base REV] [--ack FILE]

Run from the workspace root, inside a git repository. The change is `git diff BASE` for the files
under the workspace (BASE defaults to HEAD, so: what is not committed yet), plus untracked files.
Only .md files count as edited documents.

What an edited document's change touches, its IDs:
- for a memory record (frontmatter with a type: line, outside a templates folder), its file name
  without .md: the slug is a record's only id (_meta/schema.md) and the record holds one fact. Any
  other document's name is not an ID, because a citation by file name does not say which part of it
  is meant;
- each ID whose definition the change touches. A pattern in the ```ids block under Citation IDs in
  _meta/schema.md matches the line that defines an ID, such as a table row or a heading; group 1,
  or else the whole match, is the ID. A changed line defines it, or sits in the heading section
  whose heading defines it. A line that only mentions an ID does not count as changing it.
  A pattern written `path: REGEX` matches the edited file's path instead (ADRs named 0021-*.md).

A citing document is a .md file git tracks or would track (untracked included, ignored left out) that
holds one of those IDs as a whole word. Left out: the edited document itself, any _index.md (built by
index.py), _meta/schema.md (its examples name IDs) and anything under an _archive/ folder (archived,
kept as it was).

A citing document is accounted for when this change also edits it, or when FILE holds a line
    - `path` - unaffected: {why}
for it (path from the workspace root). Floor: every citing document is accounted for; there is no
count or size threshold. Standard library only.
"""
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ACK = re.compile(r"^\s*-\s+`([^`]+)`\s+-\s+unaffected:\s*\S")
WORD = r"(?<![A-Za-z0-9_]){}(?![A-Za-z0-9_])"


def git(root, *args):
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def patterns(root):
    """(line regexes, path regexes) from the ```ids block under ## Citation IDs in _meta/schema.md."""
    f = root / "_meta/schema.md"
    if not f.is_file():
        return []
    text = f.read_text(encoding="utf-8-sig", errors="replace")
    part = text.split("## Citation IDs", 1)[-1] if "## Citation IDs" in text else ""
    m = re.search(r"```ids\n(.*?)```", part, re.S)
    lines = [l.strip() for l in m.group(1).splitlines()] if m else []
    out, paths = [], []
    for l in lines:
        if l and not l.startswith("#"):
            to, l = (paths, l[5:].strip()) if l.startswith("path:") else (out, l)
            try:
                to.append(re.compile(l))
            except re.error as e:
                sys.exit(f"_meta/schema.md, Citation IDs: {l!r} is not a regex ({e})")
    return out, paths


def text_at(ws, base, path):
    r = subprocess.run(["git", "show", f"{base}:./{path}"], cwd=ws, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.splitlines() if r.returncode == 0 else []


def edits(ws, base):
    """{path: (old lines, new lines, changed old numbers, changed new numbers)} per edited .md file.

    Paths are relative to the workspace (git diff --relative). A rename counts under both paths."""
    hunks, old, new = {}, None, None
    for line in git(ws, "diff", "--no-color", "--unified=0", "-M", "--relative", base, "--", ".").splitlines():
        if line.startswith("--- "):
            old = line[6:] if line.startswith("--- a/") else None
        elif line.startswith("+++ "):
            new = line[6:] if line.startswith("+++ b/") else None
            for p in {old, new} - {None}:
                hunks.setdefault(p, ([], []))
        elif line.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            a, b, c, d = int(m.group(1)), int(m.group(2) or 1), int(m.group(3)), int(m.group(4) or 1)
            if old:
                hunks[old][0].extend(range(a, a + b))
            if new:
                hunks[new][1].extend(range(c, c + d))
    out = {}
    for p, (gone, added) in hunks.items():
        if p.endswith(".md"):
            now = (ws / p).read_text(encoding="utf-8-sig", errors="replace").splitlines() if (ws / p).is_file() else []
            out[p] = (text_at(ws, base, p), now, gone, added)
    for p in git(ws, "ls-files", "--others", "--exclude-standard").splitlines():
        if p.endswith(".md") and p not in out:
            now = (ws / p).read_text(encoding="utf-8-sig", errors="replace").splitlines()
            out[p] = ([], now, [], list(range(1, len(now) + 1)))
    return out


def defined(lines, numbers, rx):
    """IDs whose definition line (a matching table row or heading) is changed, or whose heading
    section holds a changed line."""
    found = set()

    def match(line):
        for r in rx:
            m = r.search(line)
            if m:
                return m.group(1) if m.groups() else m.group(0)
        return None

    for n in numbers:
        if not 1 <= n <= len(lines):
            continue
        hit = match(lines[n - 1])
        if hit is None:
            for k in range(n - 1, -1, -1):
                if lines[k].startswith("#"):
                    hit = match(lines[k])
                    break
        if hit:
            found.add(hit)
    return found


def record(lines):
    """A memory record: frontmatter with a type: line. Its file holds one fact, so its slug is its id."""
    if not lines or lines[0].strip() != "---":
        return False
    for line in lines[1:]:
        if line.strip() == "---":
            return False
        if line.startswith("type:"):
            return True
    return False


def ids(edited, rx, by_path):
    found = {}
    for path, (old, now, gone, added) in edited.items():
        if (record(old) or record(now)) and not {"_templates", "templates"} & set(Path(path).parts):
            found.setdefault(Path(path).stem, set()).add(path)
        for r in by_path:
            m = r.search(path)
            if m:
                found.setdefault(m.group(1) if m.groups() else m.group(0), set()).add(path)
        for ident in defined(old, gone, rx) | defined(now, added, rx):
            found.setdefault(ident, set()).add(path)
    return found


def documents(ws):
    files = git(ws, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
    return [p for p in sorted(set(files)) if p.endswith(".md") and Path(p).name != "_index.md"
            and p != "_meta/schema.md" and "_archive" not in Path(p).parts and (ws / p).is_file()]


def acknowledged(root, ack):
    if not ack:
        return set()
    f = Path(ack) if Path(ack).is_absolute() else root / ack
    if not f.is_file():
        sys.exit(f"--ack {ack}: no such file")
    return {m.group(1) for l in f.read_text(encoding="utf-8-sig", errors="replace").splitlines() if (m := ACK.match(l))}


def main():
    args, base, ack = sys.argv[1:], "HEAD", None
    while args:
        flag = args.pop(0)
        if flag in ("--base", "--ack") and args:
            if flag == "--base":
                base = args.pop(0)
            else:
                ack = args.pop(0)
        else:
            sys.exit(__doc__)
    ws = Path.cwd().resolve()
    git(ws, "rev-parse", "--show-toplevel")  # exits when this is not a git repository
    edited = edits(ws, base)
    found = ids(edited, *patterns(ws))
    done = acknowledged(ws, ack)
    texts = {p: (ws / p).read_text(encoding="utf-8-sig", errors="replace") for p in documents(ws)}
    open_, ok = [], 0
    for ident, sources in sorted(found.items()):
        rx = re.compile(WORD.format(re.escape(ident)))
        for p, text in texts.items():
            if p in sources or not rx.search(text):
                continue
            if p in edited or p in done:
                ok += 1
            else:
                open_.append(f"{p}: cites {ident} (edited in {', '.join(sorted(sources))}); update it, or ack it as unaffected")
    for line in open_:
        print(line)
    print(f"{len(edited)} documents edited, {len(found)} ids, {ok} citing documents accounted for, {len(open_)} not")
    sys.exit(1 if open_ else 0)


if __name__ == "__main__":
    main()
