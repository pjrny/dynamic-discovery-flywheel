"""Exhaustive small predicates with a second, structurally different oracle."""
from itertools import combinations, permutations, product

PATTERNS = ("132", "231")
SHAPES = ("corner", "square")
BOARD = tuple(product(range(3), repeat=2))


def require(ok):
    if not ok:
        raise ValueError("outside the finite fixture contract")


def check_permutation(values, pattern):
    require(type(values) is tuple and 3 <= len(values) <= 6 and pattern in PATTERNS)
    require(all(type(x) is int for x in values) and set(values) == set(range(1, len(values) + 1)))


def contains(values, pattern):
    """Candidate uses the defining inequalities on all increasing index triples."""
    check_permutation(values, pattern)
    for a, b, c in combinations(values, 3):
        if (a < c < b if pattern == "132" else c < a < b):
            return True
    return False


def pattern_oracle(values, pattern):
    """Reference standardizes each subsequence by sorting its distinct values."""
    check_permutation(values, pattern)
    for triple in combinations(values, 3):
        order = sorted(triple)
        if "".join(str(order.index(x) + 1) for x in triple) == pattern:
            return True
    return False


def check_points(points, shape):
    require(shape in SHAPES and type(points) is frozenset)
    for p in points:
        require(type(p) is tuple and len(p) == 2 and all(type(x) is int for x in p) and p in BOARD)


def contains_shape(points, shape):
    """Axis-aligned, equal positive horizontal and vertical steps from the lower left."""
    check_points(points, shape)
    for x, y in points:
        for step in (1, 2):
            if (x + step, y) in points and (x, y + step) in points:
                if shape == "corner" or (x + step, y + step) in points:
                    return True
    return False


def shape_oracle(points, shape):
    """Reference checks bounding boxes and occupancy of point subsets."""
    check_points(points, shape)
    size = 3 if shape == "corner" else 4
    for candidate in combinations(points, size):
        xs, ys = (set(part) for part in zip(*candidate))
        if len(xs) == len(ys) == 2 and max(xs) - min(xs) == max(ys) - min(ys):
            if shape == "square" or (max(xs), max(ys)) not in candidate:
                return True
    return False


def collisions():
    """Compare predicate truth vectors before comparing aggregate counts."""
    rows = list(permutations(range(1, 5)))
    vectors = [[contains(row, p) for row in rows] for p in PATTERNS]
    require(vectors == [[pattern_oracle(row, p) for row in rows] for p in PATTERNS])
    counts = list(map(sum, vectors))
    different = [row for row, a, b in zip(rows, *vectors) if a != b]
    require(counts[0] == counts[1] and different)
    return {"size": len(rows), "contains_132": counts[0], "contains_231": counts[1],
            "different_rows": len(different), "first_witness": different[0]}


def grid_census():
    counts = dict.fromkeys(SHAPES, 0)
    for size in range(len(BOARD) + 1):
        for subset in combinations(BOARD, size):
            points = frozenset(subset)
            for shape in SHAPES:
                actual = contains_shape(points, shape)
                require(actual == shape_oracle(points, shape))
                counts[shape] += int(actual)
    return {"subsets": 2 ** len(BOARD), **counts, "corner_only": counts["corner"] - counts["square"]}
