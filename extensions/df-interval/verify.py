"""Verify a trusted local copy, then run generated controls in a disposable directory."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent / "df-lab"
BASE = "1c9a09f873030d88891865ebd44c7a4127fe76c313e4bebd4683ac7f51dfd5af"
PARENT = "fc18d12d7f2981af8aee13af464065bb820f3dd8"
SCOPE = "historical inventory and synthetic tests only"
FILES = frozenset("""
.gitattributes .gitignore README.md verify.py
engine/__init__.py engine/contract.py engine/journal.py
exercise.py test_engine.py learning.py test_learning.py
history/report.py history/test_report.py history/HISTORY.md
""".split())
GENERATED = frozenset("""
protocol.json synthetic/results.json synthetic/coop.sqlite synthetic/fixed.sqlite synthetic/stop.sqlite
""".split())


def check(ok, note):
    if not ok:
        raise ValueError(note)


def unique(pairs):
    value = dict(pairs)
    check(len(value) == len(pairs), "duplicate field")
    return value


def inventory(folder, pin=None, *, lab=False, allow_generated=False):
    path = folder / "MANIFEST.json"
    check(not folder.is_symlink() and not path.is_symlink(), "unexpected link")
    content = path.read_bytes()
    fingerprint = sha256(content).hexdigest()
    if pin is not None:
        check(fingerprint == pin, "manifest mismatch")
    spec = json.loads(content, object_pairs_hook=unique)
    if lab:
        check(fingerprint == BASE, "unexpected parent lab")
    else:
        check(set(spec) == {"schema", "base", "parent_lab", "scope", "files"} and
              spec["schema"] == "interval-pack/1" and spec["base"] == PARENT and
              spec["parent_lab"] == BASE and spec["scope"] == SCOPE and
              set(spec["files"]) == FILES, "unexpected extension inventory")
    data = {}
    for file in folder.rglob("*"):
        check(not file.is_symlink(), "unexpected link")
        name = file.relative_to(folder).as_posix()
        if file.is_dir() or name == "MANIFEST.json":
            continue
        if allow_generated and not lab and name in GENERATED:
            continue
        check(file.is_file() and name in spec["files"], "unexpected extension file")
        data[name] = sha256(file.read_bytes()).hexdigest()
    check(data == spec["files"], "extension inventory differs")
    return fingerprint, sorted(data)


def process(root, *args):
    env = {k:os.environ[k] for k in ("SystemRoot","SystemDrive","WINDIR","COMSPEC","PATHEXT",
                                     "PATH","TEMP","TMP","TMPDIR","LANG") if k in os.environ}
    r = subprocess.run([sys.executable, "-I", "-B", *args], cwd=root, capture_output=True,
                       stdin=subprocess.DEVNULL, env=env, timeout=180)
    check(r.returncode == 0, str(args)+" failed "+r.stderr[-800:].decode(errors="replace"))
    return r


def suites(root):
    tests = {}
    for path, count in (("test_engine.py",25), ("test_learning.py",12), ("history/test_report.py",15)):
        # Discovery adds only the vetted history directory when isolated mode omits script paths.
        args = ("-m","unittest","discover","-s","history","-p","test_report.py") if "/" in path else (path,)
        proc = process(root, *args)
        out = (proc.stderr + proc.stdout).decode(errors="replace")
        ran = re.search(r"Ran (\d+) tests?", out)
        check(ran and int(ran[1]) == count and "skipped" not in out and re.search(r"\nOK\s*$",out), path)
        tests[path] = count
    return tests


def verify():
    check(sys.version_info >= (3,11), "Python 3.11 or later required")
    first, files = inventory(HERE, allow_generated=True)
    _, prior = inventory(LAB, BASE, lab=True)
    with TemporaryDirectory() as td:
        root = Path(td) / "df-interval"
        parent = root.parent / "df-lab"
        for src, target, names in ((HERE,root,files), (LAB,parent,prior)):
            for name in names + ["MANIFEST.json"]:
                (target/name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src/name, target/name)
        inventory(root, first)
        inventory(parent, BASE, lab=True)
        process(root, "history/report.py", "--check")
        process(root, "exercise.py", "freeze")
        tests = suites(root)
        process(root, "exercise.py", "exercise")
        trial = json.loads((root/"synthetic/results.json").read_bytes())
        skill = json.loads(process(root, "learning.py").stdout)
        check(skill["assessment"]["confirmation"]["changes"]["loss"] == 2
              and skill["prompt_change"] is False, "forecast controls")
        check(trial["same_ordered_outputs"] == 48 and trial["sharing"]["report"]["dispatches"] == 44
              and trial["cap"]["stop"]["in_flight"] == 2 and trial["admitted"] is False
              and trial["dependency_count"] == 1 and trial["independent_pairs"] == 0
              and trial["original_cases_solved"] == 0 and trial["external_cost"] == 0, "synthetic replay")
        result = {k:trial[k] for k in ("registered","same_ordered_outputs","recipient_claims",
                  "recipient_modelled_cost","total_both_peer_cost","dependency_count","independent_pairs","admitted")}
        inventory(root, first, allow_generated=True)
        inventory(parent, BASE, lab=True)
    inventory(HERE, first, allow_generated=True)
    inventory(LAB, BASE, lab=True)
    print(json.dumps(dict(manifest=first, tests=tests, total=sum(tests.values()), synthetic=result), sort_keys=True))


if __name__ == "__main__":
    verify()
