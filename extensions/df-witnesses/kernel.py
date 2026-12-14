"""Version 1 software controls on fixed assignments only. No search or result grading."""
import hashlib
import json
from math import isqrt
import re
import sys

# Private test harness routes to one of these operations. These IDs do not hide code.
OPS = (
    "9140405dd53bf5d2f1eaf0587d6a10c2",
    "fe9c6af02b0b05ac0c003395303d2fc3",
    "f9eb76f39c4f2e9c6b2b826e02ae000b",
    "b407cf49a0554c5f9f45d5dafc73242a",
    "90fbc9c2f3288adc75bf530931d5a643",
)


def wire(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode("ascii")


def require(test):
    if not test:
        raise ValueError("invalid fixture")


def bits(row, n):
    require(type(row) is list and len(row) == n and
            all(type(v) is int and v in (0, 1) for v in row))


def colour(v, variant):
    # For each z, y is determined by x. The bound on z² is 2*n.
    n = len(v)
    require(1 <= n <= 16)
    bits(v, n)
    hits = []
    for z in range(1, isqrt(2*n)+1):
        total = z*z
        for x in range(max(1, total-n), total//2+1):
            y = total-x
            if variant == 1 and x == y == z:
                continue
            if variant == 2 and len({x, y, z}) != 3:
                continue
            if v[x-1] == v[y-1] == v[z-1]:
                hits.append([x, y, z])
    return sorted(hits)


def grid(v, fourth):
    n = len(v)
    require(1 <= n <= 6)
    for row in v:
        bits(row, n)
    # Intersect row bitsets. The low bit denotes column 0.
    rows = [sum(bit << c for c, bit in enumerate(row)) for row in v]
    hits = []
    for r, row in enumerate(rows):
        for d in range(1, n-r):
            anchors = row & (row >> d) & rows[r+d]
            if fourth:
                anchors &= rows[r+d] >> d
            while anchors:
                flag = anchors & -anchors
                hits.append([r, flag.bit_length()-1, d])
                anchors ^= flag
    return sorted(hits)


def inspect(op, value):
    require(type(op) is str and op in OPS and type(value) is list)
    index = OPS.index(op)
    return colour(value, index) if index < 3 else grid(value, index == 4)


def transform(data):
    require(type(data) is bytes and 1 <= len(data) <= 32768)
    batch = json.loads(data)
    require(wire(batch) == data and type(batch) is list and 1 <= len(batch) <= 128)
    seen = set()
    responses = []
    for item in batch:
        require(type(item) is dict and item.keys() == {"op", "tag", "value"})
        tag = item["tag"]
        require(type(tag) is str and re.fullmatch("[a-f0-9]{48}", tag) and tag not in seen)
        seen.add(tag)
        responses.append({"tag": tag, "request": hashlib.sha256(wire(item)).hexdigest(),
                          "hits": inspect(item["op"], item["value"])})
    return wire(responses)


if __name__ == "__main__":
    try:
        out = transform(sys.stdin.buffer.read(32769))
    except (ValueError, RecursionError, OverflowError, TypeError):
        raise SystemExit(2) from None
    sys.stdout.buffer.write(out)
