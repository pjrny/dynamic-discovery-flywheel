"""Standalone read-only verifier for the exact DFv1 coordinator pack, edition 1.0.0."""
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from collections import Counter

ANCHOR = "e4b674eb5039c172e7956b70c5a28fb9615113ba51668a10a6b1f5e5e1959c21"
LIMIT = 4 * 1024 * 1024
FILES = {"assumptions.json", "backprop_spec.json", "pool.jsonl", "clusters.jsonl",
         "controls/index.json", "evaluators/index.json"}


def require(ok):
    if not ok:
        raise ValueError("hold")


def check_path(path, folder=False):
    info = path.lstat()
    require(not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    if folder:
        require(stat.S_ISDIR(info.st_mode))
    else:
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT)


def content(path, pin):
    check_path(path)
    with path.open("rb") as handle:
        raw = handle.read(LIMIT + 1)
    require(len(raw) <= LIMIT and hashlib.sha256(raw).hexdigest() == pin)
    return raw


def verify(path):
    root = Path(os.path.abspath(path))
    require(root.name)
    for parent in reversed(root.parents):
        check_path(parent, True)
    for part in ("", "controls", "evaluators"):
        location = root / part
        check_path(location, True)
        expected = {"index.json"} if part else {"pack.json", *(k.split("/")[0] for k in FILES)}
        require({p.name for p in location.iterdir()} == expected)
    manifest = json.loads(content(root / "pack.json", ANCHOR))
    require(set(manifest["files"]) == FILES)
    data = {k: content(root / k, h) for k, h in manifest["files"].items()}
    require(json.loads(data["evaluators/index.json"])["allowed"] == [])
    require(json.loads(data["controls/index.json"])["certified"] == [])
    rows, clusters = ([json.loads(r) for r in data[name + ".jsonl"].splitlines()]
                      for name in ("pool", "clusters"))
    ids = lambda seq: {str(r["id"]) for r in seq}
    require(ids(rows) == ids(clusters) and len(ids(rows)) == len(rows) == len(clusters) == 600)
    summary = {"cases": len(rows), "family": Counter(r["family"] for r in clusters),
               "tier": Counter(r["tier"] for r in rows),
               "availability": Counter(r["evaluator_status"] for r in clusters)}
    require(summary == manifest["summary"])
    return dict(schema="df.domain-receipt/1", domain=manifest["name"], manifest=ANCHOR,
                original=manifest["base"]["commit"], summary=summary, executable=0, graded=0,
                jobs=0, automatic=False)


if __name__ == "__main__":
    try:
        require(len(sys.argv) == 2)
        print(json.dumps(verify(sys.argv[1]), sort_keys=True, separators=(",", ":")))
    except (ValueError, OSError, TypeError, KeyError):
        print('{"state":"hold","dispatch":false}', file=sys.stderr)
        sys.exit(2)
