"""Small symmetric matrices only. All outputs are numerical witnesses."""
from math import atan2, cos, fsum, hypot, isfinite, sin

MAX_ORDER = 10
PIVOT_TOL = 2e-14
CHECK_TOL = 1e-10


def _require(condition, issue):
    if not condition:
        raise ValueError(issue)


def _schema(obj, keys):
    _require(type(obj) is dict and len(obj) == len(keys) and
             all(type(k) is str and k in keys for k in obj), "unexpected fields")


def _number(x, bound):
    # Range first, so even a huge Python integer cannot overflow float conversion.
    _require(type(x) in (int, float) and -bound <= x <= bound and isfinite(x),
             "expected a small finite real")
    return float(x)


def _row(row, n, bound):
    _require(type(row) is list and len(row) == n, "wrong row length")
    return [_number(x, bound) for x in row]


def _input(payload):
    _schema(payload, ("domain", "matrix"))
    kind, matrix = payload["domain"], payload["matrix"]
    _require(type(kind) is str and kind in ("symmetric", "nonnegative", "signed_adjacency"),
             "unsupported domain")
    _require(type(matrix) is list and 1 <= len(matrix) <= MAX_ORDER, "matrix order")
    n = len(matrix)
    a = [_row(row, n, 32) for row in matrix]
    for i, row in enumerate(a):
        for j, x in enumerate(row):
            _require(x == a[j][i], "asymmetric matrix")
            _require(x == 0 or abs(x) >= 1e-12, "tiny nonzero input")
            if kind == "nonnegative":
                _require(x >= 0, "negative entry")
            if kind == "signed_adjacency":
                _require(x in (-1, 0, 1) and (i != j or x == 0), "signed adjacency")
    scale = max(abs(x) for row in a for x in row) or 1.0
    return [[x / scale for x in row] for row in a], scale


def _rotate(a, vectors, p, q):
    x, b, y = a[p][p], a[p][q], a[q][q]
    # R = [[c,-s],[s,c]], A' = R^T A R, V' = V R.
    # b' = b cos(2 theta) + (y-x) sin(2 theta)/2.
    angle = 0.5 * atan2(-2 * b, y - x)
    c, s = cos(angle), sin(angle)
    for i in range(len(a)):
        if i != p and i != q:
            u, v = a[i][p], a[i][q]
            a[p][i] = a[i][p] = c * u + s * v
            a[q][i] = a[i][q] = -s * u + c * v
        # Eigenvectors are stored by column of V, as rows of V^T.
        u, v = vectors[p][i], vectors[q][i]
        vectors[p][i], vectors[q][i] = c * u + s * v, -s * u + c * v
    a[p][p] = c*c*x + 2*c*s*b + s*s*y
    a[q][q] = s*s*x - 2*c*s*b + c*c*y
    # Retain the computed roundoff instead of assuming exact cancellation.
    a[p][q] = a[q][p] = b * (c*c - s*s) + (y - x) * c * s


def _diagonalize(a, limit):
    n = len(a)
    vectors = [[float(i == j) for j in range(n)] for i in range(n)]
    for step in range(limit + 1):
        size, p, q = max(((abs(a[i][j]), i, j)
                          for i in range(n) for j in range(i+1, n)), default=(0, 0, 0))
        if size <= PIVOT_TOL:
            return sorted(((a[i][i], vectors[i]) for i in range(n)), key=lambda pair: pair[0])
        if step == limit:
            raise ValueError("Jacobi did not converge")
        _rotate(a, vectors, p, q)


def solve(payload):
    """Return a full basis and ordered spectrum only after independent checks."""
    a, scale = _input(payload)
    pairs = _diagonalize(a, 20 * len(a)**2)
    values = [value * scale for value, _ in pairs]
    witness = {"values": values, "vectors": [row for _, row in pairs],
               "radius": max(map(abs, values))}
    verify(payload, witness)
    return witness


def _dot(x, y):
    return fsum(a*b for a, b in zip(x, y, strict=True))


def verify(payload, witness):
    """Check A v_i = lambda_i v_i and a complete orthonormal basis from scratch."""
    a, scale = _input(payload)
    n = len(a)
    _schema(witness, ("values", "vectors", "radius"))
    # |lambda| <= n max|a_ij|, and a normalized component has modulus <= 1.
    bounds = n * scale * (1 + CHECK_TOL)
    values = _row(witness["values"], n, bounds)
    radius = _number(witness["radius"], bounds)
    rows = witness["vectors"]
    _require(type(rows) is list and len(rows) == n, "incomplete eigenbasis")
    vectors = [_row(v, n, 1 + CHECK_TOL) for v in rows]
    _require(values == sorted(values), "unordered values")
    _require(radius == max(map(abs, values)), "radius")
    lam = [x / scale for x in values]
    trace = fsum(a[i][i] for i in range(n))
    trace2 = fsum(x*x for row in a for x in row)  # tr(A^2) for symmetric A
    _require(abs(fsum(lam) - trace) <= CHECK_TOL, "trace")
    _require(abs(_dot(lam, lam) - trace2) <= CHECK_TOL, "squared trace")
    _require(n * (radius / scale)**2 + CHECK_TOL >= trace2, "radius lower bound")
    for i, v in enumerate(vectors):
        for j in range(i+1):
            _require(abs(_dot(v, vectors[j]) - int(i == j)) <= CHECK_TOL, "orthogonality")
    for value, v in zip(lam, vectors, strict=True):
        res = hypot(*(_dot(row, v) - value*v[j] for j, row in enumerate(a)))
        _require(res <= CHECK_TOL, "eigenpair residual")
    return True
