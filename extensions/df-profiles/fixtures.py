"""Generated controls for the profile engine. No input file, tuning or case selector."""
from itertools import product
from math import comb
from edges import check

KINDS = ("dense", "block")
PAIRS = ((2, 3), (1, 3, 2), (3, 4), (4, 3, 1), (2, 3, 4))
LARGE = ((10,), (5, 5, 5), (7, 6, 7))


def require(condition):
    if not condition:
        raise ValueError("profile control failed")


def examples(blocks):
    points = list(product(*(range(1 + b) for b in blocks)))
    n = sum(blocks)
    tables = ["0" * (len(points) - 1) + "1", "0" + "1" * (len(points) - 1)]
    tables.append("".join(str(int(2 * sum(p) > n)) for p in points))
    # A function with a predictable spectrum that ignores all but the first block.
    if len(blocks) > 1:
        tables.append("".join(str(int(p[0] == blocks[0])) for p in points))
    else:
        tables.append("0" * len(points))
    require(len(set(tables)) == 4)
    return {"blocks": list(blocks), "tables": tables}


def expand(blocks, bits):
    n = sum(blocks)
    require(5 <= n <= 9)
    table = 0
    for x in range(1 << n):
        index = offset = 0
        for b in blocks:
            index = index * (1 + b) + ((x >> offset) & ((1 << b) - 1)).bit_count()
            offset += b
        if bits[index] == "1":
            table |= 1 << x
    return format(table, f"0{(1 << n) // 4}x")


def suite():
    for n in (1, 3):
        yield "dense", {"mode": "all", "dimension": n}
    for blocks in PAIRS + LARGE:
        task = examples(blocks)
        yield "block", task
        if blocks in PAIRS:
            yield "dense", {"dimension": sum(blocks), "mode": "specified",
                            "tables": [expand(blocks, t) for t in task["tables"]]}


def analytic(n, active):
    """AND on active bits. Each ignored bit doubles every surviving amplitude."""
    if active == 0:
        return [4**n] + [0]*n
    return [4**(n-active) * ((2**active - 2)**2 if k == 0 else 4 * comb(active, k))
            for k in range(n+1)]


def controls(task, result):
    """Third check. Uses algebra and counts, with no calls to either implementation."""
    n = task.get("dimension") or sum(task["blocks"])
    require(n != 4 and result["denominator"] == 4**n)
    m = {r["table"]: r["mass"] for r in result["rows"]}
    require(len(m) == len(result["rows"]))
    for row in result['rows']:
        check(task, row)
    for levels in m.values():
        require(len(levels) == n+1 and sum(levels) == 4**n and
                all(type(k) is int and k >= 0 for k in levels))
    peak = max(sum(v[2:]) for v in m.values())
    require(peak == result["tail_peak"] and result["maximizers"] ==
            sorted(k for k, v in m.items() if sum(v[2:]) == peak))
    if task.get("mode") == "all":
        require(len(m) == {1: 3, 3: 20}[n] and peak == {1: 0, 3: 16}[n])
        require(sum(a[0] == 4**n for a in m.values()) == 2)
    else:
        a, b, majority, c = task["tables"]
        require(set(m) == set(task["tables"]) and m[a] == m[b] == analytic(n, n))
        blocks = task.get("blocks") or next(x for x in PAIRS if sum(x) == n)
        require(m[c] == analytic(n, blocks[0] if len(blocks) > 1 else 0))
        # Majority is itself invariant under every permutation of the input bits.
        imbalance = sum((1 if 2*k <= n else -1)*comb(n, k) for k in range(n+1))
        require(m[majority][0] == imbalance**2)
        if n % 2:
            require(all(v == 0 for v in m[majority][::2]))
        require(sum(m[a][2:]) > sum(m[a][2:5]))
    return True


def crosscheck(results):
    rows = list(suite())
    require(len(results) == len(rows) == 15)
    for (_, task), result in zip(rows, results, strict=True):
        controls(task, result)
    for i, blocks in enumerate(PAIRS):
        compact, expanded = results[2+2*i:4+2*i]
        convert = lambda k: expand(blocks, k)
        require({convert(r["table"]): r["mass"] for r in compact["rows"]} ==
                {r["table"]: r["mass"] for r in expanded["rows"]})
        require(compact["tail_peak"] == expanded["tail_peak"] and
                sorted(map(convert, compact["maximizers"])) == expanded["maximizers"])
    return {"paired_tables": 4*len(PAIRS), "paired_dimensions": [sum(x) for x in PAIRS],
            "supplied_large_tables": 4*len(LARGE), "exhaustive_tables": 23,
            "profiles_including_paired_encodings": sum(len(x["rows"]) for x in results)}
