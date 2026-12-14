"""Bounded exact certificates for the removable-pair property on a supplied order."""
from itertools import combinations, permutations


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _fields(value, *names):
    _require(type(value) is dict and len(value) == len(names) and
             all(key in value for key in names), "object fields")


def _array(value, size):
    _require(type(value) is list and len(value) == size, "array length")


def _labels(value, size, vertices):
    _array(value, size)
    _require(all(type(x) is int and x in vertices for x in value)
             and len(set(value)) == size, "invalid labels or repetitions")


def _parse(payload):
    _fields(payload, "n", "lt")
    n, edges = payload["n"], payload["lt"]
    _require(type(n) is int and 3 <= n <= 6, "size outside 3..6")
    _require(type(edges) is list and len(edges) <= n*(n-1)//2, "relation size")
    vertices = tuple(range(n))
    order = set()
    for edge in edges:
        _labels(edge, 2, vertices)
        a, b = edge
        _require((a, b) not in order and (b, a) not in order, "duplicate or reverse edge")
        order.add((a, b))
    _require(all((a, d) in order for a, b in order for c, d in order if b == c),
             "strict relation must be transitively closed")
    return vertices, order


def _extensions(left, order):
    """Generate topological orders by taking a minimal point at each step."""
    if not left:
        yield ()
    for x in left:
        if not any((y, x) in order for y in left):
            for tail in _extensions(tuple(y for y in left if y != x), order):
                yield (x,) + tail


def _proof(vertices, order):
    unknown = [(a, b) for a, b in combinations(vertices, 2)
               if (a, b) not in order and (b, a) not in order]
    if not unknown:
        return dict(dimension=1, realizer=[list(next(_extensions(vertices, order)))],
                    lower=dict(kind="nonempty"))

    # Each bit records the orientation of one incomparable pair.
    full = (1 << len(unknown)) - 1
    orientations = {}
    for line in _extensions(vertices, order):
        mask = sum(1 << i for i, (a, b) in enumerate(unknown) if line.index(a) < line.index(b))
        if (mask ^ full) in orientations:
            return dict(dimension=2, realizer=[orientations[mask ^ full], list(line)],
                        lower=dict(kind="incomparable", pair=list(unknown[0])))
        orientations[mask] = list(line)

    # A forced partner must point the other way on every incomparable pair.
    cycles = []
    for mask in orientations:
        forced = order | {(b, a) if mask & (1 << i) else (a, b)
                          for i, (a, b) in enumerate(unknown)}
        triangle = next(([a, b, c] for a, b, c in permutations(vertices, 3)
                         if (a, b) in forced and (b, c) in forced and (c, a) in forced), None)
        _require(triangle is not None, "missing obstruction")
        cycles.append(triangle)

    # A third extension need only undo the extra comparisons shared by the first two.
    for left, right in combinations(orientations, 2):
        common = {((b, a) if left & (1 << i) else (a, b))
                  for i, (a, b) in enumerate(unknown) if not (left ^ right) & (1 << i)}
        third = next(_extensions(vertices, order | common), None)
        if third is not None:
            return dict(dimension=3, realizer=[orientations[left], orientations[right], list(third)],
                        lower=dict(kind="no_two", cycles=cycles))
    raise ValueError("no certificate within the dimension cap")


def _qualifies(before, after):
    return 0 <= before - after <= 1


def solve(payload):
    vertices, order = _parse(payload)
    whole = _proof(vertices, order)
    pairs = []
    for pair in combinations(vertices, 2):
        keep = tuple(x for x in vertices if x not in pair)
        residual = _proof(keep, {(a, b) for a, b in order if a in keep and b in keep})
        before, after = whole["dimension"], residual["dimension"]
        pairs.append(dict(removed=list(pair), residual=residual, drop=before-after,
                          qualifies=_qualifies(before, after)))
    return dict(whole=whole, pairs=pairs, has_removable_pair=any(p["qualifies"] for p in pairs))


def _check_proof(vertices, order, proof):
    _fields(proof, "dimension", "realizer", "lower")
    d = proof["dimension"]
    _require(type(d) is int and 1 <= d <= min(3, len(vertices)), "dimension")
    _array(proof["realizer"], d)
    seen = set()
    common = set(permutations(vertices, 2))
    for line in proof["realizer"]:
        _labels(line, len(vertices), vertices)
        _require(tuple(line) not in seen, "duplicate extension")
        seen.add(tuple(line))
        common.intersection_update(combinations(line, 2))
    _require(common == order, "intersection is not the prescribed order")
    lower = proof["lower"]
    if d == 1:
        _fields(lower, "kind")
        _require(lower["kind"] == "nonempty" and vertices, "nonempty lower bound")
    elif d == 2:
        _fields(lower, "kind", "pair")
        _labels(lower["pair"], 2, vertices)
        a, b = lower["pair"]
        _require(lower["kind"] == "incomparable" and a < b and
                 (a, b) not in order and (b, a) not in order, "incomparable lower bound")
    else:
        _fields(lower, "kind", "cycles")
        _require(lower["kind"] == "no_two", "wrong obstruction type")
        # Filter all permutations independently of the topological constructor.
        firsts = [p for p in permutations(vertices)
                  if all(p.index(a) < p.index(b) for a, b in order)]
        _array(lower["cycles"], len(firsts))
        for first, cycle in zip(firsts, lower["cycles"], strict=True):
            _labels(cycle, 3, vertices)
            for a, b in zip(cycle, cycle[1:] + cycle[:1], strict=True):
                _require((a, b) in order or ((b, a) not in order and
                         first.index(b) < first.index(a)), "invalid forced triangle")
    return d


def verify(payload, witness):
    """Check certificates and exact deletion coverage, without calling solve."""
    vertices, order = _parse(payload)
    _fields(witness, "whole", "pairs", "has_removable_pair")
    dimension = _check_proof(vertices, order, witness["whole"])
    expected = list(combinations(vertices, 2))
    _array(witness["pairs"], len(expected))
    found = False
    for pair, entry in zip(expected, witness["pairs"], strict=True):
        _fields(entry, "removed", "residual", "drop", "qualifies")
        _labels(entry["removed"], 2, vertices)
        _require(tuple(entry["removed"]) == pair, "missing or misplaced deletion")
        survivors = tuple(sorted(set(vertices).difference(pair)))
        restricted = order.intersection(permutations(survivors, 2))
        after = _check_proof(survivors, restricted, entry["residual"])
        _require(type(entry["drop"]) is int and entry["drop"] == dimension-after >= 0,
                 "invalid dimension drop")
        _require(entry["qualifies"] is (after >= dimension-1), "wrong deletion decision")
        found |= entry["qualifies"]
    _require(witness["has_removable_pair"] is found, "wrong overall decision")
    return True
