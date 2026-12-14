"""One trusted structural reviewer. One bounded frame in, one answer out."""
import json
import re
import sys

HEX = re.compile("[0-9a-f]{32}")
RULES = {
    "scope": "paper_forensics",
    "analysis": "analytics",
    "verify": "verifier",
    "method": "methods",
    "policy": "governance",
    "assumptions": "governance",
    "units": "taxonomy",
    "unknown": "hold",
}


def check(ok):
    if not ok:
        raise ValueError("frame")


def unique(pairs):
    check(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def handle(x):
    return type(x) is str and HEX.fullmatch(x)


def answer(raw):
    check(len(raw) <= 8192)
    frame = json.loads(raw.decode("ascii"), object_pairs_hook=unique)
    check(type(frame) is dict and set(frame) == {"request", "role", "data"})
    check(handle(frame["request"]))
    role, data = frame["role"], frame["data"]
    if role in ("cover", "reuse"):
        check(type(data) is dict and set(data) == {"left", "arcs"})
        left, arcs = data["left"], data["arcs"]
        check(type(left) is list and 1 <= len(left) <= 12)
        check(all(handle(x) for x in left) and len(set(left)) == len(left))
        check(type(arcs) is list and len(arcs) <= 24)
        sources, targets = set(), set()
        for arc in arcs:
            check(type(arc) is list and len(arc) == 2 and all(handle(x) for x in arc))
            check(arc[0] in left and arc[1] not in left and arc[0] not in sources)
            sources.add(arc[0])
            targets.add(arc[1])
        if role == "cover":
            decision = "complete" if sources == set(left) else "incomplete"
        else:
            check(sources == set(left))
            decision = "shared" if len(targets) < len(sources) else "unlinked"
    else:
        check(role in ("triage", "check"))
        check(type(data) is dict and set(data) == {"topic"})
        decision = RULES[data["topic"]]
    return {"request": frame["request"], "answer": decision}


if __name__ == "__main__":
    try:
        result = answer(sys.stdin.buffer.read(8193))
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))
    except Exception:
        sys.exit(2)
