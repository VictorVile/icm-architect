"""Templates, records and scripts of the memory form must match its rules (icmem PLAN-V2, ADR 0022).

Roots: FORK is this repository. WS is $ICMEM_WS, or else a temp workspace that scaffold.py builds
from assets/templates/ by the copy table in references/memory.md, with sample records added. The
workspace tests also run on dev/ once dev/ has the revised shape (_shared/memory-write.md).

What is checked: each record template carries one status word from _meta/schema.md and none of the
removed fields; every stage ends its Process at _shared/memory-write.md and lists the memory Inputs;
memory/01_promote has one small-model Check that writes check.md and a runner line per harness;
the scaffold passes lint.py, links.py, quotes.py and index.py; lint.py's three jobs (words, secrets,
pointers) behave as its docstring says; scripts/index.py is upstream's byte for byte; the UPSTREAM.md
hash check fails for SKILL.md alone; dev/_tools/ holds current copies of scripts/; git archive
leaves dev/ out; shipped text has no em dash and no owner name.

    python -I dev/_tools/tests/test_templates.py        or        python -m pytest dev/_tools/tests -q

Dev-only (export-ignored, never shipped). Standard library only.
"""
import atexit
import hashlib
import importlib.util
import io
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

FORK = pathlib.Path(__file__).resolve().parents[3]
DEV = FORK / "dev"
TEMPLATES = FORK / "assets/templates"
SCAFFOLD = pathlib.Path(__file__).resolve().parent / "scaffold.py"
FORK_POINT = "8bc2f5610d3843b3ffa31a142effe6b6337fef3c"  # UPSTREAM.md, Fork point
AGENTS_MAX = 60  # SKILL.md invariant 2: the entry file stays "Under ~60 lines"; read as 60 or fewer
REMOVED_FIELDS = ("basis", "event_at", "disputed", "contradicts", "blocks",  # PLAN-V2 decisions 4, 7, 8
                  "key", "cites", "accessed", "Signal")  # icmem ADR 0022, follow-up decisions 2 to 4
GIT_ENV = {"GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
           "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid"}
NO_GITLEAKS = {"PATH": "/usr/bin:/bin"}

sys.dont_write_bytecode = True  # no __pycache__ next to scripts/lint.py
_spec = importlib.util.spec_from_file_location("lint", FORK / "scripts/lint.py")
LINT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LINT)


def skip(reason):
    try:
        import pytest
        pytest.skip(reason)
    except ImportError:
        pass

    class Skipped(Exception):
        pass
    raise Skipped(reason)


# ---------------------------------------------------------------- sample workspace

def record(fm, title, sections, links=()):
    body = "".join(f"## {name}\n{text}\n\n" for name, text in sections)
    return f"---\n{fm.strip()}\n---\n# {title}\n\n{body}## Links\n" + "".join(f"{l}\n" for l in links)


SAMPLES = {
    "decisions/fork-workspace-folder.md": record(
        'type: decision\ndescription: "Where the fork keeps its own workspace"\nstatus: open\n'
        'tags: [dev, workspace]\n'
        'src: {files: [_tools/index.py#main], at: "2026-12-10T00:00:00Z"}',
        "Fork workspace folder", [("Decision", "Should the workspace live in dev/?"), ("Context", "Method apart from instance."),
                                  ("Rejected", "- the root: mixes method and instance"), ("Consequences", "- 01_build waits")],
        ["- related [Integer cents for money](integer-cents-for-money.md) - same build"]),
    "decisions/integer-cents-for-money.md": record(
        'type: decision\ndescription: "Money is integer cents"\nstatus: verified\n'
        'tags: [money]\n'
        'src: {at: "2026-12-09T10:00:00Z", commit: abcdef1, files: ["_tools/index.py#main"]}',
        "Integer cents for money", [("Decision", "Store money as integer cents."), ("Context", "Floats lost cents."),
                                    ("Rejected", "- floats: rounding"), ("Consequences", "- every amount is an int")]),
    "lessons/run-python-through-uv.md": record(
        "type: lesson\ndescription: \"Run tools through uv\"\nstatus: \"speaker's account\"\n"
        'tags: [uv]\nsrc: {files: [_tools/index.py#main], at: "2026-12-10T00:00:00Z"}',
        "Run python through uv", [("Lesson", "Use uv."), ("Applies when", "Running a tool."), ("Evidence", "> use uv\n\nLearned from: the owner's correction")],
        ["- related [Prefer small commits]({icmem}/lessons/prefer-small-commits.md) - overridden in this project: a tool change is its own commit"]),
    "lessons/_archive/use-pip-directly.md": record(
        'type: lesson\ndescription: "Install with pip"\nstatus: "speaker\'s account"\n'
        'src: {files: [gone.py#nothing], at: "2026-12-08T00:00:00Z"}',
        "Use pip directly", [("Lesson", "Use pip."), ("Applies when", "Installing."), ("Evidence", "> pip")]),
    "map/objects/tools/index-script.md": "---\ntype: object\ncluster: tools\nuniverse: live\nstatus: stub\nentity: _tools/index.py\n---\n\n# Index script\n",
    "memory/01_promote/output/quote-paths-with-spaces.md": record(
        'type: lesson\ndescription: "Quote a path that holds a space"\nstatus: "speaker\'s account"\n'
        'src: {at: "2026-12-10T00:00:00Z", project: scaffold, commit: abcdef1}',
        "Quote paths with spaces", [("Lesson", "Quote paths."), ("Applies when", "A shell command names a path."),
                                    ("Evidence", "> quote any path that holds a space\n\nLearned from: the owner's correction")]),
    "{icmem}/lessons/prefer-small-commits.md": record(
        'type: lesson\ndescription: "Commit one change at a time"\nstatus: "speaker\'s account"\n'
        'src: {at: "2026-12-01T00:00:00Z", project: other, commit: "1234567"}',
        "Prefer small commits", [("Lesson", "One change per commit."), ("Applies when", "Committing."), ("Evidence", "> small commits")]),
    "_shared/preferences.md": "# Preferences\n\n- Answer in plain English.\n",
    "{icmem}/preferences.md": "# Preferences\n\n- Use metric units.\n",
}


def run(cmd, cwd, env=None, check=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env={**os.environ, **GIT_ENV, **(env or {})})
    if check and r.returncode:
        raise AssertionError(f"{cmd}: {r.stdout}{r.stderr}")
    return r


def tool(ws, name, *args, env=None):
    r = run([sys.executable, "-I", str(ws / "_tools" / name), *args], ws, env)
    return r.returncode, r.stdout + r.stderr


def lint(ws, *args, env=None):
    return tool(ws, "lint.py", *args, env=env)


def icmem_of(ws):
    text = (ws / "_shared/install.md").read_text(encoding="utf-8")
    return pathlib.Path(re.search(r"^- `\{icmem\}`: `([^`]+)`", text, re.M).group(1))


def write(ws, relpath, text):
    path = icmem_of(ws) / relpath[len("{icmem}/"):] if relpath.startswith("{icmem}/") else ws / relpath
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def commit_all(*dirs):
    for d in dirs:
        run(["git", "add", "-A"], d, check=True)
        run(["git", "commit", "-q", "--allow-empty", "-m", "samples"], d, check=True)


_BASE = []


def scaffold():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="icmem-test-"))
    atexit.register(shutil.rmtree, tmp, True)
    ws = tmp / "ws"
    run([sys.executable, "-I", str(SCAFFOLD), str(ws)], FORK, check=True)
    return ws


def base():
    """The scaffold plus SAMPLES, built once per test session."""
    if not _BASE:
        ws = scaffold()
        for relpath, text in SAMPLES.items():
            write(ws, relpath, text)
        run([sys.executable, "-I", str(ws / "_tools/index.py"), "decisions", "lessons"], ws, check=True)
        run([sys.executable, "-I", str(ws / "_tools/index.py"), str(icmem_of(ws) / "lessons")], ws, check=True)
        commit_all(ws, icmem_of(ws))
        _BASE.append(ws)
    return _BASE[0]


def fresh():
    """A copy of the sample workspace and its Umbrella that one test may change."""
    src = base()
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="icmem-case-"))
    atexit.register(shutil.rmtree, tmp, True)
    ws, um = tmp / "ws", tmp / "ws-icmem"
    shutil.copytree(src, ws)
    shutil.copytree(icmem_of(src), um)
    install = ws / "_shared/install.md"
    install.write_text(install.read_text(encoding="utf-8").replace(icmem_of(src).as_posix(), um.as_posix()), encoding="utf-8")
    commit_all(ws)
    return ws


def workspaces():
    roots = [pathlib.Path(os.environ["ICMEM_WS"]).resolve()] if os.environ.get("ICMEM_WS") else [base()]
    if (DEV / "_shared/memory-write.md").is_file():
        roots.append(DEV)
    return roots


def section(text, name):
    return text.split(f"## {name}\n", 1)[1].split("\n## ", 1)[0]


def front(text):
    return LINT.INDEX.split(text)[0]


# ---------------------------------------------------------------- templates

RECORD_TEMPLATES = ("decision.md", "lesson.md")  # the fork's own; map cards are upstream's object.md and process.md


def test_record_templates_use_schema_words():
    schema = (TEMPLATES / "memory-schema.md").read_text(encoding="utf-8")
    for name in RECORD_TEMPLATES:
        text = (TEMPLATES / name).read_text(encoding="utf-8")
        fm = front(text)
        for field in ("type", "status"):
            value = LINT.INDEX.field(fm, field)
            assert value and f"`{value}`" in schema, f"{name}: {field} {value!r} is not in memory-schema.md"
        assert f"`_templates/{name}`" in schema, f"{name}: memory-schema.md names its template"
        for gone in REMOVED_FIELDS:
            assert not re.search(rf"\b{gone}\b", text), f"{name}: {gone} was removed (PLAN-V2)"
        body = text[len(fm) + 7:].strip("\n").splitlines()
        assert body[0].startswith("# ") and body[-2] == "## Links", f"{name}: '# Title' first, '## Links' last"
        src = LINT.INDEX.field(fm, "src")
        assert src.startswith("{") and not re.search(r"\bby:", src), f"{name}: src has no by (ADR 0022, follow-up 4)"
    lesson = (TEMPLATES / "lesson.md").read_text(encoding="utf-8")
    assert "\nLearned from: " in section(lesson, "Evidence"), "the evidence names what it was learned from (follow-up 3)"


def test_schema_fields_are_the_ones_read():
    """ADR 0022 follow-ups 2 and 4: no key (the slug is the id), src is at, commit, files, project, url."""
    schema = (TEMPLATES / "memory-schema.md").read_text(encoding="utf-8")
    fields = section(schema, "Fields")
    names = re.findall(r"^- `(\w+)`", fields, re.M)
    assert names == ["type", "description", "tags", "src"], names  # `type`, `status` share one line
    src = next(l for l in fields.splitlines() if l.startswith("- `src`"))
    for kept in ("`at`", "`commit`", "`files`", "`project`", "`url`"):
        assert kept in src, f"src keeps {kept}"
    for gone in ("`by`", "`cites`", "accessed", "internal"):
        assert gone not in src, f"src drops {gone}"
    rules = section(schema, "Rules")
    assert "the slug is a record's only id" in rules
    override = next(l for l in rules.splitlines() if "overrides a global one" in l)
    assert "`## Links`" in override and "({icmem}/lessons/{slug}.md)" in override, override
    lines = (TEMPLATES / "memory-stage-lines.md").read_text(encoding="utf-8")
    assert "same key" not in lines and "links one as overridden" in lines


def test_schema_names_icm_status_words():
    schema = (TEMPLATES / "memory-schema.md").read_text(encoding="utf-8")
    claim = (TEMPLATES / "claim.md").read_text(encoding="utf-8")
    for word in ("verified", "speaker's account", "not checked"):
        assert f"**{word}**" in claim and f"`{word}`" in schema, f"{word}: claim.md's word, named in the schema"
    assert "`stale` is allowed" in (FORK / "references/system-map.md").read_text(encoding="utf-8")
    assert "`stale`" in schema and "`open`" in schema
    assert "`assets/templates/claim.md`" in schema, "the schema points at the claim template, never copies it"


def test_archive_is_proposed_first():
    """A1.19 and SKILL.md Restructure step 5: a move to _archive/ waits for the owner's go."""
    rules = section((TEMPLATES / "memory-schema.md").read_text(encoding="utf-8"), "Rules")
    line = next(l for l in rules.splitlines() if "_archive/" in l)
    assert "proposes the move" in line and "after the owner's go" in line and "steps 4 and 5" in line, line


def test_removed_pieces_are_gone():
    for name in ("memory-01_write-CONTEXT.md", "memory-capture.md", "proposals.md", "record.schema.json", "types.yaml"):
        assert not (TEMPLATES / name).exists(), f"assets/templates/{name} was removed (PLAN-V2 section 3)"
    assert not (FORK / "scripts/archive.py").exists(), "archive.py was removed (decision 6)"
    shipped = [p for p in added_files() if "dev" not in p.relative_to(FORK).parts[:1]]
    for p, text in text_files(shipped):
        for gone in ("01_write", "signals/", "owner.json", "proposals.md", "types.yaml", "record.schema.json",
                     "archive.py", "--mark-stale", "--blocked", "Check parts"):
            assert gone not in text or p.name == "UPSTREAM.md", f"{p.relative_to(FORK)} still names {gone}"


def test_write_step():
    text = (TEMPLATES / "memory-write.md").read_text(encoding="utf-8")
    steps = [l for l in section(text, "Process").splitlines() if l[:1].isdigit()]
    assert len(steps) == 6, "PLAN-V2 section 4 has six steps"
    assert "`mkdir .icmem-lock`" in steps[0] and "never removed by you" in steps[0], "lock taken first; an old lock is reported"
    assert "Then remove the lock." in steps[-1], "the lock is removed at the end, after the Check"
    assert "`rg -l" in steps[2] and "Never copy" in steps[2]
    assert "`../memory/01_promote/output/{slug}.md`" in steps[3]
    assert "propose it in the session" in steps[4] and "wait for the owner's go" in steps[4]
    check = section(text, "Check")
    for cmd in ("python -I _tools/lint.py", "python -I _tools/quotes.py", "python -I _tools/links.py",
                "python -I _tools/index.py decisions lessons"):
        assert f"`{cmd}`" in check, f"{cmd}: the write step's Check (keep-out by quotes.py, ADR 0015 item 2)"
    assert check.startswith("script"), "the write step is checked by scripts"
    # ADR 0012 as amended by 0022: the bank check reads sibling worktrees, read-only, labelled and ranked below
    for words in ("`git worktree list --porcelain`", "read-only", "`[{branch}, unmerged]`", "never written to"):
        assert words in steps[2], f"bank check: {words}"
    # every home a fact may already have, as the old 01_write searched
    for home in ("ADRs", "every stage's `references/`", "this folder"):
        assert home in steps[2], f"bank check searches {home}"
    # ADR 0014's split, stated once, in step 5; step 2 points at it
    assert "verbatim words" in steps[4] and "a script is itself the rule" in steps[4] and "propose it in the session" in steps[4]
    step2 = section(text, "Process").split("\n2. ", 1)[1].split("\n3. ", 1)[0]
    assert step2.count("(step 5)") == 2 and "`{icmem}/preferences.md`" in steps[4]
    shipped = [p for p in added_files() if "dev" not in p.relative_to(FORK).parts[:1]]
    homes = [p.name for p, t in text_files(shipped) if "script is itself the rule" in t]
    assert homes == ["memory-write.md"], f"the split has one home: {homes}"
    assert "commit in `{icmem}`" in steps[5], "a preference written in the Umbrella is committed there"
    assert "If you stop without a pass, remove the lock" in steps[5]


def test_write_check_catches_keep_out_words():
    """ADR 0015 item 2: the owner's name, home path and client names never reach a record."""
    ws = fresh()
    check = section((ws / "_shared/memory-write.md").read_text(encoding="utf-8"), "Check")
    cmds = [c.split() for c in re.findall(r"`(python -I _tools/[^`]+)`", check)]
    write(ws, "lessons/client-call.md", SAMPLES["lessons/run-python-through-uv.md"].replace("Use uv.", "Use uv, as Example Client Ltd asked."))
    codes = [run([sys.executable, *c[1:]], ws).returncode for c in cmds]
    assert any(codes), f"a keep-out phrase in a new lesson passes the write step's Check: {cmds}"


def test_promote_step():
    text = (TEMPLATES / "memory-01_promote-CONTEXT.md").read_text(encoding="utf-8")
    heads = [l[3:] for l in text.splitlines() if l.startswith("## ")]
    assert heads == ["Inputs", "Process", "Outputs", "Check"], heads
    check = section(text, "Check")
    assert check.startswith("small model:"), "one check, a small model (A1.6)"
    assert "`output/check.md`" in check and "`pass`" in check and "`fail: {the first floor that does not hold}`" in check
    assert "reads only the draft, `references/promotion-floors.md` and `{icmem}/lessons/_index.md`" in check
    runners = [l for l in check.splitlines() if l.startswith("- ") and ("claude -p" in l or "codex exec" in l)]
    assert len(runners) == 2 and all(l.endswith("{B2: permission flags}") for l in runners), runners
    assert "reads the draft and writes `output/check.md`, nothing else" in check, "B2 narrowed"
    floors = (TEMPLATES / "promotion-floors.md").read_text(encoding="utf-8")
    assert "`status: not checked`" in floors and "signal" not in floors.lower()
    assert "by the `Learned from:` line under its quote" in floors, "floor 3 reads the lesson's Learned from line"
    assert "`key`" not in floors, "floor 1 judges no key field (follow-up 2)"
    process = section(text, "Process")
    steps = re.split(r"\n(?=\d+\. )", process.strip())
    # nothing leaves the workspace before its keep-out and secrets scripts pass, under the write lock
    guard = next(i for i, st in enumerate(steps) if "`python -I _tools/quotes.py`" in st)
    move = next(i for i, st in enumerate(steps) if "`{icmem}/lessons/{slug}.md`" in st)
    assert guard < move and "`python -I _tools/lint.py`" in steps[guard] and "lock" in steps[guard], steps[guard]
    # floor 4, same as a global lesson: the draft goes, the global lesson stays the one home
    same = [st for st in steps if "same as" in st]
    assert same and "Delete the draft" in same[0] and "never kept" in same[0], same
    assert "`same as {icmem}/lessons/{slug}.md`" in check, "the Check names the global lesson a floor 4 fail repeats"
    # after the move: scripts again, then commits that keep the verdict, then the lock goes
    tail = "\n".join(steps[move:])
    assert "`python -I _tools/links.py`" in tail and "quoting the line 1 kept above" in tail, tail
    assert "Commit in `{icmem}`" in tail and "in the workspace" in tail and "Remove the lock" in tail, tail
    # check.md goes before the commits, so its deletion is committed and nothing is left behind
    commit_step = next(st for st in steps if "Commit in `{icmem}`" in st)
    assert commit_step.index("delete `output/check.md`") < commit_step.index("Commit in `{icmem}`"), commit_step
    assert "Then delete" not in commit_step and "the removal of `output/check.md`" in commit_step, commit_step


def test_root_context_declares_the_breaks():
    """SKILL.md: a broken invariant is written in the nearest CONTEXT.md (ADR 0022, follow-ups 1 and 6)."""
    text = (TEMPLATES / "memory-root-CONTEXT.md").read_text(encoding="utf-8")
    breaks = section(text, "Memory: breaks from ICM")
    prefs = next(l for l in breaks.splitlines() if l.startswith("- Preferences grow"))
    assert "`assets/templates/questionnaire.md`" in prefs and "`_core/CONVENTIONS.md`" in prefs, prefs
    assert "verbatim words" in prefs and "Nothing inferred" in prefs and "`{icmem}/preferences.md`" in prefs, prefs
    quoted = re.search(r'"([^"]+)"', prefs).group(1)
    assert quoted in (FORK / "assets/templates/questionnaire.md").read_text(encoding="utf-8"), "the quote is verbatim"
    holder = next(l for l in breaks.splitlines() if l.startswith("- `{icmem}` stays a placeholder"))
    assert "`_core/placeholder-syntax.md`" in holder and "invariant 8" in holder and "`_shared/install.md`" in holder, holder
    assert "a link beats a copy" in (FORK / "SKILL.md").read_text(encoding="utf-8")


def test_gitattributes_leave_line_endings_alone():
    """ADR 0022, follow-up 5: no eol rule; lint.py keeps each file's own endings."""
    text = (TEMPLATES / "memory-gitattributes.txt").read_text(encoding="utf-8")
    assert "eol=" not in text and "text" not in re.sub(r"(?m)^#.*$", "", text).split(), text
    rules = [l for l in text.splitlines() if l and not l.startswith("#")]
    assert rules == ["decisions/_index.md merge=union", "lessons/_index.md merge=union", "map/**/_index.md merge=union"], rules
    assert (DEV / ".gitattributes").read_bytes() == (TEMPLATES / "memory-gitattributes.txt").read_bytes()


def stage_dirs(root):
    return sorted(p.parent for p in list(root.glob("[0-9][0-9]_*/CONTEXT.md")) + list(root.glob("stages/[0-9][0-9]_*/CONTEXT.md")))


def test_stage_contracts_wire_memory():
    for root in workspaces():
        stages = stage_dirs(root)
        assert stages, f"{root}: no stage"
        for st in stages:
            text = (st / "CONTEXT.md").read_text(encoding="utf-8")
            heads = [l[3:].strip() for l in text.splitlines() if l.startswith("## ")]
            assert heads == ["Inputs", "Process", "Outputs", "Check"], f"{st.name}: sections {heads}"
            inputs = section(text, "Inputs")
            up = "../../" if st.parent.name == "stages" else "../"
            for idx in (f"`{up}_shared/install.md`", f"`{up}decisions/_index.md`", f"`{up}lessons/_index.md`",
                        "`{icmem}/lessons/_index.md`", "`{icmem}/preferences.md`", f"`{up}_shared/preferences.md`"):
                assert idx in inputs, f"{st.name}: Inputs must list {idx}"
            steps = [l for l in section(text, "Process").splitlines() if l[:1].isdigit()]
            assert steps and f"`{up}_shared/memory-write.md`" in steps[-1], f"{st.name}: the write step is the last Process step"


def test_workspace_shape():
    for root in workspaces():
        assert sorted(p.name for p in (root / "memory").iterdir() if p.is_dir()) == ["01_promote"]
        assert (root / "memory/01_promote/references/promotion-floors.md").is_file()
        assert (root / "_shared/memory-write.md").is_file() and (root / "_meta/schema.md").is_file()
        for gone in ("_meta/types.yaml", "_meta/record.schema.json", "proposals.md", "memory/signals", "_tools/archive.py"):
            assert not (root / gone).exists(), f"{root}: {gone} was removed"


def test_agents_md_routes_only():
    for root in workspaces():
        for p in list(root.rglob("AGENTS.md")) + list(icmem_of(root).rglob("AGENTS.md")):
            assert len(p.read_text(encoding="utf-8").splitlines()) <= AGENTS_MAX, f"{p} passes ICM's ~60-line entry limit (A1.2)"


def added_files():
    """Files the fork added: tracked or new, minus the upstream files in UPSTREAM.md's hash block."""
    upstream = set(re.findall(r"^[0-9a-f]{64}  (.+)$", (FORK / "UPSTREAM.md").read_text(encoding="utf-8"), re.M))
    listed = run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], FORK, check=True).stdout.splitlines()
    return [FORK / f for f in listed if f not in upstream and (FORK / f).is_file()]


def text_files(paths):
    for p in paths:
        data = p.read_bytes()
        if b"\0" not in data:
            yield p, data.decode("utf-8", errors="replace")


def upstream_hashes():
    return set(re.findall(r"^([0-9a-f]{64})  ", (FORK / "UPSTREAM.md").read_text(encoding="utf-8"), re.M))


def test_no_em_dashes():
    # Upstream text copied unedited into a workspace (its hash is in UPSTREAM.md) is upstream's
    roots, upstream = workspaces(), upstream_hashes()
    files = [p for p in set(added_files()) | {p for r in roots for p in r.rglob("*") if p.is_file() and ".git" not in p.parts}
             if hashlib.sha256(p.read_bytes()).hexdigest() not in upstream]
    bad = [str(p) for p, text in text_files(files) if "\u2014" in text]
    assert not bad, f"ICM B2.18 forbids em dashes: {bad}"


def test_no_owner_name_in_shipped_files():
    shipped = [p for p in added_files() if "dev" not in p.relative_to(FORK).parts[:1]]
    bad = [str(p) for p, text in text_files(shipped) if re.search(r"\bSy\b", text)]
    assert not bad, f"shipped text names the owner by role: {bad}"


# ---------------------------------------------------------------- the scaffold

def test_scaffold_passes_the_tools():
    ws = scaffold()
    for name, args in (("lint.py", ()), ("links.py", ()), ("quotes.py", ()), ("index.py", ("decisions", "lessons"))):
        code, out = tool(ws, name, *args)
        assert code == 0, f"{name}: {out}"


def test_sample_workspace_passes():
    ws = base()
    code, out = lint(ws)
    assert code == 0 and "0 problems, 0 marked stale" in out, out
    code, out = tool(ws, "links.py")
    assert code == 0, out
    assert "(open)" in (ws / "decisions/_index.md").read_text(encoding="utf-8"), "an open question shows as (open) (decision 8)"


# ---------------------------------------------------------------- lint.py, job 1: words

def test_words_fail_when_not_in_schema():
    ws = fresh()
    path = ws / "lessons/run-python-through-uv.md"
    path.write_text(path.read_text(encoding="utf-8").replace("status: \"speaker's account\"", "status: active"), encoding="utf-8")
    write(ws, "decisions/no-type.md", "---\ndescription: x\nstatus: open\n---\n# No type\n")
    write(ws, "{icmem}/lessons/bad-type.md", "---\ntype: rule\nstatus: verified\n---\n# Bad type\n")
    code, out = lint(ws)
    assert code == 1, out
    assert "lessons/run-python-through-uv.md: status 'active' is not in _meta/schema.md" in out, out
    assert "decisions/no-type.md: no type:" in out, out
    assert "bad-type.md: type 'rule' is not in _meta/schema.md" in out, out


def test_words_need_the_schema():
    ws = fresh()
    (ws / "_meta/schema.md").unlink()
    code, out = lint(ws)
    assert code == 1 and "_meta/schema.md: missing" in out, out


def test_words_by_type_from_the_schema_lists():
    """A word that is backticked somewhere in the schema is not enough: type against the types, status against its type."""
    for fm, expect in (("type: lesson\nstatus: lesson", "status 'lesson' is not in _meta/schema.md for type 'lesson'"),
                       ("type: verified\nstatus: verified", "type 'verified' is not in _meta/schema.md"),
                       ("type: lesson\nstatus: key", "status 'key' is not in _meta/schema.md for type 'lesson'"),
                       ("type: _tools/lint.py\nstatus: verified", "type '_tools/lint.py' is not in _meta/schema.md"),
                       ("type: lesson\nstatus: open", "status 'open' is not in _meta/schema.md for type 'lesson'")):
        ws = fresh()
        write(ws, "lessons/odd-words.md", f"---\n{fm}\n---\n# Odd words\n")
        code, out = lint(ws)
        assert code == 1 and expect in out, f"{fm!r}: {out}"


def test_system_map_cards_pass_as_upstream_writes_them():
    """map/ nests the System map form: its own templates' words pass, copied unchanged."""
    ws = fresh()
    assert not (TEMPLATES / "map-object.md").exists(), "map cards use upstream object.md"
    for name, dest in (("object.md", "map/objects/core/thing.md"), ("process.md", "map/processes/run.md")):
        assert (ws / "_templates" / name).read_bytes() == (TEMPLATES / name).read_bytes(), f"_templates/{name} is upstream's"
        stub = front((TEMPLATES / name).read_text(encoding="utf-8"))  # a stub card is frontmatter only (system-map.md, slice 1)
        write(ws, dest, f"---{stub}\n---\n")
    code, out = lint(ws)
    assert code == 0, out


def test_template_text_left_in_a_record_fails():
    ws = fresh()
    write(ws, "decisions/unfilled.md", (TEMPLATES / "decision.md").read_text(encoding="utf-8"))
    code, out = lint(ws)
    assert code == 1 and "decisions/unfilled.md" in out and "template text" in out, out


def test_block_yaml_src_is_reported():
    ws = fresh()
    write(ws, "lessons/block-src.md", "---\ntype: lesson\nstatus: verified\nsrc:\n  files:\n    - nope.md#x\n---\n# Block src\n")
    code, out = lint(ws)
    assert code == 1 and "lessons/block-src.md: src" in out, out


# ---------------------------------------------------------------- lint.py: the Umbrella and the workspace edge

def test_icmem_answer_must_name_a_folder():
    lines = {"missing line": lambda t: re.sub(r"(?m)^- `\{icmem\}`.*\n", "", t),
             "unfilled": lambda t: re.sub(r"(?m)^(- `\{icmem\}`: )`[^`]*`", r"\1`{the Umbrella folder}`", t),
             "no backticks": lambda t: re.sub(r"(?m)^(- `\{icmem\}`: )`([^`]*)`", r"\1\2", t),
             "mistyped": lambda t: t.replace("- `{icmem}`:", "- `{icmen}`:"),
             "no folder": lambda t: re.sub(r"(?m)^(- `\{icmem\}`: `)([^`]*)`", r"\1\2-gone`", t)}
    for name, edit in lines.items():
        ws = fresh()
        install = ws / "_shared/install.md"
        install.write_text(edit(install.read_text(encoding="utf-8")), encoding="utf-8")
        code, out = lint(ws)
        assert code == 1 and "_shared/install.md" in out and "{icmem}" in out, f"{name}: {out}"
    ws = fresh()
    (ws / "_shared/install.md").unlink()
    code, out = lint(ws)
    assert code == 1 and "_shared/install.md: missing" in out, out


def test_icmem_answer_relative_to_the_workspace_root():
    ws = fresh()
    install = ws / "_shared/install.md"
    install.write_text(install.read_text(encoding="utf-8").replace(icmem_of(ws).as_posix(), "../ws-icmem"), encoding="utf-8")
    (ws.parent / "ws-icmem/lessons/bad-type.md").write_text("---\ntype: rule\nstatus: verified\n---\n# Bad type\n", encoding="utf-8")
    r = run([sys.executable, "-I", str(ws / "_tools/lint.py")], ws.parent.parent)
    assert r.returncode == 1 and "bad-type.md: type 'rule'" in r.stdout, f"read from the root, not the cwd: {r.stdout}{r.stderr}"


def test_symlinked_record_is_skipped_and_reported():
    ws = fresh()
    outside = ws.parent / "elsewhere.md"
    original = SAMPLES["decisions/integer-cents-for-money.md"].replace("_tools/index.py#main", "gone.py#x")
    outside.write_text(original, encoding="utf-8")
    (ws / "decisions/linked.md").symlink_to(outside)
    code, out = lint(ws)
    assert code == 1 and "decisions/linked.md" in out and "symlink" in out, out
    assert outside.read_text(encoding="utf-8") == original, "lint never writes through a symlink"


def test_pointer_outside_the_repository_does_not_resolve():
    ws = fresh()
    (ws.parent / "outside.py").write_text("def main(): pass\n", encoding="utf-8")
    for pointer in ("../outside.py#main", "/etc/hostname"):
        path = ws / "decisions/integer-cents-for-money.md"
        path.write_text(SAMPLES["decisions/integer-cents-for-money.md"].replace("_tools/index.py#main", pointer), encoding="utf-8")
        code, out = lint(ws)
        assert "integer-cents-for-money.md: marked stale" in out, f"{pointer}: {out}"


def test_non_utf8_record_is_not_rewritten():
    ws = fresh()
    path = ws / "decisions/integer-cents-for-money.md"
    data = SAMPLES["decisions/integer-cents-for-money.md"].replace("_tools/index.py#main", "gone.py#x").replace(
        "Floats lost cents.", "Floats lost cents at the caf\xe9.").encode("latin-1")
    path.write_bytes(data)
    code, out = lint(ws)
    assert code == 1 and "integer-cents-for-money.md" in out and "UTF-8" in out, out
    assert path.read_bytes() == data, "a file lint cannot decode is left byte for byte"


def test_lint_leaves_no_bytecode():
    ws = fresh()
    shutil.rmtree(ws / "_tools/__pycache__", ignore_errors=True)
    lint(ws)
    assert not (ws / "_tools/__pycache__").exists(), "lint.py writes no __pycache__ into the owner's workspace"


def test_assignment_rule_needs_a_secret_shaped_value():
    rx = re.compile(LINT.SECRETS["key-or-token-assignment"])
    for quiet in ("PRIMARY_KEY = id", "SORT_KEY=name", "MAX_TOKEN=4096", "KEY={name}", "API_KEY=$API_KEY"):
        assert not rx.search(quiet), quiet
    for loud in ("OPENAI_API_" + "KEY=" + "abc123", "DB_PASS" + "WORD=" + "hunter2", "CLIENT_SEC" + "RET='s3cr3t'"):
        assert rx.search(loud), loud


# ---------------------------------------------------------------- lint.py, job 2: secrets

def secret_samples():
    """Made at run time, so no key-shaped text is stored in this file."""
    a36 = "a1B2" * 9
    return {
        "github-pat": "token " + "ghp" + "_" + a36,
        "aws-access-token": "id " + "AK" + "IA" + "ABCDEFGHIJKLMNOP",
        "anthropic-api-key": "k=" + "sk-ant-" + "api03-" + "x" * 93 + "AA ",
        "pem-private-key": "-" * 5 + "BEGIN RSA " + "PRIVATE KEY" + "-" * 5,
        "key-or-token-assignment": "OPENAI_API_" + "KEY=" + "abc123",
        "slack-bot-token": "xo" + "xb-" + "1" * 12 + "-" + "2" * 12 + "-abc",
    }


def test_secrets_in_new_or_changed_records():
    for rule, text in secret_samples().items():
        ws = fresh()
        path = ws / "lessons/run-python-through-uv.md"
        path.write_text(path.read_text(encoding="utf-8").replace("Use uv.", f"Use uv.\n{text}"), encoding="utf-8")
        code, out = lint(ws)
        assert code == 1 and rule in out and "run-python-through-uv.md:" in out, f"{rule}: {out}"
        assert text.strip() not in out, f"{rule}: the scan prints the secret"
    ws = fresh()
    write(ws, "decisions/env-pointer.md", SAMPLES["decisions/integer-cents-for-money.md"].replace(
        "Floats lost cents.", "Floats lost cents. see .env: OPENAI_API_KEY\nKEY={name}"))
    code, out = lint(ws)
    assert code == 0, out
    write(ws, "{icmem}/preferences.md", "- " + secret_samples()["github-pat"] + "\n")
    code, out = lint(ws)
    assert code == 1 and "preferences.md:1: matches github-pat" in out, out


def test_secrets_skip_committed_records():
    ws = fresh()
    path = ws / "lessons/run-python-through-uv.md"
    path.write_text(path.read_text(encoding="utf-8").replace("Use uv.", "Use uv.\n" + secret_samples()["github-pat"]), encoding="utf-8")
    code, out = lint(ws)
    assert code == 1, out
    commit_all(ws)
    code, out = lint(ws)
    assert code == 0, f"a committed record is not new or changed: {out}"
    shutil.rmtree(ws / ".git")
    code, out = lint(ws)
    assert code == 1 and "matches github-pat" in out, f"outside git, every record is scanned: {out}"


def test_secret_patterns_quiet_on_this_repository():
    rx = {k: re.compile(v) for k, v in LINT.SECRETS.items()}
    hits = [f"{p}:{n}: {k}" for p, text in text_files([FORK / f for f in run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"], FORK, check=True).stdout.splitlines() if (FORK / f).is_file()])
        for n, line in enumerate(text.splitlines(), 1) for k, r in rx.items() if r.search(line)]
    assert not hits, hits


# ---------------------------------------------------------------- lint.py, job 3: pointers

def test_broken_pointer_marks_stale():
    ws = fresh()
    path = ws / "decisions/integer-cents-for-money.md"
    path.write_text(path.read_text(encoding="utf-8").replace("_tools/index.py#main", "_tools/index.py#no_such_symbol"), encoding="utf-8")
    code, out = lint(ws)
    assert code == 0 and "decisions/integer-cents-for-money.md: marked stale" in out and "1 marked stale" in out, out
    assert "\nstatus: stale\n" in path.read_text(encoding="utf-8")
    run([sys.executable, "-I", str(ws / "_tools/index.py"), "decisions"], ws, check=True)
    assert "(stale)" in (ws / "decisions/_index.md").read_text(encoding="utf-8"), "upstream index.py shows (stale) (decision 4)"
    code, out = lint(ws)
    assert code == 0 and "0 marked stale" in out, f"an already stale record is left alone: {out}"


def test_pointer_rules():
    ws = fresh()
    path = ws / "lessons/run-python-through-uv.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("_tools/index.py#main", "_tools/missing.py"), encoding="utf-8")
    code, out = lint(ws)
    assert code == 0 and "lessons/run-python-through-uv.md: marked stale" in out, out
    assert "_archive" not in out, "an archived record is never marked"
    ws = fresh()
    path = ws / "lessons/run-python-through-uv.md"
    path.write_text(text.replace("_tools/index.py#main", "_tools/index.py#mai"), encoding="utf-8")
    code, out = lint(ws)
    assert "marked stale" in out.split("records")[0], f"the symbol must appear as a whole word: {out}"


def test_mark_stale_keeps_line_endings_and_bom():
    """ADR 0022, follow-up 5: with no eol rule in .gitattributes, the rewrite keeps each file's own bytes."""
    text = SAMPLES["lessons/run-python-through-uv.md"].replace("_tools/index.py#main", "_tools/missing.py")
    status = "status: \"speaker's account\""
    cases = {"LF": text.encode("utf-8"), "CRLF": text.replace("\n", "\r\n").encode("utf-8"),
             "CRLF with BOM": b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8"),
             "LF with BOM": b"\xef\xbb\xbf" + text.encode("utf-8"),
             "mixed": text.replace("\n", "\r\n", 3).encode("utf-8")}
    for name, data in cases.items():
        assert status.encode() in data
        ws = fresh()
        path = ws / "lessons/run-python-through-uv.md"
        path.write_bytes(data)
        code, out = lint(ws)
        assert code == 0 and "lessons/run-python-through-uv.md: marked stale" in out, f"{name}: {out}"
        assert path.read_bytes() == data.replace(status.encode(), b"status: stale", 1), f"{name}: only the status line changes"


# ---------------------------------------------------------------- impact.py

def impact_repo(ids=("^\\|\\s*(D\\d+)\\b", "path: adr/(\\d{4})-")):
    """A git repository with the schema template, its Citation IDs filled, and committed documents."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="icmem-impact-"))
    atexit.register(shutil.rmtree, tmp, True)
    schema = (TEMPLATES / "memory-schema.md").read_text(encoding="utf-8")
    schema = schema.replace("```ids\n", "```ids\n" + "".join(f"{l}\n" for l in ids), 1)
    files = {
        "_meta/schema.md": schema,
        "DECISIONS.md": "| ID | Decision |\n|---|---|\n| D5 | no person in the loop |\n| D6 | re-check at load |\n",
        "plan.md": "The plan relies on D5.\n",
        "spec.md": "The spec cites D6 only.\n",
        "adr/0021-staleness.md": "# Staleness\n\nPointers, not copies.\n",
        "notes.md": "Per ADR 0021, records point.\n",
        "decisions/integer-cents.md": "---\ntype: decision\nstatus: verified\n---\n# Integer cents\n",
        "build.md": "Money follows integer-cents.\n",
        "decisions/_archive/old.md": "Once said D5.\n",
    }
    for rel, text in files.items():
        (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp / rel).write_text(text, encoding="utf-8")
    run(["git", "init", "-q"], tmp, check=True)
    commit_all(tmp)
    return tmp


def impact(ws, *args):
    r = run([sys.executable, "-I", str(FORK / "scripts/impact.py"), *args], ws)
    return r.returncode, r.stdout + r.stderr


def test_impact_lists_citers_of_an_edited_definition():
    ws = impact_repo()
    (ws / "DECISIONS.md").write_text((ws / "DECISIONS.md").read_text().replace("no person in the loop", "a person approves"))
    code, out = impact(ws)
    assert code == 1 and "plan.md: cites D5" in out, out
    assert "spec.md" not in out, f"D6 was not edited: {out}"
    assert "_archive" not in out, f"an archived document is kept as it was: {out}"


def test_impact_ignores_a_mention_only_edit():
    ws = impact_repo()
    (ws / "spec.md").write_text("The spec cites D6 and D5.\n")
    code, out = impact(ws)
    assert code == 0 and "0 not" in out, f"a line that only mentions D5 does not change it: {out}"


def test_impact_accounted_for_by_edit_or_ack():
    ws = impact_repo()
    (ws / "DECISIONS.md").write_text((ws / "DECISIONS.md").read_text().replace("no person in the loop", "a person approves"))
    (ws / "plan.md").write_text("The plan relies on D5, now with a person.\n")
    code, out = impact(ws)
    assert code == 0, f"a citing document the change also edits is accounted for: {out}"
    run(["git", "checkout", "--", "plan.md"], ws, check=True)
    (ws / "ack.md").write_text("- `plan.md` - unaffected: the plan only names D5\n")
    code, out = impact(ws, "--ack", "ack.md")
    assert code == 0, f"an ack line accounts for it: {out}"
    (ws / "ack.md").write_text("- `plan.md` - unaffected:\n")
    code, out = impact(ws, "--ack", "ack.md")
    assert code == 1, f"an ack needs a reason: {out}"


def test_impact_ids_from_record_slugs_and_paths():
    ws = impact_repo()
    (ws / "decisions/integer-cents.md").write_text((ws / "decisions/integer-cents.md").read_text() + "\nMore.\n")
    (ws / "adr/0021-staleness.md").write_text("# Staleness\n\nPointers, and pins.\n")
    code, out = impact(ws)
    assert code == 1 and "build.md: cites integer-cents" in out and "notes.md: cites 0021" in out, out
    (ws / "plan.md").write_text("Edited, but plan is not a record, so its name is no ID.\n")
    run(["git", "checkout", "--", "decisions/integer-cents.md", "adr/0021-staleness.md"], ws, check=True)
    code, out = impact(ws)
    assert code == 0, out


def test_impact_base_covers_committed_work():
    ws = impact_repo()
    start = run(["git", "rev-parse", "HEAD"], ws, check=True).stdout.strip()
    (ws / "DECISIONS.md").write_text((ws / "DECISIONS.md").read_text().replace("re-check at load", "pins"))
    commit_all(ws)
    assert impact(ws)[0] == 0, "nothing uncommitted against HEAD"
    code, out = impact(ws, "--base", start)
    assert code == 1 and "spec.md: cites D6" in out, out


def test_write_check_runs_impact():
    check = section((TEMPLATES / "memory-write.md").read_text(encoding="utf-8"), "Check")
    assert "`python -I _tools/impact.py --base {commit} --ack {file}`" in check
    schema = (TEMPLATES / "memory-schema.md").read_text(encoding="utf-8")
    assert "## Citation IDs" in schema and "```ids\n" in schema
    assert "never what the code is now" in schema and "never what the code is now" in (TEMPLATES / "lesson.md").read_text(encoding="utf-8")


def test_lint_takes_no_options():
    r = run([sys.executable, "-I", str(base() / "_tools/lint.py"), "--secrets"], base())
    assert r.returncode == 1 and "Three jobs" in (r.stdout + r.stderr), "the old modes are gone"


# ---------------------------------------------------------------- the repository

def test_index_py_is_upstream():
    old = run(["git", "show", f"{FORK_POINT}:scripts/index.py"], FORK, check=True).stdout
    assert (FORK / "scripts/index.py").read_text(encoding="utf-8") == old, "index.py is upstream's byte for byte"


def test_upstream_hash_check_fails_for_skill_md_only():
    block = re.search(r"```sha256\n(.*?)```", (FORK / "UPSTREAM.md").read_text(encoding="utf-8"), re.S).group(1)
    failed = []
    for line in block.splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((FORK / name).read_bytes()).hexdigest() != digest:
            failed.append(name)
    assert failed == ["SKILL.md"], failed


def test_tools_copies_are_current():
    copies = sorted((DEV / "_tools").glob("*.py"))
    if not copies:
        skip("dev/_tools/ has no script copies yet")
    assert sorted(p.name for p in copies) == sorted(p.name for p in (FORK / "scripts").glob("*.py")), "same scripts"
    for f in sorted((FORK / "scripts").glob("*.py")):
        copy = DEV / "_tools" / f.name
        assert copy.read_bytes() == f.read_bytes(), f"dev/_tools/{f.name} differs from scripts/{f.name}"


def test_install_archive_leaves_dev_out():
    data = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=FORK, capture_output=True, check=True).stdout
    names = tarfile.open(fileobj=io.BytesIO(data)).getnames()
    assert "SKILL.md" in names and not [n for n in names if n == "dev" or n.startswith("dev/")], "dev/ is export-ignored"


if __name__ == "__main__":
    passed = failed = skipped = 0
    for name, fn in list(globals().items()):
        if not (name.startswith("test_") and callable(fn)):
            continue
        try:
            fn()
            passed += 1
            print(f"pass {name}")
        except BaseException as e:
            if type(e).__name__ == "Skipped":
                skipped += 1
                print(f"skip {name}: {e}")
            else:
                failed += 1
                print(f"FAIL {name}: {e}")
    print(f"{passed} passed, {failed} failed, {skipped} skipped")
    sys.exit(1 if failed else 0)
