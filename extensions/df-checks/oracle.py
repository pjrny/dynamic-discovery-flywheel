"""Independent exhaustive answers for four small synthetic input domains."""

from fractions import Fraction
from itertools import combinations, groupby, product


def _require(condition):
    if not condition:
        raise ValueError("outside synthetic reference domain")


def _integer(x, low, high=None):
    return type(x) is int and x >= low and (high is None or x <= high)


def _rectangle(a, b, k):
    _require(_integer(a, 1, 20) and _integer(b, 1, 20) and _integer(k, 1, 30))
    # Along the cheaper axis, the first k+2 points (other coordinate 1)
    # have distinct keys below any key outside this box. This covers both
    # every tie at rank k and the next strictly greater key.
    axis = range(1, k + 3)
    points = sorted((a*i*i + b*j*j, i, j) for i in axis for j in axis)
    cutoff = points[k - 1][0]
    groups = []
    for key, tied in groupby(points, key=lambda point: point[0]):
        if key > cutoff:
            return {"a": a, "b": b, "k": k, "cutoff": cutoff,
                    "next": key, "groups": groups}
        pairs = [[i, j] for _, i, j in tied]
        groups.append([key, len(pairs), pairs])
    raise AssertionError("box missing first excluded key")


def _orders(n, edges):
    _require(_integer(n, 1, 8) and type(edges) is list and len(edges) <= n*(n-1)//2)
    vertices = range(n)
    out = [set() for _ in vertices]
    for edge in edges:
        _require(type(edge) is list and len(edge) == 2
                 and all(_integer(v, 0, n-1) for v in edge))
        x, y = edge
        _require(x != y and y not in out[x])
        out[x].add(y)

    reach = []
    for start in vertices:
        seen = set()
        pending = list(out[start])
        while pending:
            v = pending.pop()
            _require(v != start)
            if v not in seen:
                seen.add(v)
                pending.extend(out[v])
        reach.append(seen)

    def mask(items):
        return sum(1 << v for v in items)

    pairs = []
    counts = [0] * (n + 1)
    for size in range(n + 1):
        for subset in combinations(vertices, size):
            chosen = set(subset)
            if any(reach[v] & chosen for v in chosen):
                continue
            below = {v for v in vertices if v in chosen or reach[v] & chosen}
            pairs.append([mask(chosen), mask(below)])
            counts[size] += 1
    return {"pairs": sorted(pairs), "counts": counts}


def _greedy(seed, cap, terms):
    _require(type(seed) is list and len(seed) in (2, 3)
             and _integer(cap, 1, 90) and _integer(terms, len(seed), 17))
    _require(all(_integer(x, 0, cap) for x in seed) and seed == sorted(set(seed)))

    def admissible(values):
        return all(y-x != z-y for x, y, z in combinations(values, 3))

    _require(admissible(seed))
    prefix = seed.copy()
    for candidate in range(seed[-1] + 1, cap + 1):
        if len(prefix) == terms:
            break
        if admissible(prefix + [candidate]):
            prefix.append(candidate)
    full = len(prefix) == terms
    return {"prefix": prefix, "through": prefix[-1] if full else cap,
            "stop": "terms" if full else "cap"}


def _censor(trials, cells):
    _require(_integer(trials, 1, 12) and type(cells) is list and 1 <= len(cells) <= 5)
    rows = []
    previous = 0
    for row in cells:
        _require(type(row) is list and len(row) == 5
                 and all(_integer(x, 0) for x in row))
        p, q, yes, no, capped = row
        _require(p > 0 and q > 0 and yes + no + capped == trials)
        axis = Fraction(p, q)
        _require(axis > previous)
        previous = axis
        # Each binary string is one possible completion of the capped trials.
        totals = [yes + sum(bits) for bits in product((0, 1), repeat=capped)]
        decided = yes + no
        rows.append({
            "axis": list(axis.as_integer_ratio()),
            "yes": yes, "no": no, "capped": capped, "decided": decided,
            "observed": list(Fraction(yes, decided).as_integer_ratio()) if decided else None,
            "lower": list(Fraction(min(totals), trials).as_integer_ratio()),
            "upper": list(Fraction(max(totals), trials).as_integer_ratio()),
        })
    return {"trials": trials, "cells": rows}


_DOMAINS = {
    "rectangle": (("a", "b", "k"), _rectangle),
    "orders": (("n", "edges"), _orders),
    "greedy": (("seed", "cap", "terms"), _greedy),
    "censor": (("trials", "cells"), _censor),
}


def reference(kind: str, args: dict) -> dict:
    """Return a deterministic, JSON-ready answer without modifying the input."""
    _require(type(kind) is str and kind in _DOMAINS and type(args) is dict)
    keys, solve = _DOMAINS[kind]
    _require(args.keys() == set(keys))
    return solve(*(args[key] for key in keys))
