"""Three bounded algorithms and separately constructed, exhaustive small oracles."""
from functools import lru_cache
from heapq import heapify, heappop, heappush
from itertools import combinations

VERSION = "1.0.0"


def _require(ok, problem):
    if not ok:
        raise ValueError(problem)


def _integer(x, low, high):
    _require(type(x) is int and low <= x <= high, "integer outside domain")
    return x


def _matching(edges, n):
    """Skip or pair the least remaining vertex. Keep the lexicographically first optimum."""
    neighbors = [[] for _ in range(n)]
    for a, b in edges:
        neighbors[a].append(b)

    @lru_cache(maxsize=None)
    def best(mask):
        if not mask:
            return ()
        first = (mask & -mask).bit_length() - 1
        rest = mask ^ (1 << first)
        answer = best(rest)
        for other in neighbors[first]:
            if rest & (1 << other):
                chosen = ((first, other),) + best(rest ^ (1 << other))
                if len(chosen) > len(answer) or (len(chosen) == len(answer) and chosen < answer):
                    answer = chosen
        return answer

    return [list(edge) for edge in best((1 << n) - 1)]


def _matching_reference(edges, n):
    for size in range(min(len(edges), n // 2), -1, -1):
        for chosen in combinations(edges, size):
            if len({v for edge in chosen for v in edge}) == 2 * size:
                return [list(edge) for edge in chosen]
    raise RuntimeError("empty matching missing")


def _rectangle(width, height, k):
    """Return all modes through the kth key, including every tie."""
    rows = [(height**2 * i**2 + width**2, i, 1) for i in range(1, k + 1)]
    heapify(rows)
    ordered = []
    while rows and (len(ordered) < k or rows[0][0] == ordered[k - 1][0]):
        value, i, j = heappop(rows)
        ordered.append([value, i, j])
        if j < k:
            heappush(rows, (value + width**2 * (2 * j + 1), i, j + 1))
    return ordered


def _rectangle_reference(width, height, k):
    # Any point outside the k by k box has at least k strictly smaller
    # points on its own row or column. Multiplicity matters.
    vals = sorted([i * i * height * height + j * j * width * width, i, j]
                  for i in range(1, k + 1) for j in range(1, k + 1))
    return [v for v in vals if v[0] <= vals[k - 1][0]]


def _progression(seed, ceiling):
    selected = list(seed)
    forbidden = bytearray(ceiling + 1)

    def mark(a, b):
        future = 2 * b - a
        if b < future <= ceiling:
            forbidden[future] = 1

    for a, b in combinations(seed, 2):
        mark(a, b)
    for x in range(seed[-1] + 1, ceiling + 1):
        if not forbidden[x]:
            for a in selected:
                mark(a, x)
            selected.append(x)
    return selected


def _progression_reference(seed, ceiling):
    values = set(seed)
    for x in range(seed[-1] + 1, ceiling + 1):
        if all((a + x) % 2 != 0 or (a + x) // 2 not in values for a in values):
            values.add(x)
    return sorted(values)


_ALGORITHMS = {
    "matching": (_matching, _matching_reference),
    "rectangle": (_rectangle, _rectangle_reference),
    "progression": (_progression, _progression_reference),
}


def _parse(name, data):
    _require(type(name) is str and name in _ALGORITHMS and type(data) is dict, "unknown request")
    if name == "matching":
        _require(set(data) == {"vertices", "edges"}, "matching fields")
        n = _integer(data["vertices"], 0, 10)
        items = data["edges"]
        _require(type(items) is list and len(items) <= 15, "edge count")
        edges = set()
        for edge in items:
            _require(type(edge) is list and len(edge) == 2, "edge pair")
            a, b = sorted(_integer(x, 0, n - 1) for x in edge)
            _require(a < b and (a, b) not in edges, "loop or duplicate edge")
            edges.add((a, b))
        return sorted(edges), n
    if name == "rectangle":
        fields = ("width", "height", "k")
        _require(set(data) == set(fields), "rectangle fields")
        return tuple(_integer(data[k], 1, 32) for k in fields)
    _require(set(data) == {"seed", "ceiling"}, "progression fields")
    ceiling = _integer(data["ceiling"], 0, 127)
    seed = data["seed"]
    _require(type(seed) is list and 1 <= len(seed) <= 12, "seed length")
    for x in seed:
        _integer(x, 0, ceiling)
    _require(seed == sorted(set(seed)), "seed must be strictly increasing")
    _require(all(a + c != 2 * b for a, b, c in combinations(seed, 3)), "invalid seed")
    return list(seed), ceiling


def solve(name, request):
    """Candidate algorithm only. A return value has no authority."""
    args = _parse(name, request)
    return _ALGORITHMS[name][0](*args)


def reference(name, request):
    """Compute the expected value from the input, without access to the candidate value."""
    args = _parse(name, request)
    return _ALGORITHMS[name][1](*args)


def _fixtures(name):
    tests = {
        "matching": [
            ({"vertices": 6, "edges": [[1, 0], [2, 3], [4, 5]]}, [[0, 1], [2, 3], [4, 5]]),
            ({"vertices": 4, "edges": [[0, 1], [0, 2], [1, 3]]}, [[0, 2], [1, 3]]),
        ],
        "rectangle": [
            ({"width": 1, "height": 2, "k": 2}, [[5, 1, 1], [8, 1, 2]]),
            ({"width": 1, "height": 1, "k": 2}, [[2, 1, 1], [5, 1, 2], [5, 2, 1]]),
        ],
        "progression": [
            ({"seed": [0, 1], "ceiling": 6}, [0, 1, 3, 4]),
            ({"seed": [0, 2], "ceiling": 8}, [0, 2, 3, 5]),
        ],
    }
    _require(type(name) is str and name in tests, "unknown method")
    return tests[name]


def _equal(a, b):
    if type(a) is not type(b):
        return False
    if type(b) is list:
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    return type(b) is int and a == b


def checked(name, request):
    """Fail closed on known answers, then require exact candidate/reference equality."""
    for data, expected in _fixtures(name):
        _require(_equal(solve(name, data), expected), "candidate control failed")
        _require(_equal(reference(name, data), expected), "reference control failed")
    value = solve(name, request)
    _require(_equal(value, reference(name, request)), "disagreement")
    return {"method": name, "method_version": VERSION, "reference_version": "1.0.0",
            "controls_version": "1.0.0", "value": value, "technical_match": True,
            "q": None, "admitted": False}
