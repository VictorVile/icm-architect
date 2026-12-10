#!/usr/bin/env python3
"""Build a workspace with the memory form from this repository's templates, for the dev tests.

    python -I dev/_tools/tests/scaffold.py WS [--icmem DIR]

WS must not exist yet or be empty. DIR is the Umbrella; it defaults to WS-icmem next to WS. The
mapping from template to workspace file is the copy table in references/memory.md, its one home;
this script only reads it. A "merge" row needs the owner's files, so the scaffold writes a
minimal owner workspace first: AGENTS.md, CONTEXT.md and one stage, 01_build. Then it writes
the install's slice 1 answers: {icmem} in _shared/install.md and sample names in place of the
template lines of _meta/keep-out.txt; builds the _index.md files with _tools/index.py, and makes each
of WS and DIR a git repository with one commit. Dev-only: never shipped. Standard library only.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

FORK = Path(__file__).resolve().parents[3]
TEMPLATES = FORK / "assets/templates"
STAGE = "01_build"
GIT_ID = ["-c", "user.name=scaffold", "-c", "user.email=scaffold@example.invalid"]


def copy_table():
    """(template, destination, how) rows of the copy table in references/memory.md."""
    text = (FORK / "references/memory.md").read_text(encoding="utf-8")
    part = text.split("## Copy table", 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in part.splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[2] in ("copy", "append", "merge", "folder"):
            rows.append(tuple(cells))
    if not rows:
        sys.exit("references/memory.md has no copy table")
    return rows


def stage_contract(lines_md):
    """A minimal owner stage with memory-stage-lines.md applied the way its text says."""
    sections = dict(re.findall(r"^## (\w+)\n(.*?)(?=^## |\Z)", lines_md, re.S | re.M))
    inputs = [l for l in sections["Inputs"].splitlines() if l.startswith("- Reference")]
    first = next(l for l in sections["Process"].splitlines() if l.startswith("1. "))
    last = next(l for l in sections["Process"].splitlines() if "memory-capture.md" in l and l.startswith("- "))
    check = next(l for l in sections["Check"].splitlines() if l.startswith("1. "))
    outputs = [l for l in sections.get("Outputs", "").splitlines() if l.startswith("- ")]
    return "\n".join([
        f"# {STAGE} - build one thing", "", "One job: build the thing the run asks for.", "",
        "## Inputs", *inputs, "- Working (this run): `output/`", "",
        "## Process", first, "2. If a reference input is missing or empty, stop and say which.",
        "3. Build the thing into `output/`.", "4. " + last[2:], "",
        "## Outputs", "- the thing -> `output/`", *outputs, "",
        "## Check", check.replace("{NN}_{stage-name}", STAGE),
        "2. person: the owner reads `output/`.", "",
    ])


def main():
    args = sys.argv[1:]
    icmem = None
    if "--icmem" in args:
        i = args.index("--icmem")
        icmem = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    ws = Path(args[0]).resolve()
    icmem = icmem or ws.with_name(ws.name + "-icmem")
    for d in (ws, icmem):
        if d.exists() and any(d.iterdir()):
            sys.exit(f"{d} is not empty")
        d.mkdir(parents=True, exist_ok=True)

    (ws / "AGENTS.md").write_text("# Scaffold workspace\n\nA workspace the dev tests build.\n\n", encoding="utf-8")
    (ws / "CONTEXT.md").write_text("# Scaffold workspace\n\nOne stage, 01_build.\n\n", encoding="utf-8")
    (ws / STAGE / "output").mkdir(parents=True)

    for template, dest, how in copy_table():
        if dest.startswith("{icmem}/"):
            target = icmem / dest[len("{icmem}/"):]
        else:
            target = ws / dest
        if how == "folder":
            target.mkdir(parents=True, exist_ok=True)
            (target / ".gitkeep").touch()
            continue
        if template.startswith("scripts/"):
            target.mkdir(parents=True, exist_ok=True)
            for f in sorted(FORK.glob(template)):
                shutil.copyfile(f, target / f.name)
            continue
        text = (TEMPLATES / template).read_text(encoding="utf-8")
        if how == "copy":
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        elif template in ("memory-gitignore.txt", "memory-gitattributes.txt"):
            with target.open("a", encoding="utf-8") as out:  # made if missing
                out.write(text)
        elif template == "memory-entry-rows.md":
            rows = text[text.index("## Where things live"):]
            with target.open("a", encoding="utf-8") as out:
                out.write(rows)
        elif template == "memory-root-CONTEXT.md":
            with target.open("a", encoding="utf-8") as out:
                out.write(text)
        elif template == "memory-stage-lines.md":
            (ws / STAGE / "CONTEXT.md").write_text(stage_contract(text), encoding="utf-8")
        else:
            sys.exit(f"no merge rule for {template}")

    install = ws / "_shared/install.md"
    text = re.sub(r"^(- `\{icmem\}`: )`[^`]*`", lambda m: m.group(1) + f"`{icmem.as_posix()}`",
                  install.read_text(encoding="utf-8"), flags=re.M)
    install.write_text(text, encoding="utf-8")
    keep = ws / "_meta/keep-out.txt"
    lines = [l for l in keep.read_text(encoding="utf-8").splitlines() if not re.fullmatch(r"\{[^}]*\}", l.strip())]
    keep.write_text("\n".join(lines + ["Jane Example", "Example Client Ltd"]) + "\n", encoding="utf-8")
    py = [sys.executable, "-I", str(ws / "_tools/index.py")]
    subprocess.run(py + ["decisions", "lessons"], cwd=ws, check=True, capture_output=True)
    subprocess.run(py + [str(icmem / "lessons")], cwd=ws, check=True, capture_output=True)
    for d in (ws, icmem):
        subprocess.run(["git", "init", "-q"], cwd=d, check=True)
        subprocess.run(["git", "add", "-A"], cwd=d, check=True)
        subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", "scaffold"], cwd=d, check=True)
    print(f"scaffolded {ws.as_posix()} with the Umbrella at {icmem.as_posix()}")


if __name__ == "__main__":
    main()
