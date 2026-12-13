"""Small deterministic intake controls. All conclusions concern only the supplied finite fixtures."""
from itertools import combinations

from .predicates import require

WEIGHTS = (1, 3, 4, 6)
UNRESOLVED = ("unknown", "timeout", "error", "not_run")


def solver_check(target, status, objective=None, witness=None):
    """Minimize how many distinct weights are needed to make the exact sum."""
    require(type(target) is int and 0 <= target <= sum(WEIGHTS))
    require(status in (*UNRESOLVED, "optimal", "feasible", "infeasible"))
    if status in UNRESOLVED:
        return "unresolved"
    optimum = next((n for n in range(len(WEIGHTS) + 1)
                    if any(sum(c) == target for c in combinations(WEIGHTS, n))), None)
    if status == "infeasible":
        valid = optimum is None and objective is None and witness is None
        return "checked_infeasible" if valid else "conflict"
    if type(objective) is not int or type(witness) is not tuple:
        return "missing_certificate"
    if (not all(type(w) is int and w in WEIGHTS for w in witness) or
            len(set(witness)) != len(witness) or len(witness) != objective or sum(witness) != target):
        return "conflict"
    if status == "feasible":
        return "checked_feasible"
    return "checked_optimum" if objective == optimum else "conflict"


def sequence_check(values, direction):
    """Verify all neighboring transitions against a predeclared strict direction."""
    require(direction in ("increasing", "decreasing"))
    require(type(values) is tuple and 2 <= len(values) <= 32 and all(type(x) is int for x in values))
    for i, (a, b) in enumerate(zip(values, values[1:])):
        if (a >= b if direction == "increasing" else a <= b):
            return {"holds": False, "first_bad_pair": [i, i + 1]}
    return {"holds": True, "first_bad_pair": None}


def coverage(lo, hi, segments):
    """Each inclusive segment contains one computed square per position."""
    require(type(lo) is int and type(hi) is int and 0 <= lo <= hi <= 128)
    require(type(segments) is tuple and len(segments) <= 129)
    seen = set()
    for row in segments:
        require(type(row) is tuple and len(row) == 3)
        first, last, values = row
        require(type(first) is int and type(last) is int and lo <= first <= last <= hi)
        require(type(values) is tuple and len(values) == last - first + 1)
        for i, value in enumerate(values, first):
            require(i not in seen and type(value) is int and value == i * i)
            seen.add(i)
    missing = sorted(set(range(lo, hi + 1)) - seen)
    return {"complete": not missing, "checked": len(seen), "missing": missing}


def movement(claim, before=None, after=None):
    """Fixed objective is squared error against zero on the same ordered coordinates."""
    require(claim in ("flat", "better", "worse", None))
    if before is None or after is None:
        return {"observed": None, "claim_agrees": None, "state": "missing_measurements"}
    require(type(before) is type(after) is tuple and len(before) == len(after) and 1 <= len(before) <= 32)
    require(all(type(x) is int and abs(x) <= 1000 for x in (*before, *after)))
    old, new = (sum(x * x for x in row) for row in (before, after))
    observed = "flat" if old == new else ("better" if old > new else "worse")
    return {"observed": observed, "objective": [old, new], "identical_vectors": before == after,
            "claim_agrees": None if claim is None else observed == claim, "state": "measured"}


def graph_scope(size, edges):
    """Canonical simple undirected graph including isolated vertices."""
    require(type(size) is int and 1 <= size <= 8 and type(edges) is tuple and len(edges) <= 28)
    normalized = set()
    for edge in edges:
        require(type(edge) is tuple and len(edge) == 2 and all(type(v) is int and 0 <= v < size for v in edge))
        u, v = sorted(edge)
        require(u != v and (u, v) not in normalized)
        normalized.add((u, v))
    return size, tuple(sorted(normalized))


def independence_number(size, edges):
    """Maximum independent set size by exhaustive subset search."""
    size, normalized = graph_scope(size, edges)
    for n in range(size, 0, -1):
        for subset in combinations(range(size), n):
            if all(u not in subset or v not in subset for u, v in normalized):
                return n


def scope_check(required, evaluated):
    need, used = graph_scope(*required), graph_scope(*evaluated)
    return {"exact_scope": need == used, "required_optimum": independence_number(*need),
            "evaluated_optimum": independence_number(*used)}
