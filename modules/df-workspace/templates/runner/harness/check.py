"""Check local transport integrity. Verify the external release digest first."""
from pathlib import Path
from hashlib import sha256
import json
import stat
import sys


def need(ok):
    if not ok:
        raise ValueError("Unexpected workspace member")


def checked(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size <= 2**21)
    return path.read_bytes()


def verify():
    root = Path(__file__).resolve().parent.parent
    raw = checked(root / "WORKSPACE.json")
    meta = json.loads(raw)
    need(meta["schema"] == "df.workspace/1" and meta["role"] in ("runner", "builder"))
    files = dict(meta["files"])
    entries = set(files) | {"WORKSPACE.json"}
    for p in root.rglob("*"):
        k = p.relative_to(root).as_posix()
        st = p.lstat()
        need(not getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        need(not stat.S_ISLNK(st.st_mode))
        if stat.S_ISDIR(st.st_mode):
            need(any(name.startswith(k + "/") for name in files))
        else:
            need(k in entries)
            entries.remove(k)
            if k != "WORKSPACE.json":
                need(sha256(checked(p)).hexdigest() == files[k])
    need(not entries)
    folder = root / "domain-packs" / meta["pack"]
    def read_table(name, fields):
        data = [json.loads(line) for line in checked(folder / name).splitlines()]
        need(all(set(row) == fields for row in data))
        ids = {row["id"] for row in data}
        need(len(ids) == len(data) == 600 and "K3" in ids)
        return ids
    need(read_table("pool.jsonl", {"id", "name"}) == read_table("clusters.jsonl", {"id", "family"}))
    return {"role": meta["role"], "digest": sha256(raw).hexdigest(), "count": 600, "jobs": 0}


if __name__ == "__main__":
    try:
        need(len(sys.argv) == 1)
        print(json.dumps(verify()))
    except Exception:
        sys.exit("workspace held")
