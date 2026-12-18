"""Single-order exact witnesses via incompatible orientations and acyclic covers."""
from itertools import combinations, permutations
from time import monotonic


class Uncertified(ValueError):
    """Incomplete search. No decision about the order follows."""


class _Budget:
    def __init__(self):
        self.remaining = 12_000
        self.deadline = monotonic() + 1.0

    def visit(self):
        if self.remaining <= 0 or monotonic() >= self.deadline:
            raise Uncertified("search budget exhausted")
        self.remaining -= 1


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _fields(obj, *names):
    _require(type(obj) is dict and len(obj) == len(names) and
             all(k in obj for k in names), "invalid fields")


def _array(obj, count):
    _require(type(obj) is list and len(obj) == count, "invalid array size")


def _labels(items, count, vertices):
    _array(items, count)
    _require(all(type(x) is int and x in vertices for x in items)
             and len(set(items)) == count, "invalid or repeated label")


def _parse(payload):
    _fields(payload, "n", "lt")
    n, lt = payload["n"], payload["lt"]
    _require(type(n) is int and n in (7, 8), "expected 7 or 8 points")
    _require(type(lt) is list and len(lt) <= n * (n-1) // 2, "relation size")
    vertices = tuple(range(n))
    order = set()
    for edge in lt:
        _labels(edge, 2, vertices)
        a, b = edge
        _require((a, b) not in order and (b, a) not in order, "duplicate or reverse edge")
        order.add((a, b))
    _require(all((a, d) in order for a, b in order for c, d in order if b == c),
             "expected a transitively closed strict order")
    return vertices, order


def _obstruction(order, choices, budget):
    # For a<b and c<d on incomparable points, a cycle requires b<=c and d<=a.
    adjacent = {choice: set() for choice in choices}
    for first, second in combinations(choices, 2):
        a, b = first
        c, d = second
        if (b == c or (b, c) in order) and (d == a or (d, a) in order):
            adjacent[first].add(second)
            adjacent[second].add(first)

    best = ()

    def search(selected, candidates):
        nonlocal best
        budget.visit()
        if len(selected) > len(best):
            best = selected
        for i, edge in enumerate(candidates):
            if len(best) == 4 or len(selected) + len(candidates) - i <= len(best):
                break
            search(selected + (edge,), [x for x in candidates[i+1:] if x in adjacent[edge]])

    search((), sorted(choices, key=lambda edge: -len(adjacent[edge])))
    return best


def _add(vertices, relation, edge):
    """Close an acyclic relation after one compatible insertion."""
    a, b = edge
    before = [x for x in vertices if x == a or (x, a) in relation]
    after = [y for y in vertices if y == b or (b, y) in relation]
    return relation | {(x, y) for x in before for y in after}


def _linearize(vertices, relation):
    # Strict predecessors of a are a proper subset of those of b whenever a < b.
    return sorted(vertices, key=lambda b: sum((a, b) in relation for a in vertices))


def _cover(vertices, choices, relations, budget):
    budget.visit()
    selected = None
    best = None
    for a, b in choices:
        if any((a, b) in r for r in relations):
            continue
        slots = [i for i, r in enumerate(relations) if (b, a) not in r]
        if not slots:
            return None
        if best is None or len(slots) < len(best):
            selected, best = (a, b), slots
    if selected is None:
        return [_linearize(vertices, r) for r in relations]
    for i in best:
        trial = relations.copy()
        trial[i] = _add(vertices, relations[i], selected)
        solution = _cover(vertices, choices, trial, budget)
        if solution is not None:
            return solution
    return None


def _proof(vertices, order, budget):
    budget.visit()
    choices = [(a, b) for a, b in permutations(vertices, 2)
               if (a, b) not in order and (b, a) not in order]
    if not choices:
        return dict(dimension=1, realizer=[_linearize(vertices, order)],
                    lower=dict(kind="nonempty"))
    clique = _obstruction(order, choices, budget)
    seeds = [_add(vertices, order, edge) for edge in clique]
    lines = _cover(vertices, choices, seeds, budget)
    if lines is None:
        raise Uncertified("lower and upper bounds did not meet")
    return dict(dimension=len(clique), realizer=lines,
                lower=dict(kind="incompatible", orientations=[list(e) for e in clique]))


def solve(payload):
    vertices, order = _parse(payload)
    budget = _Budget()
    whole = _proof(vertices, order, budget)
    pairs = []
    for removed in combinations(vertices, 2):
        keep = tuple(x for x in vertices if x not in removed)
        residual = _proof(keep, {(a, b) for a, b in order if a in keep and b in keep}, budget)
        drop = whole["dimension"] - residual["dimension"]
        pairs.append(dict(removed=list(removed), residual=residual, drop=drop, qualifies=drop <= 1))
    budget.visit()
    return dict(whole=whole, pairs=pairs, has_removable_pair=any(p["qualifies"] for p in pairs))


def _cyclic(vertices, edges):
    """Independent cycle test. Remove all current sources until no more remain."""
    remaining = set(vertices)
    while remaining:
        sources = remaining - {b for a, b in edges if a in remaining}
        if not sources:
            return True
        remaining -= sources
    return False


def _check(vertices, order, proof):
    _fields(proof, "dimension", "realizer", "lower")
    d, lines, lower = proof["dimension"], proof["realizer"], proof["lower"]
    _require(type(d) is int and 1 <= d <= 4, "dimension")
    _array(lines, d)
    common = set(permutations(vertices, 2))
    seen = set()
    for line in lines:
        _labels(line, len(vertices), vertices)
        _require(tuple(line) not in seen, "duplicate permutation")
        seen.add(tuple(line))
        common.intersection_update(combinations(line, 2))
    _require(common == order, "incorrect intersection")
    if d == 1:
        _fields(lower, "kind")
        _require(lower["kind"] == "nonempty" and vertices, "nonempty order required")
    else:
        _fields(lower, "kind", "orientations")
        _require(lower["kind"] == "incompatible", "lower certificate")
        claims = lower["orientations"]
        _array(claims, d)
        for pair in claims:
            _labels(pair, 2, vertices)
            a, b = pair
            _require((a, b) not in order and (b, a) not in order, "comparable orientation")
        for first, second in combinations(claims, 2):
            _require(_cyclic(vertices, order | {tuple(first), tuple(second)}),
                     "compatible lower-bound orientations")
    return d


def verify(payload, witness):
    """Verify the exact full and residual dimensions without consulting the solver."""
    vertices, order = _parse(payload)
    _fields(witness, "whole", "pairs", "has_removable_pair")
    before = _check(vertices, order, witness["whole"])
    expected = list(combinations(vertices, 2))
    _array(witness["pairs"], len(expected))
    found = False
    for removed, entry in zip(expected, witness["pairs"], strict=True):
        _fields(entry, "removed", "residual", "drop", "qualifies")
        _labels(entry["removed"], 2, vertices)
        _require(tuple(entry["removed"]) == removed, "deletion coverage")
        surviving = tuple(sorted(set(vertices) - set(removed)))
        restricted = order.intersection(permutations(surviving, 2))
        after = _check(surviving, restricted, entry["residual"])
        _require(type(entry["drop"]) is int and entry["drop"] == before - after >= 0, "drop")
        _require(entry["qualifies"] is (after >= before-1), "qualification")
        found |= entry["qualifies"]
    _require(witness["has_removable_pair"] is found, "overall decision")
    return True
