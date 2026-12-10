"""Templates, records and scripts of the memory form must match its rules (icmem ADR 0013, 0017).

Ported from icmem design/tests/test_templates.py at 509ea70. Each record: frontmatter validates
against record.schema.json; status is allowed for its type; file name is a kebab slug; body starts
with "# Title"; the type's sections appear in order and end with "## Links"; every link line uses a
verb from types.yaml, and "related" carries a why-clause. Only archived statuses live in
_archive/. An open decision has basis "needs the speaker", and only open records carry blocks:.
Every stage contract lists the six memory Inputs, starts Process with lint.py --mark-stale, ends
it with the capture step, and carries the standing open-question part in its Check.
memory/01_write never runs capture, takes the lock first, and every Check part names its checker.

Roots (plan G18): FORK is this repository. WS is $ICMEM_WS, or else a temp workspace that
scaffold.py builds from assets/templates/ by the copy table in references/memory.md, with sample
records added. The workspace tests also run on dev/ once it is bootstrapped. The fork's own tests:
lint.py's YAML subset reader and schema checker agree with pyyaml and jsonschema; lint.py exits 0
on the sample workspace and 1 on each seeded fault; --secrets, --mark-stale and --blocked behave as
their docstring says; archive.py moves a record and rewrites the links to it;
dev/_tools/ holds current copies of scripts/; git archive leaves dev/ out.

    python -I dev/_tools/tests/test_templates.py        or        python -m pytest dev/_tools/tests -q

Dev-only (export-ignored, never shipped): pyyaml and jsonschema are allowed here and nowhere else.
"""
import atexit
import datetime
import glob
import hashlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

import jsonschema
import yaml

FORK = pathlib.Path(__file__).resolve().parents[3]
DEV = FORK / "dev"
SCAFFOLD = pathlib.Path(__file__).resolve().parent / "scaffold.py"
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK = re.compile(r"^- (\S+) \[[^\]]+\]\([^)]+\)( - .+)?$")
FILL = {"description": "x", "key": "a.b", "tags": ["x"], "blocks": ["01_build"],
        "src": {"by": "codex", "at": "2026-12-09T00:00:00Z", "commit": "abcdef1", "files": ["a.py#f"]}}
GIT_ENV = {"GIT_AUTHOR_NAME": "test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
           "GIT_COMMITTER_NAME": "test", "GIT_COMMITTER_EMAIL": "test@example.invalid"}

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


SIGNAL = "the owner: quote any path that holds a space, every time"
SAMPLES = {
    "decisions/fork-workspace-folder.md": record(
        'type: decision\ndescription: "Where the fork keeps its own workspace"\nstatus: open\n'
        'basis: needs the speaker\nkey: "fork.workspace-folder"\nblocks: [01_build]\ntags: [dev, workspace]\n'
        'src: {by: claude-code, files: [_tools/index.py#main], at: "2026-12-10T00:00:00Z"}',
        "Fork workspace folder", [("Decision", "Should the workspace live in dev/?"), ("Context", "Method apart from instance."),
                                  ("Rejected", "- the root: mixes method and instance"), ("Consequences", "- blocks 01_build")],
        ["- related [Integer cents for money](integer-cents-for-money.md) - same build"]),
    "decisions/integer-cents-for-money.md": record(
        'type: decision\ndescription: "Money is integer cents"\nstatus: decided\nbasis: verified\n'
        'key: money.representation\ntags: [money]   # a comment\n'
        'src: {by: codex, at: "2026-12-09T10:00:00Z", commit: abcdef1, files: ["_tools/index.py#main"], '
        'cites: [{url: "https://example.org/money", accessed: "2026-12-09", internal: false}]}',
        "Integer cents for money", [("Decision", "Store money as integer cents."), ("Context", "Floats lost cents."),
                                    ("Rejected", "- floats: rounding"), ("Consequences", "- every amount is an int")],
        ["- contradicts [Run python through uv](../lessons/run-python-through-uv.md)"]),
    "lessons/run-python-through-uv.md": record(
        "type: lesson\ndescription: \"Run tools through uv\"\nstatus: active\nbasis: \"speaker's account\"\n"
        'key: python.run-command\ntags: [uv]\nsrc: {by: claude-code, files: [_tools/index.py#main], at: "2026-12-10T00:00:00Z"}',
        "Run python through uv", [("Lesson", "Use uv."), ("Applies when", "Running a tool."), ("Evidence", "> use uv")],
        ["- related [Integer cents for money](../decisions/integer-cents-for-money.md) - same build"]),
    "lessons/_archive/use-pip-directly.md": record(
        'type: lesson\ndescription: "Install with pip"\nstatus: reverted\nbasis: "speaker\'s account"\n'
        'key: python.install\nsrc: {by: codex, at: "2026-12-08T00:00:00Z"}',
        "Use pip directly", [("Lesson", "Use pip."), ("Applies when", "Installing."), ("Evidence", "> pip")]),
    "map/objects/tools/index-script.md": record(
        'type: object\ndescription: "The catalog writer"\nstatus: live\nbasis: not checked\n'
        'src: {by: codex, at: "2026-12-10T00:00:00Z", files: [_tools/index.py#main]}',
        "Index script", [("Shape", "One function."), ("Hits", "- every _index.md"), ("Does not hit", "- records"),
                         ("Looks like but is not", "- links.py")]),
    "memory/signals/20261210T000000Z-claude-code.md": f"signal: correction\nstage: 01_build\ncommit: abcdef1\nevent_at: \"2026-12-10T00:00:00Z\"\n\n> {SIGNAL}\n",
    "memory/01_write/output/global/quote-paths-with-spaces.md": record(
        'type: lesson\ndescription: "Quote a path that holds a space"\nstatus: active\nbasis: "speaker\'s account"\n'
        'key: shell.quote-paths\nsrc: {by: claude-code, at: "2026-12-10T00:00:00Z", project: scaffold, commit: abcdef1}',
        "Quote paths with spaces", [("Lesson", "Quote paths."), ("Applies when", "A shell command names a path."),
                                    ("Evidence", f"> {SIGNAL}")]),
    "{icmem}/lessons/prefer-small-commits.md": record(
        'type: lesson\ndescription: "Commit one change at a time"\nstatus: active\nbasis: "speaker\'s account"\n'
        'key: git.commit-size\nsrc: {by: codex, at: "2026-12-01T00:00:00Z", project: other, commit: "1234567"}',
        "Prefer small commits", [("Lesson", "One change per commit."), ("Applies when", "Committing."), ("Evidence", "> small commits")]),
    "_shared/preferences.md": "# Preferences\n\n- Answer in plain English.\n",
    "{icmem}/preferences.md": "# Preferences\n\n- Use metric units.\n",
}


def run(cmd, cwd, env=None, check=False):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env={**os.environ, **GIT_ENV, **(env or {})})
    if check and r.returncode:
        raise AssertionError(f"{cmd}: {r.stdout}{r.stderr}")
    return r


def lint(ws, *args, env=None):
    r = run([sys.executable, "-I", str(ws / "_tools/lint.py"), *args], ws, env)
    return r.returncode, r.stdout + r.stderr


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


def base():
    """The scaffold plus SAMPLES, built once per test session."""
    if not _BASE:
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="icmem-test-"))
        atexit.register(shutil.rmtree, tmp, True)
        ws = tmp / "ws"
        run([sys.executable, "-I", str(SCAFFOLD), str(ws)], FORK, check=True)
        for relpath, text in SAMPLES.items():
            write(ws, relpath, text)
        tools = [sys.executable, "-I", str(ws / "_tools/index.py")]
        run(tools + ["decisions", "lessons"], ws, check=True)
        run(tools + [str(icmem_of(ws) / "lessons")], ws, check=True)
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
    if (DEV / "_meta/types.yaml").is_file():
        roots.append(DEV)
    return roots


# ---------------------------------------------------------------- the ported checks (pyyaml, jsonschema)

def rules(root):
    return (json.load(open(root / "_meta/record.schema.json", encoding="utf-8")),
            yaml.safe_load(open(root / "_meta/types.yaml", encoding="utf-8")))


def front_of(path):
    _, front, body = open(path, encoding="utf-8").read().split("---\n", 2)
    return yaml.safe_load(front), body


def check(path, S, Y, root=None, template=False):
    fm, body = front_of(path)
    if template:
        fm.update({k: v for k, v in FILL.items() if k in fm})
    jsonschema.validate(fm, S)
    T = Y["types"]
    assert fm["type"] in T, f"{path}: type {fm['type']} not in types.yaml"
    t = T[fm["type"]]
    assert fm["status"] in t["statuses"], f"{path}: status {fm['status']} not allowed for {fm['type']}"
    assert fm["basis"] in Y["basis"], f"{path}: basis {fm['basis']} not in types.yaml"
    assert t.get("key") != "required" or "key" in fm, f"{path}: {fm['type']} needs key"
    lines = body.strip("\n").splitlines()
    assert lines[0].startswith("# "), f"{path}: first body line must be '# Title'"
    heads = [l[3:] for l in lines if l.startswith("## ")]
    assert heads == t["sections"] + ["Links"], f"{path}: sections {heads}"
    links = lines[lines.index("## Links") + 1:]
    for l in [l for l in links if l.strip()]:
        m = LINK.match(l)
        assert m and m.group(1) in Y["link_types"], f"{path}: bad link line {l!r}"
        assert m.group(1) != "related" or m.group(2), f"{path}: related link needs ' - <why>'"
        assert not re.search(r"\]\((\.\./)*[0-9]{2}_", l), f"{path}: a shelf never links into a stage folder (B2.3, O6)"
    if template:
        return
    p = pathlib.Path(path)
    assert SLUG.match(p.stem), f"{path}: file name must be a kebab slug"
    archived = p.parent.name == "_archive"
    assert archived == (fm["status"] in Y["archived"]), f"{path}: {Y['archived']} records live in _archive/, and only they do"
    if fm["status"] == "open":
        assert fm["basis"] == "needs the speaker", f"{path}: an open question has basis 'needs the speaker'"
        for stage in fm.get("blocks", []):
            assert (root / stage / "CONTEXT.md").is_file(), f"{path}: blocks names a missing stage {stage}"
    else:
        assert "blocks" not in fm, f"{path}: only an open question blocks a stage"


def record_files(root, Y, archive=True):
    out = []
    for t in Y["types"].values():
        for d in glob.glob(str(root / t["folder"])):
            pattern = "**/*.md" if archive else "*.md"
            out += [f for f in glob.glob(os.path.join(d, pattern), recursive=True)
                    if not f.endswith(("_index.md", "CONTEXT.md"))]
    return sorted(out)


def test_templates_validate():
    S = json.load(open(FORK / "assets/templates/record.schema.json", encoding="utf-8"))
    Y = yaml.safe_load(open(FORK / "assets/templates/types.yaml", encoding="utf-8"))
    templates = [t["template"] for t in Y["types"].values()]
    assert templates
    for name in templates:
        check(FORK / "assets/templates" / name, S, Y, template=True)
    for root in workspaces():
        S, Y = rules(root)
        for name in templates:
            check(root / "_templates" / name, S, Y, template=True)


def test_example_records_validate():
    for root in workspaces():
        S, Y = rules(root)
        files = record_files(root, Y)
        if root == DEV and not files:
            continue  # dev/ before its first record
        assert files, f"{root}: no records"
        for f in files:
            check(f, S, Y, root)


def test_no_duplicate_slugs_or_keys():
    for root in workspaces():
        S, Y = rules(root)
        for t in Y["types"].values():
            for d in glob.glob(str(root / t["folder"])):
                files = [pathlib.Path(f) for f in glob.glob(os.path.join(d, "*.md")) if not f.endswith(("_index.md", "CONTEXT.md"))]
                stems = [f.stem for f in files]
                assert len(stems) == len(set(stems))
                recs = [front_of(f)[0] for f in files]
                keys = [r["key"] for r in recs if r["status"] in ("decided", "active") and "key" in r]
                assert len(keys) == len(set(keys)), f"{d}: one decided or active record per key"


def stage_dirs(root):
    return sorted(p.parent for p in list(root.glob("[0-9][0-9]_*/CONTEXT.md")) + list(root.glob("stages/[0-9][0-9]_*/CONTEXT.md")))


def test_stage_contracts_wire_memory():
    for root in workspaces():
        stages = stage_dirs(root)
        assert stages, f"{root}: no stage"
        for st in stages:
            text = (st / "CONTEXT.md").read_text(encoding="utf-8")
            heads = [l[3:].strip() for l in text.splitlines() if l.startswith("## ")]
            assert heads == ["Inputs", "Process", "Outputs", "Check"], f"{st.name}: sections {heads} (icm-architect format)"
            inputs = text.split("## Inputs")[1].split("## ")[0]
            up = "../../" if st.parent.name == "stages" else "../"
            for idx in (f"`{up}_shared/install.md`", f"`{up}decisions/_index.md`", f"`{up}lessons/_index.md`", "`{icmem}/lessons/_index.md`",
                        "`{icmem}/preferences.md`", f"`{up}_shared/preferences.md`"):
                assert idx in inputs, f"{st.name}: Inputs must list {idx}"
            steps = [l for l in text.split("## Process")[1].split("## ")[0].splitlines() if l[:1].isdigit()]
            assert steps and "_shared/memory-capture.md" in steps[-1], f"{st.name}: capture must be the last Process step"
            assert "lint.py --mark-stale" in steps[0], f"{st.name}: the stale check must be the first Process step (ADR 0021)"
            check_text = text.split("## Check")[1]
            assert f"`{st.name}` in its `blocks:`" in check_text, f"{st.name}: Check needs the standing open-question part"
            parts = [l for l in check_text.splitlines() if l[:1].isdigit()]
            assert all(re.match(r"^\d+\. (script|small model|person)( \([^)]*\))?:", l) for l in parts), \
                f"{st.name}: every Check part names its checker (fork Check grammar)"


def test_memory_stages():
    for root in workspaces():
        text = (root / "memory/01_write/CONTEXT.md").read_text(encoding="utf-8")
        heads = [l[3:].strip() for l in text.splitlines() if l.startswith("## ")]
        assert heads == ["Inputs", "Process", "Outputs", "Check"], f"01_write: sections {heads}"
        inputs = text.split("## Inputs")[1].split("## ")[0]
        assert "Do NOT load" in inputs and "memory-capture.md" in inputs, "01_write must never run the capture step (C3)"
        assert "`references/promotion-floors.md`" in inputs and "`{icmem}/lessons/_index.md`" in inputs
        steps = [l for l in text.split("## Process")[1].split("## ")[0].splitlines() if l[:1].isdigit()]
        assert "lock" in steps[0], "01_write takes the lock before anything else (F2)"
        assert not any(re.search(r"\b0[2-9]_", l) or " if " in l.lower() and "run" in l.lower() and "memory/" in l for l in steps), "no conditional stage run (F1)"
        check_text = text.split("## Check")[1]
        parts = [l for l in check_text.splitlines() if l[:1].isdigit()]
        assert parts and all(re.match(r"^\d+\. (script|small model|person)( \([^)]*\))?:", l) for l in parts), "every Check part names its checker"
        assert "Must not read: this run's reasoning" in check_text and "check.md" in check_text, "the small-model part is independent of the writer"
        assert "rerun `index.py lessons`" in text, "a keep-local lesson gets a reader (lessons/_index.md)"
        assert "Reads: `output/global/`, `references/promotion-floors.md`, `../../_shared/install.md`" in check_text, \
            "part 2 resolves {icmem} from what it may read (re-verify N2)"
        assert "`{icmem}/preferences.md`" in inputs, "step 3 writes it and step 4 searches it (re-verify N11)"
        assert "floor 1 judges the rule, not the quoted Evidence" in check_text
        assert "takes no lock" in check_text, "a part 2 run never waits on the writer's lock (re-verify N5)"
        assert "resumes" in steps[0] and "delete no signal" in text and "resumes {id}" in check_text, "a failed Check moves nothing; the next run resumes"
        assert "dropping only `src.project`" in text, "keep-local keeps src.commit, which basis: verified needs"
        floors = (root / "memory/01_write/references/promotion-floors.md").read_text(encoding="utf-8")
        assert "`src` is not judged" in floors, "floor 1 judges the rule text, not the provenance step 3 writes"
        assert "The `## Evidence` section is not judged either" in floors, "floor 1 never fails on the quoted signal"
        assert "Judged by the Check's script part" in floors, "the small model never reads the signals, so floor 2 is the script part's"
        assert "`Signal:` line" in floors and "Signal: {" in (root / "_templates/lesson.md").read_text(encoding="utf-8"), \
            "floor 3 is judged from the draft (re-verify N6)"
        capture = (root / "_shared/memory-capture.md").read_text(encoding="utf-8")
        assert "`python -I _tools/quotes.py`" in capture.split("## Check")[1], "a keep-out phrase stops a signal at capture (re-verify N9)"
        assert not re.search(r"^\s*-\s*\{", (root / "_shared/preferences.md").read_text(encoding="utf-8"), re.M), \
            "no template line that reads as a preference (re-verify N7)"
        assert sorted(p.name for p in (root / "memory").iterdir() if p.is_dir()) == ["01_write", "signals"], "promotion is folded into 01_write"
        assert (root / "memory/01_write/references/promotion-floors.md").is_file()
        assert "{icmem}" in (root / "_shared/install.md").read_text(encoding="utf-8"), "{icmem} needs its one home"


def test_agents_md_routes_only():
    # ICM A1.2: AGENTS.md routes only, under ~60 lines; that also keeps Codex's AGENTS.md chain small (the owner, G4)
    for root in workspaces():
        for p in list(root.rglob("AGENTS.md")) + list(icmem_of(root).rglob("AGENTS.md")):
            assert len(p.read_text(encoding="utf-8").splitlines()) <= LINT.AGENTS_MAX, f"{p} passes ICM's ~60-line entry limit (A1.2)"


def added_files():
    """Files the fork added: tracked or new, minus the upstream files in UPSTREAM.md's hash block (plan G19)."""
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
    # Upstream text copied unedited into a workspace (its hash is in UPSTREAM.md) is upstream's (plan G19)
    roots, upstream = workspaces(), upstream_hashes()
    files = [p for p in set(added_files()) | {p for r in roots for p in r.rglob("*") if p.is_file() and ".git" not in p.parts}
             if hashlib.sha256(p.read_bytes()).hexdigest() not in upstream]
    bad = [str(p) for p, text in text_files(files) if "\u2014" in text]
    assert not bad, f"ICM B2.18 forbids em dashes: {bad}"


def test_no_owner_name_in_shipped_files():
    shipped = [p for p in added_files() if "dev" not in p.relative_to(FORK).parts[:1]]
    bad = [str(p) for p, text in text_files(shipped) if re.search(r"\bSy\b", text)]
    assert not bad, f"shipped text names the owner by role (plan G23): {bad}"


# ---------------------------------------------------------------- lint.py against pyyaml and jsonschema

EDGE = ["a: 01_build", "a: 2026-12-10", 'a: "x\\/y"', "a: 'it''s'", "a: [a, b, {c: d, e}]", "a: yes", "a: 1e5",
        "a: 0x1f", "a: abcdef1", "a: 1234abc", "a: 12345", "a: x # c", "a: x#c", "a: http://x", "a: [http://x]",
        "a: {u: http://x}", "a: b: c", "a: [a, ]", "a: -x", "a: .5", "a: ~", "a: Null", "a: True", 'a: "\\x41"',
        "a: [a]#c", "a:", "a: {b}", "a: [ ]", "a: [{x y}]", "a: 1:20", "a: 0o17", "a: +1", "a: - x", "a: &x y",
        "a: *x", "a: !t y", "a: |", "a: >", "a: [a, [b, c]]", "a: {b: {c: [d]}}", "a: x\nb: y\na: z", "a:\n  b: c",
        "a: 'x", 'a: "x', "a: [a", "a: {a", "a: '' ", 'a: ""', "a: on", "a: =", "a: <<", "a: 2026-12-10T00:00:00Z",
        'a: "\\u00e9"', 'a: "\\ud800"', "a: \u00e9", "a: x\tb", "a: x\u0085y", "a: [a: b]", "a: {[a]: b}",
        "a: {a: b, a: c}", "--- \na: b", "true: x", "a: b\r\nc: d", "a: 'x' y", "a: {b: c} d", "key-name: v",
        "a: [\"x, y\", 'z]']", "a: x  y", "a: [x  y]", "a: {b:c}", "a: {b: }", "a: ?x", "a: %x", "a: @x", "a: `x`"]


def corpus():
    """(name, frontmatter or YAML text, nested) for every real file the reader must read."""
    out = [("types.yaml", (FORK / "assets/templates/types.yaml").read_text(encoding="utf-8"), True)]
    T = yaml.safe_load(out[0][1])["types"]
    for t in T.values():
        out.append((t["template"], LINT.split((FORK / "assets/templates" / t["template"]).read_text(encoding="utf-8"))[0], False))
    for name, text in SAMPLES.items():
        if text.startswith("---"):
            out.append((name, LINT.split(text)[0], False))
    for name, (_, text, _) in FAULTS.items():
        if text and text.startswith("---"):
            out.append((name, LINT.split(text)[0], False))
    return out


def test_subset_reader_agrees_with_pyyaml():
    for name, text, nested in corpus():
        try:
            mine = LINT.parse_yaml(text, nested=nested)
        except LINT.Outside as e:
            if not name.startswith("outside-"):
                raise AssertionError(f"{name}: the reader rejects a real file: {e}")
            continue
        assert not name.startswith("outside-"), f"{name}: the reader accepts text outside the subset"
        assert mine == yaml.safe_load(text), f"{name}: reader and pyyaml disagree"
    for text in EDGE:
        try:
            mine = LINT.parse_yaml(text)
        except LINT.Outside:
            continue  # fail closed is always allowed
        assert mine == yaml.safe_load(text), f"{text!r}: reader gives {mine!r}, pyyaml {yaml.safe_load(text)!r}"


def format_checker():
    fc = jsonschema.FormatChecker()

    @fc.checks("date-time", raises=ValueError)
    def date_time(v):  # RFC 3339 5.6, independent of lint.py: a regex for the shape, fromisoformat for the values
        if not isinstance(v, str):
            return True
        m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})[Tt](\d{2}:\d{2}):(\d{2})(\.\d+)?([Zz]|[+-]\d{2}:\d{2})", v)
        if not m:
            return False
        sec = "59" if m.group(3) == "60" else m.group(3)
        datetime.datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:{sec}{m.group(4) or ''}"
                                        f"{'+00:00' if m.group(5) in 'Zz' else m.group(5)}")
        return True
    return fc


def mutations(fm):
    """Valid and invalid variants of one record's frontmatter, one change each."""
    out = [fm]
    for k in list(fm):
        out.append({x: v for x, v in fm.items() if x != k})
    for k, v in [("extra", 1), ("description", "a\nb"), ("description", 3), ("key", "Bad Key"), ("key", "a"),
                 ("tags", "x"), ("tags", [1]), ("blocks", ["build"]), ("blocks", ["01_build"]), ("status", None),
                 ("basis", "verified"), ("type", ["decision"])]:
        out.append({**fm, k: v})
    src = fm.get("src", {})
    for k, v in [("at", "2026-12-10"), ("at", "2026-13-01T00:00:00Z"), ("at", "2026-12-10T25:00:00Z"),
                 ("at", "2026-12-10T00:00:60Z"), ("at", "2026-12-10t00:00:00z"), ("at", "2026-12-10T00:00:00+01:00"),
                 ("at", "2026-12-10T00:00:00.5Z"), ("at", 5), ("commit", "abc"), ("commit", "ABCDEF1"),
                 ("files", ["a b.py"]), ("files", ["a.py#1x"]), ("files", ["a.py#Cls.meth"]), ("files", "a.py"),
                 ("project", 1), ("event_at", "yesterday"), ("by", None), ("other", "x"),
                 ("cites", [{"url": "https://x.org/a", "accessed": "2026-12-01"}]),
                 ("cites", [{"url": "https://x.org/a", "accessed": "2026-02-30"}]),
                 ("cites", [{"url": "ftp://x", "accessed": "2026-12-01"}]),
                 ("cites", [{"url": "https://x.org/a", "accessed": "2026-12-01", "internal": "yes"}]),
                 ("cites", [{"url": "https://x.org/a"}])]:
        out.append({**fm, "src": {**src, k: v}})
    out.append({**fm, "basis": "verified", "src": {"by": "codex", "at": "2026-12-10T00:00:00Z"}})
    out.append({**fm, "basis": "verified", "src": {"by": "codex", "at": "2026-12-10T00:00:00Z", "commit": "abcdef1", "files": []}})
    out.append({**fm, "src": "codex"})
    return out


def test_schema_checker_agrees_with_jsonschema():
    S = json.load(open(FORK / "assets/templates/record.schema.json", encoding="utf-8"))
    LINT.schema_keywords(S)
    for bad in ({**S, "minLength": 1}, {**S, "properties": {"x": {"format": "email"}}}, {**S, "else": {}}):
        try:
            LINT.schema_keywords(bad)
        except LINT.Outside:
            continue
        raise AssertionError(f"lint.py accepts a schema keyword it does not implement: {bad.keys()}")
    validator = jsonschema.Draft202012Validator(S, format_checker=format_checker())
    instances = []
    for name, text, nested in corpus():
        if nested or name.startswith("outside-"):
            continue
        instances += mutations(LINT.parse_yaml(text))
    assert len(instances) > 100
    # python-jsonschema reads "pattern" with re.search, whose $ also matches before a final newline;
    # ECMA-262's $ does not, and lint.py follows ECMA (the pattern-trailing-newline fault checks it)
    instances = [fm for fm in instances if not any(isinstance(v, str) and v.endswith("\n") for v in fm.values())]
    for fm in instances:
        mine = not LINT.validate(fm, S)
        theirs = validator.is_valid(fm)
        assert mine == theirs, f"lint.py says {'valid' if mine else 'invalid'}, jsonschema disagrees: {fm}"


# ---------------------------------------------------------------- lint.py runs

FAULTS = {
    # name: (path, new text or None to delete, expected output)
    "schema-unknown-field": ("lessons/run-python-through-uv.md",
                             SAMPLES["lessons/run-python-through-uv.md"].replace("tags: [uv]", "tags: [uv]\nmood: good"), "mood is not an allowed field"),
    "type-not-in-types": ("lessons/run-python-through-uv.md",
                          SAMPLES["lessons/run-python-through-uv.md"].replace("type: lesson", "type: note"), "is not in _meta/types.yaml"),
    "type-in-wrong-shelf": ("lessons/fork-workspace-folder.md",
                            SAMPLES["decisions/fork-workspace-folder.md"].replace("integer-cents-for-money.md", "../decisions/integer-cents-for-money.md"),
                            "a decision record in a lesson shelf"),
    "status-per-type": ("lessons/run-python-through-uv.md",
                        SAMPLES["lessons/run-python-through-uv.md"].replace("status: active", "status: decided"), "status 'decided' is not one of"),
    "basis-word": ("lessons/run-python-through-uv.md",
                   SAMPLES["lessons/run-python-through-uv.md"].replace("basis: \"speaker's account\"", "basis: probably"), "basis 'probably' is not one of"),
    "key-required": ("lessons/run-python-through-uv.md",
                     SAMPLES["lessons/run-python-through-uv.md"].replace("key: python.run-command\n", ""), "key: is required for lesson"),
    "archived-outside-archive": ("lessons/use-pip-directly.md", SAMPLES["lessons/_archive/use-pip-directly.md"], "live in _archive/"),
    "active-inside-archive": ("lessons/_archive/old-uv.md",
                              SAMPLES["lessons/run-python-through-uv.md"].replace("Run python through uv", "Old uv").replace("../decisions", "../../decisions"),
                              "live in _archive/"),
    "sections-order": ("lessons/run-python-through-uv.md",
                       SAMPLES["lessons/run-python-through-uv.md"].replace("## Lesson\nUse uv.\n\n## Applies when\nRunning a tool.",
                                                                          "## Applies when\nRunning a tool.\n\n## Lesson\nUse uv."), "sections ["),
    "links-missing": ("lessons/run-python-through-uv.md",
                      SAMPLES["lessons/run-python-through-uv.md"].split("## Links")[0], "sections ["),
    "title-missing": ("lessons/run-python-through-uv.md",
                      SAMPLES["lessons/run-python-through-uv.md"].replace("# Run python through uv\n", ""), "must start with '# Title'"),
    "link-verb": ("lessons/run-python-through-uv.md",
                  SAMPLES["lessons/run-python-through-uv.md"].replace("- related [Integer", "- replaces [Integer"), "verb one of"),
    "related-needs-why": ("lessons/run-python-through-uv.md",
                          SAMPLES["lessons/run-python-through-uv.md"].replace(" - same build", ""), "related needs ' - why'"),
    "link-em-dash": ("lessons/run-python-through-uv.md",
                     SAMPLES["lessons/run-python-through-uv.md"].replace(" - same build", " \u2014 same build"), "em dash in link line"),
    "link-into-stage": ("lessons/run-python-through-uv.md",
                        SAMPLES["lessons/run-python-through-uv.md"].replace("(../decisions/integer-cents-for-money.md)", "(../01_build/CONTEXT.md)"),
                        "points into a stage folder"),
    "file-name-capitals": ("lessons/Run-Python.md",
                           SAMPLES["lessons/run-python-through-uv.md"].replace("python.run-command", "python.other"), "lowercase kebab slug"),
    "title-slug-collision": ("lessons/uv-everywhere.md",
                             SAMPLES["lessons/run-python-through-uv.md"].replace("python.run-command", "python.uv-everywhere"),
                             "its title's slug is the file name of lessons/run-python-through-uv.md"),
    "one-record-per-key": ("decisions/money-as-floats.md",
                           SAMPLES["decisions/integer-cents-for-money.md"].replace("# Integer cents for money", "# Money as floats")
                           .replace("(../lessons", "(../lessons"), "key money.representation already has a decided record"),
    "verified-needs-commit": ("decisions/integer-cents-for-money.md",
                              SAMPLES["decisions/integer-cents-for-money.md"].replace("commit: abcdef1, ", ""), "commit is required"),
    "open-needs-speaker": ("decisions/fork-workspace-folder.md",
                           SAMPLES["decisions/fork-workspace-folder.md"].replace("basis: needs the speaker", "basis: not checked"),
                           "an open record has basis: needs the speaker"),
    "blocks-missing-stage": ("decisions/fork-workspace-folder.md",
                             SAMPLES["decisions/fork-workspace-folder.md"].replace("blocks: [01_build]", "blocks: [07_ship]"), "blocks: names 07_ship"),
    "blocks-only-when-open": ("decisions/integer-cents-for-money.md",
                              SAMPLES["decisions/integer-cents-for-money.md"].replace("status: decided", "status: decided\nblocks: [01_build]"),
                              "only an open record has blocks:"),
    "placeholder-missing": ("CONTEXT.md", "# Scaffold workspace\n\nSee `{icmem}/nowhere/x.md`.\n", "{icmem}/nowhere/x.md resolves to"),
    "placeholder-in-link": ("lessons/run-python-through-uv.md",
                            SAMPLES["lessons/run-python-through-uv.md"].replace("(../decisions/integer-cents-for-money.md)", "({icmem}/lessons/gone.md)"),
                            "{icmem}/lessons/gone.md resolves to"),
    "install-unset": ("_shared/install.md", (FORK / "assets/templates/install.md").read_text(encoding="utf-8"), "{icmem} is not set yet"),
    "preference-copied": ("_shared/preferences.md", "# Preferences\n\n- Use metric units.\n", "is also in {icmem}/preferences.md"),
    "agents-too-long": ("AGENTS.md", "# Entry\n" + "line\n" * LINT.AGENTS_MAX, "an entry file routes only"),
    "path-too-long": ("deep/" + "d" * 200 + "/" + "f" * 60 + ".md", "# Long\n", "Windows MAX_PATH"),
    "draft-evidence-not-in-signals": ("memory/01_write/output/global/quote-paths-with-spaces.md",
                                      SAMPLES["memory/01_write/output/global/quote-paths-with-spaces.md"].replace("every time", "most times"),
                                      "Evidence quote not found verbatim"),
    "outside-unquoted-date": ("lessons/run-python-through-uv.md",
                              SAMPLES["lessons/run-python-through-uv.md"].replace('at: "2026-12-10T00:00:00Z"', "at: 2026-12-10T00:00:00Z"),
                              "outside the frontmatter subset"),
    "outside-block-list": ("lessons/run-python-through-uv.md",
                           SAMPLES["lessons/run-python-through-uv.md"].replace("tags: [uv]", "tags:\n  - uv"), "outside the frontmatter subset"),
    "pattern-trailing-newline": ("lessons/run-python-through-uv.md",
                                 SAMPLES["lessons/run-python-through-uv.md"].replace('description: "Run tools through uv"', 'description: "Run tools through uv\\n"'),
                                 "does not match"),
    "install-line-missing": ("_shared/install.md", "# Install answers\n\nNo answers here.\n", "has no - `{icmem}`: line"),
    "template-placeholder-left": ("lessons/run-python-through-uv.md",
                                  SAMPLES["lessons/run-python-through-uv.md"].replace("Running a tool.", "{the situation that triggers it}"),
                                  "template placeholder {the situation that triggers it} is still there"),
    "keep-out-unfilled": ("_meta/keep-out.txt", "# names\n{a name}\n", "the template line {a name} is still there"),
    "signal-shape": ("memory/signals/20261210T000001Z-codex.md", "signal: correction\nstage: 01_build\nevent_at: 2026-12-10\n\n> x\n",
                     "a signal needs a commit: line"),
    "file-suffix-capitals": ("lessons/run-python-elsewhere.MD",
                             SAMPLES["lessons/run-python-through-uv.md"].replace("python.run-command", "python.elsewhere").replace("# Run python through uv", "# Run python elsewhere"),
                             "lowercase kebab slug"),
    "project-on-project-shelf": ("lessons/run-python-through-uv.md",
                                 SAMPLES["lessons/run-python-through-uv.md"].replace("src: {by: claude-code,", "src: {by: claude-code, project: scaffold,"),
                                 "src.project is a global lesson's provenance"),
    "index-reads-differently": ("lessons/run-python-through-uv.md",
                                SAMPLES["lessons/run-python-through-uv.md"].replace("basis: \"speaker's account\"", "basis: \"speaker's account\"  # c"),
                                "index.py reads basis as"),
    "outside-anchor": ("lessons/run-python-through-uv.md",
                       SAMPLES["lessons/run-python-through-uv.md"].replace("tags: [uv]", "tags: &t [uv]"), "outside the frontmatter subset"),
}


def test_lint_passes_on_sample_workspace():
    ws = base()
    code, out = lint(ws)
    assert code == 0 and "0 problems" in out, out
    code, out = lint(ws, "--secrets")
    assert code == 0, out


def test_lint_fails_on_each_fault():
    assert len(FAULTS) >= 25
    for name, (relpath, text, expected) in FAULTS.items():
        ws = fresh()
        target = icmem_of(ws) / relpath[8:] if relpath.startswith("{icmem}/") else ws / relpath
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        code, out = lint(ws)
        assert code == 1, f"{name}: lint.py exits {code}\n{out}"
        assert expected in out, f"{name}: expected {expected!r} in\n{out}"


def test_lint_warns_on_unsettled_placeholder():
    code, out = lint(base())
    assert code == 0 and "warning: memory/CONTEXT.md:" in out and "unsettled placeholder {B2: permission flags}" in out, out


def test_lint_fails_on_non_utf8_record():
    ws = fresh()
    path = ws / "lessons/run-python-through-uv.md"
    path.write_bytes(path.read_bytes().replace(b"Use uv.", b"Use uv \xe9."))
    code, out = lint(ws)
    assert code == 1 and "lessons/run-python-through-uv.md: not UTF-8 text" in out, out


def test_lint_reports_bad_input_without_a_traceback():
    cases = {
        "types-as-list": ("_meta/types.yaml", "types: [x]\narchived: [dead]\nbasis: [x]\nlink_types: [related]\n"),
        "types-empty": ("_meta/types.yaml", "types:\narchived: [dead]\nbasis: [x]\nlink_types: [related]\n"),
        "basis-as-string": ("_meta/types.yaml", (FORK / "assets/templates/types.yaml").read_text(encoding="utf-8")
                            .replace("basis: [verified, \"speaker's account\", not checked, needs the speaker, stale]", "basis: \"verified, speaker\"")),
        "schema-properties-list": ("_meta/record.schema.json", json.dumps({"$schema": LINT.SCHEMA_URI, "properties": []})),
        "deep-nesting": ("lessons/run-python-through-uv.md", SAMPLES["lessons/run-python-through-uv.md"].replace("tags: [uv]", "tags: " + "[" * 5000)),
    }
    for name, (relpath, text) in cases.items():
        ws = fresh()
        (ws / relpath).write_text(text, encoding="utf-8")
        code, out = lint(ws)
        assert code == 1 and "Traceback" not in out, f"{name}: {out}"
    ws = fresh()
    (ws / "01_build/dir.md").mkdir()
    (ws / "01_build/gone.md").symlink_to(ws / "nowhere.md")
    code, out = lint(ws)
    assert "Traceback" not in out, out
    (ws / LINT.LOCK).mkdir()
    (ws / LINT.LOCK / "owner.json").write_text("[1]", encoding="utf-8")
    code, out = lint(ws, "--mark-stale", "--run", "x")
    assert code == 0 and "skipped" in out and "Traceback" not in out, out


def test_blocked():
    ws = base()
    code, out = lint(ws, "--blocked", "01_build")
    assert code == 1 and "blocked on decisions/fork-workspace-folder.md" in out, out
    for spelled in ("./01_build", "01_build/"):
        code, out = lint(ws, "--blocked", spelled)
        assert code == 1 and "blocked on decisions/fork-workspace-folder.md" in out, f"{spelled}: {out}"
    r = run([sys.executable, "-I", str(ws / "_tools/lint.py"), "--blocked", "--run", "x"], ws)
    assert r.returncode == 1 and "Traceback" not in r.stderr and "blocked on" not in r.stdout, r.stdout + r.stderr
    code, out = lint(ws, "--blocked", "02_other")
    assert code == 0, out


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


def test_secrets_builtin_list():
    for rule, text in secret_samples().items():
        ws = fresh()
        (ws / "lessons/note.txt").write_text(f"before\n{text}\n", encoding="utf-8")
        code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
        assert code == 1 and rule in out and ":2:" in out, f"{rule}: {out}"
        assert text.strip() not in out, f"{rule}: the scan prints the secret"
    ws = fresh()
    (ws / "lessons/note.txt").write_text("see .env: OPENAI_API_KEY\nKEY={name}\n", encoding="utf-8")
    code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
    assert code == 0, out
    (icmem_of(ws) / "preferences.md").write_text("- " + secret_samples()["github-pat"] + "\n", encoding="utf-8")
    code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
    assert code == 1 and "preferences.md:1: matches github-pat" in out, out


def test_secrets_scan_staged_content():
    ws = fresh()
    note = ws / "lessons/note.txt"
    note.write_text(secret_samples()["github-pat"] + "\n", encoding="utf-8")
    run(["git", "add", "lessons/note.txt"], ws, check=True)
    note.write_text("nothing here now\n", encoding="utf-8")
    code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
    assert code == 1 and "lessons/note.txt (staged):1: matches github-pat" in out, out
    (ws / "lessons/wide.txt").write_bytes(secret_samples()["github-pat"].encode("utf-16"))
    run(["git", "reset", "-q"], ws, check=True)
    note.unlink()
    code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
    assert code == 1 and "wide.txt:1: matches github-pat" in out, out


def test_secrets_scan_ignored_signals():
    ws = fresh()
    sig = ws / "memory/signals/20261210T000002Z-codex.md"
    sig.write_text(f"signal: correction\nstage: none\ncommit: abcdef1\nevent_at: \"2026-12-10T00:00:00Z\"\n\n> {secret_samples()['github-pat']}\n",
                   encoding="utf-8")
    assert run(["git", "check-ignore", "-q", str(sig)], ws).returncode == 0, "signals are never committed (re-verify N8)"
    assert run(["git", "check-ignore", "-q", str(ws / "memory/signals/.gitkeep")], ws).returncode == 1
    code, out = lint(ws, "--secrets", env={"PATH": "/usr/bin:/bin"})
    assert code == 1 and "20261210T000002Z-codex.md:6: matches github-pat" in out, out


def test_secret_patterns_quiet_on_this_repository():
    # The repository's own text, lint.py included, must pass its own scan, or every copy into _tools/ blocks a commit
    rx = {k: re.compile(v) for k, v in LINT.SECRETS.items()}
    hits = [f"{p}:{n}: {k}" for p, text in text_files([FORK / f for f in run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"], FORK, check=True).stdout.splitlines() if (FORK / f).is_file()])
        for n, line in enumerate(text.splitlines(), 1) for k, r in rx.items() if r.search(line)]
    assert not hits, hits


def test_secrets_fail_closed():
    ws = fresh()
    shutil.rmtree(ws / ".git")
    code, out = lint(ws, "--secrets")
    assert code == 1 and "cannot list changed files" in out, out
    ws = fresh()
    fake = ws.parent / "bin"
    fake.mkdir()
    gl = fake / "gitleaks"
    for exit_code, expected in ((0, 0), (1, 1), (126, 1)):
        gl.write_text(f"#!/bin/sh\necho gitleaks ran\nexit {exit_code}\n", encoding="utf-8")
        gl.chmod(0o755)
        (ws / "lessons/note.txt").write_text("plain words\n", encoding="utf-8")
        code, out = lint(ws, "--secrets", env={"PATH": f"{fake}:/usr/bin:/bin"})
        assert code == expected and "with gitleaks" in out, f"gitleaks exit {exit_code}: {out}"


def stale_record(ws, pointer):
    path = ws / "decisions/pointer-check.md"
    path.write_text(record(
        f'type: decision\ndescription: "A pointer"\nstatus: decided\nbasis: not checked\nkey: test.pointer\n'
        f'src: {{by: codex, at: "2026-12-10T00:00:00Z", files: [{pointer}]}}',
        "Pointer check", [("Decision", "x"), ("Context", "x"), ("Rejected", "- x: y"), ("Consequences", "- x")]), encoding="utf-8")
    commit_all(ws)
    return path


def test_mark_stale():
    ws = fresh()
    path = stale_record(ws, "_tools/index.py#main")
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "0 marked stale" in out, out
    path = stale_record(ws, "_tools/index.py#no_such_symbol")
    before = path.read_text(encoding="utf-8")
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "marked stale: decisions/pointer-check.md" in out, out
    assert path.read_text(encoding="utf-8") == before.replace("basis: not checked", "basis: stale")
    log = run(["git", "log", "-1", "--format=%B"], ws, check=True).stdout
    assert "Sources: decisions/pointer-check.md" in log, log
    assert not run(["git", "status", "--porcelain", "--", "decisions"], ws, check=True).stdout.strip()
    assert not (ws / LINT.LOCK).exists(), "the lock is released"
    # the stage reads the index right after its step 1: the line shows stale with no other step run
    assert "](pointer-check.md) - A pointer (decided, stale)" in (ws / "decisions/_index.md").read_text(encoding="utf-8")
    assert "Sources: decisions/pointer-check.md, decisions/_index.md" in log, log
    assert not run(["git", "status", "--porcelain"], ws, check=True).stdout.strip(), "the index is committed with the basis line"
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "warning: already stale" in out, out


def test_mark_stale_rebuilds_an_index_left_behind():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    path.write_text(path.read_text(encoding="utf-8").replace("basis: not checked", "basis: stale"), encoding="utf-8")
    commit_all(ws)  # stale on disk, but its _index.md line was never rebuilt
    assert "(decided, stale)" not in (ws / "decisions/_index.md").read_text(encoding="utf-8")
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "(decided, stale)" in (ws / "decisions/_index.md").read_text(encoding="utf-8"), out
    assert not run(["git", "status", "--porcelain"], ws, check=True).stdout.strip(), out


def test_mark_stale_keeps_crlf_and_run_needs_a_lock():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    commit_all(ws)
    code, out = lint(ws, "--mark-stale", "--run", "nobody")
    assert code == 1 and "no memory/01_write run holds the lock" in out and not (ws / LINT.LOCK).exists(), out
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and b"basis: stale\r\n" in path.read_bytes() and b"\n\n" not in path.read_bytes(), out


def test_mark_stale_lock_and_run():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    (ws / LINT.LOCK).mkdir()
    (ws / LINT.LOCK / "owner.json").write_text(json.dumps({"pid": 1, "host": "h", "start": "s", "run": "r1-codex"}), encoding="utf-8")
    code, out = lint(ws, "--mark-stale", "--run", "other-run")
    assert code == 0 and "skipped" in out and "basis: not checked" in path.read_text(encoding="utf-8"), out
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "skipped" in out, out
    head = run(["git", "rev-parse", "HEAD"], ws, check=True).stdout
    code, out = lint(ws, "--mark-stale", "--run", "r1-codex")
    assert code == 0 and "marked stale" in out and "basis: stale" in path.read_text(encoding="utf-8"), out
    assert run(["git", "rev-parse", "HEAD"], ws, check=True).stdout == head, "--run mode never commits"
    assert (ws / LINT.LOCK / "owner.json").is_file(), "the 01_write run keeps its lock"


def test_mark_stale_orphaned_lock_is_reported():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    (ws / LINT.LOCK).mkdir()
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "skipped" in out and "no readable owner.json" in out and "orphaned" in out, out
    dead = subprocess.Popen([sys.executable, "-c", "pass"])
    dead.wait()
    (ws / LINT.LOCK / "owner.json").write_text(json.dumps({"pid": dead.pid, "host": LINT.socket.gethostname(),
                                                            "start": "s", "run": "r1-codex"}), encoding="utf-8")
    code, out = lint(ws, "--mark-stale")
    assert code == 1 and "orphaned lock" in out and f"pid {dead.pid}" in out, out
    assert "basis: not checked" in path.read_text(encoding="utf-8") and (ws / LINT.LOCK).is_dir(), "only the owner removes it"


def test_mark_stale_leaves_other_edits_uncommitted():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    path.write_text(path.read_text(encoding="utf-8").replace("## Decision\nx", "## Decision\ny"), encoding="utf-8")
    code, out = lint(ws, "--mark-stale")
    assert code == 0 and "has other uncommitted edits" in out, out


def test_mark_stale_held_file_is_reported_not_retried():
    ws = fresh()
    path = stale_record(ws, "_tools/gone.py#f")
    calls = []

    def held(src, dst):
        calls.append(dst)
        raise PermissionError("held open")
    real, LINT.os.replace = LINT.os.replace, held
    try:
        assert LINT.mark(ws, commit_after=False) == 1
    finally:
        LINT.os.replace = real
    assert len(calls) == 1, "no in-run retry (icmem SPEC 11c row 3)"
    assert "basis: not checked" in path.read_text(encoding="utf-8")
    assert not list(path.parent.glob(".*.tmp")), "no temp file is left behind"


def archive(ws, *args):
    r = run([sys.executable, "-I", str(ws / "_tools/archive.py"), *args], ws)
    return r.returncode, r.stdout + r.stderr


def status_of(ws):
    return sorted(run(["git", "status", "--porcelain", "--untracked-files=all"], ws, check=True).stdout.splitlines())


def test_archive_reverted_lesson():
    ws = fresh()
    write(ws, "decisions/use-uv-in-ci.md", record(
        'type: decision\ndescription: "CI runs tools through uv"\nstatus: decided\nbasis: not checked\nkey: ci.runner\n'
        'src: {by: codex, at: "2026-12-10T00:00:00Z"}',
        "Use uv in CI", [("Decision", "uv."), ("Context", "x"), ("Rejected", "- pip: slow"), ("Consequences", "- x")],
        ["- related [Run python through uv](../lessons/run-python-through-uv.md#lesson) - the rule it rests on"]))
    run([sys.executable, "-I", str(ws / "_tools/index.py"), "decisions"], ws, check=True)
    commit_all(ws)
    code, out = archive(ws, "lessons/run-python-through-uv.md")
    assert code == 0 and "archived lessons/run-python-through-uv.md as reverted" in out, out
    moved = ws / "lessons/_archive/run-python-through-uv.md"
    assert "status: reverted" in moved.read_text(encoding="utf-8")
    assert "](../../decisions/integer-cents-for-money.md)" in moved.read_text(encoding="utf-8"), "its own links follow it"
    assert "](../lessons/_archive/run-python-through-uv.md#lesson)" in (ws / "decisions/use-uv-in-ci.md").read_text(encoding="utf-8")
    assert "](../lessons/_archive/run-python-through-uv.md)" in (ws / "decisions/integer-cents-for-money.md").read_text(encoding="utf-8")
    assert "run-python-through-uv" not in (ws / "lessons/_index.md").read_text(encoding="utf-8"), "the index skips _archive/"
    assert status_of(ws) == [" D lessons/run-python-through-uv.md", " M decisions/integer-cents-for-money.md",
                             " M decisions/use-uv-in-ci.md", " M lessons/_index.md",
                             "?? lessons/_archive/run-python-through-uv.md"], status_of(ws)
    assert run([sys.executable, "-I", str(ws / "_tools/links.py")], ws).returncode == 0
    code, out = lint(ws)
    assert code == 0, out


def test_archive_rewrites_archived_referrers_and_self_links():
    ws = fresh()
    path = ws / "decisions/integer-cents-for-money.md"
    path.write_text(path.read_text(encoding="utf-8").replace(
        "## Links\n", "## Links\n- related [Integer cents for money](integer-cents-for-money.md#context) - itself\n"), encoding="utf-8")
    old = ws / "lessons/_archive/use-pip-directly.md"
    old.write_text(old.read_text(encoding="utf-8").rstrip("\n") +
                   "\n- related [Integer cents for money](../../decisions/integer-cents-for-money.md) - same era\n", encoding="utf-8")
    commit_all(ws)
    code, out = archive(ws, "decisions/integer-cents-for-money.md", "--dead")
    assert code == 0 and "rewrote 1 link in lessons/_archive/use-pip-directly.md" in out, out
    assert "](../../decisions/_archive/integer-cents-for-money.md)" in old.read_text(encoding="utf-8"), "re-verify V3 F13"
    moved = (ws / "decisions/_archive/integer-cents-for-money.md").read_text(encoding="utf-8")
    assert "](integer-cents-for-money.md#context) - itself" in moved, "a self link still resolves (re-verify V3 F14)"


def test_archive_refuses_a_record_named_in_inputs():
    ws = fresh()
    stage = ws / "01_build/CONTEXT.md"
    stage.write_text(stage.read_text(encoding="utf-8").replace(
        "## Inputs\n", "## Inputs\n- Reference (every run): `../decisions/integer-cents-for-money.md`\n"), encoding="utf-8")
    commit_all(ws)
    code, out = archive(ws, "decisions/integer-cents-for-money.md", "--dead")
    assert code == 1 and "01_build/CONTEXT.md: lists decisions/integer-cents-for-money.md in its Inputs" in out, out
    assert not status_of(ws), "nothing changed"
    assert run([sys.executable, "-I", str(ws / "_tools/links.py")], ws).returncode == 0


def test_archive_dead_decision_and_refusals():
    ws = fresh()
    code, out = archive(ws, "decisions/integer-cents-for-money.md")
    assert code == 1 and "reverted is not a status of type decision" in out and not status_of(ws), out
    code, out = archive(ws, "lessons/_archive/use-pip-directly.md")
    assert code == 1 and "already in _archive/" in out, out
    write(ws, "lessons/_archive/run-python-through-uv.md", "taken\n")
    commit_all(ws)
    code, out = archive(ws, "lessons/run-python-through-uv.md")
    assert code == 1 and "already exists; nothing changed" in out and not status_of(ws), out
    write(ws, "decisions/notes-page.md", "---\nconsumes: [../lessons/run-python-through-uv.md]\n---\n# Notes\n")
    commit_all(ws)
    (ws / "lessons/_archive/run-python-through-uv.md").unlink()
    commit_all(ws)
    code, out = archive(ws, "lessons/run-python-through-uv.md")
    assert code == 1 and "other than by a markdown link" in out and not status_of(ws), out
    code, out = archive(ws, "decisions/integer-cents-for-money.md", "--dead")
    assert code == 0 and "as dead" in out, out
    assert "status: dead" in (ws / "decisions/_archive/integer-cents-for-money.md").read_text(encoding="utf-8")
    assert run(["git", "log", "-1", "--format=%s"], ws, check=True).stdout.strip() == "samples", "archive.py never commits"


# ---------------------------------------------------------------- the repository

def test_tools_copies_are_current():
    copies = sorted((DEV / "_tools").glob("*.py"))
    if not copies:
        skip("dev/_tools/ has no script copies yet (plan WP5)")
    for f in sorted((FORK / "scripts").glob("*.py")):
        copy = DEV / "_tools" / f.name
        assert copy.is_file() and copy.read_bytes() == f.read_bytes(), f"dev/_tools/{f.name} differs from scripts/{f.name} (N4)"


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
