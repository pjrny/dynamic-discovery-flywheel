"""Exact assembly and independent checking on a fixed two-label domain."""
from fractions import Fraction
from itertools import combinations, product

_INPUT = frozenset(("spec", "basis"))
_OUTPUT = _INPUT | {"terms", "ranks"}
_SPECS = ("cycle-v1", "cycle-corner-v1", "cycle-overlap-v1")
_EDGES = ((0, 0), (0, 1), (1, 0), (1, 1))


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _header(obj, fields):
    _require(type(obj) is dict and len(obj) == len(fields), "invalid envelope")
    _require(all(type(key) is str and len(key) <= 5 and key in fields for key in obj),
             "unexpected field")
    spec, basis = obj["spec"], obj["basis"]
    _require(type(spec) is str and len(spec) <= 16 and spec in _SPECS, "unknown specification")
    _require(type(basis) is list and 2 <= len(basis) <= 4, "invalid basis size")
    for row, edge in zip(basis, _EDGES):
        _require(type(row) is list and len(row) == 2
                 and all(type(v) is int and 0 <= v <= 1 for v in row)
                 and tuple(row) == edge, "invalid basis edge or order")
    _require(spec != "cycle-overlap-v1" or len(basis) >= 3, "overlap outside basis")
    return spec, _EDGES[:len(basis)]


def _assemble(spec, edges):
    positions = {edge: pos for pos, edge in enumerate(edges)}
    entries = {}
    for i, j, k in product((0, 1), repeat=3):
        walk = ((i, j), (j, k), (k, i))
        if all(edge in positions for edge in walk):
            entries[tuple(positions[edge] for edge in walk)] = 1
    if spec != "cycle-v1":
        end = (0, 1) if spec == "cycle-corner-v1" else (1, 0)
        key = (positions[0, 0], positions[0, 1], positions[end])
        entries[key] = entries.get(key, 0) + 1
    return entries


def _rank(entries, n, axis):
    matrix = [[Fraction(0)] * (n * n) for _ in range(n)]
    for index, coefficient in entries.items():
        left, right = index[:axis] + index[axis + 1:]
        matrix[index[axis]][n * left + right] = Fraction(coefficient)
    pivot = 0
    for col in range(n * n):
        row = next((i for i in range(pivot, n) if matrix[i][col]), None)
        if row is None:
            continue
        matrix[pivot], matrix[row] = matrix[row], matrix[pivot]
        for i in range(pivot + 1, n):
            scale = matrix[i][col] / matrix[pivot][col]
            for j in range(col, n * n):
                matrix[i][j] -= scale * matrix[pivot][j]
        pivot += 1
        if pivot == n:
            break
    return pivot


def solve(payload):
    """Return a new JSON-safe expansion and exact ranks for a validated input."""
    spec, edges = _header(payload, _INPUT)
    entries = _assemble(spec, edges)
    return {
        "spec": spec,
        "basis": [list(edge) for edge in edges],
        "terms": [[*key, entries[key]] for key in sorted(entries)],
        "ranks": [_rank(entries, len(edges), axis) for axis in range(3)],
    }


def _det(matrix):
    if len(matrix) == 1:
        return matrix[0][0]
    return sum((-1) ** j * value * _det([row[:j] + row[j + 1:] for row in matrix[1:]])
               for j, value in enumerate(matrix[0]) if value)


def _gram_rank(cube, n, axis):
    # Build slices independently of the solver's index-to-column convention.
    domain = range(n)
    slices = []
    for i in domain:
        if axis == 0:
            slices.append([cube[i, j, k] for j in domain for k in domain])
        elif axis == 1:
            slices.append([cube[j, i, k] for j in domain for k in domain])
        else:
            slices.append([cube[j, k, i] for j in domain for k in domain])
    gram = [[sum(x * y for x, y in zip(u, v)) for u in slices] for v in slices]
    for width in range(n, 0, -1):
        for rows in combinations(domain, width):
            if _det([[gram[i][j] for j in rows] for i in rows]):
                return width
    return 0


def verify(payload, witness):
    """Reject a different contract, noncanonical terms, missing mass or incorrect ranks."""
    spec, edges = _header(payload, _INPUT)
    _require(_header(witness, _OUTPUT) == (spec, edges), "specification mismatch")
    n = len(edges)
    terms, ranks = witness["terms"], witness["ranks"]
    _require(type(terms) is list and 1 <= len(terms) <= 9, "invalid term count")
    _require(type(ranks) is list and len(ranks) == 3
             and all(type(r) is int and 0 <= r <= n for r in ranks), "invalid rank fields")
    values = {}
    previous = None
    for term in terms:
        _require(type(term) is list and len(term) == 4
                 and all(type(v) is int for v in term), "malformed term")
        key, weight = tuple(term[:3]), term[3]
        _require(all(0 <= v < n for v in key) and weight in (1, 2), "term out of range")
        _require(previous is None or previous < key, "duplicate or unsorted coordinate")
        values[key] = weight
        previous = key

    # Exhaust all n^3 triples including required zero coordinates. No solver calls.
    cube = {}
    for a, b, c in product(range(n), repeat=3):
        u, v, w = edges[a], edges[b], edges[c]
        expected = int(u[1] == v[0] and v[1] == w[0] and w[1] == u[0])
        if spec == "cycle-corner-v1" and (a, b, c) == (0, 1, 1):
            expected += 1
        if spec == "cycle-overlap-v1" and (a, b, c) == (0, 1, 2):
            expected += 1
        value = values.get((a, b, c), 0)
        _require(value == expected, "support or coefficient mismatch")
        cube[a, b, c] = value
    for axis, claimed in enumerate(ranks):
        _require(claimed == _gram_rank(cube, n, axis), "flattening rank mismatch")
    return True
