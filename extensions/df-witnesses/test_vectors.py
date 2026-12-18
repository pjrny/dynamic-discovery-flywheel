"""Generated software examples, CPython 3.12 standard library."""
from pathlib import Path
import json
import sys

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
from kernel import OPS, inspect, wire, require as need
from oracle import oracle

NAMES = ("mono.all.v1", "mono.except_diagonal.v1", "mono.distinct.v1",
         "grid.corner.v1", "grid.square.v1")


def cases(vectors):
    """Add one deterministic metamorphic check per hand-authored assignment."""
    need(type(vectors) is list and 1 <= len(vectors) <= 64)
    rows = []
    names = set()
    for row in vectors:
        need(type(row) is dict and row.keys() == {"name", "profile", "payload", "expected"})
        name, profile, v, hits = (row[k] for k in ("name", "profile", "payload", "expected"))
        need(type(name) is str and name.isascii() and name.isidentifier() and name not in names)
        names.add(name)
        need(wire(oracle(profile, v)) == wire(hits))
        rows.append(row)
        if profile.startswith("mono."):
            other, mapped = [1-x for x in v], hits
        else:
            other = [list(r) for r in zip(*v, strict=True)]
            mapped = sorted([c,r,d] for r,c,d in hits)
        need(wire(oracle(profile, other)) == wire(mapped))
        rows.append(dict(name=name+".transform", profile=profile, payload=other, expected=mapped))
    need(all({bool(r["expected"]) for r in vectors if r["profile"] == p} == {True, False} for p in NAMES))
    # A grid can be its own transpose. Keep one packet for each unique operation and value.
    unique = {}
    for row in rows:
        key = wire([row["profile"], row["payload"]])
        old = unique.setdefault(key, row)
        need(wire(old["expected"]) == wire(row["expected"]))
    return list(unique.values())


def extremes():
    # Explicit coordinates for monochromatic vectors at the largest permitted length.
    endpoints = [[1,3,2],[2,2,2], [1,8,3],[2,7,3],[3,6,3],[4,5,3],
                 [1,15,4],[2,14,4],[3,13,4],[4,12,4],[5,11,4],[6,10,4],[7,9,4],[8,8,4],
                 [9,16,5],[10,15,5],[11,14,5],[12,13,5]]
    drop = [[], [[2,2,2]], [[2,2,2],[3,6,3],[4,12,4],[8,8,4]]]
    for i, rejected in enumerate(drop):
        yield dict(name="full_vector_"+str(i), profile=NAMES[i], payload=[1]*16,
                   expected=sorted(t for t in endpoints if t not in rejected))
    four = [[int(r in (0,5) and c in (0,5)) for c in range(6)] for r in range(6)]
    for i in (3,4):
        yield dict(name="full_span_"+str(i), profile=NAMES[i], payload=four, expected=[[0,0,5]])


def main():
    need(len(sys.argv) == 1)
    op = dict(zip(NAMES, OPS, strict=True))
    vectors = json.loads((D/"fixtures.json").read_bytes()) + list(extremes())
    rows = cases(vectors)
    need(len(rows) == 58 and len(vectors) == 35)
    for row in rows:
        actual = inspect(op[row["profile"]], row["payload"])
        need(wire(actual) == wire(row["expected"]))
    rejected = 0
    for name in NAMES:
        for v in ([], [True], [[True]], None):
            for fn, key in ((inspect, op[name]), (oracle, name)):
                try:
                    fn(key, v)
                except ValueError:
                    rejected += 1
                else:
                    raise ValueError("unexpected success")
    print(json.dumps(dict(kind="generated", passed=len(rows), profiles=len(NAMES),
                          rejected=rejected, admissions=0, scientific_q=None)))


if __name__ == "__main__":
    main()
