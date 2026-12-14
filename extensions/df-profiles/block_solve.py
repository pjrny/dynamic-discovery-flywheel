"""Exact squared Fourier masses for explicit monotone functions with block symmetry."""
from itertools import product
from math import comb, prod


def require(condition):
    if not condition:
        raise ValueError("Invalid block-count task")


def kernel(size, order):
    # Coefficient of z**w in (1-z)**order * (1+z)**(size-order).
    return [sum((-1)**j * comb(order, j) * comb(size-order, w-j)
                for j in range(max(0, w-size+order), min(w, order)+1))
            for w in range(size+1)]


def solve(task):
    require(type(task) is dict and set(task) == {"blocks", "tables"} and
            all(type(k) is str for k in task))
    blocks, tables = task["blocks"], task["tables"]
    require(type(blocks) is list and 1 <= len(blocks) <= 3 and
            all(type(b) is int and 1 <= b <= 20 for b in blocks) and sum(blocks) <= 20)
    n = sum(blocks)
    dims = [range(b+1) for b in blocks]
    cases = list(product(*dims))
    require(type(tables) is list and 1 <= len(tables) <= 4 and
            all(type(t) is str and len(t) == len(cases) and set(t) <= {"0", "1"} for t in tables)
            and len(set(tables)) == len(tables))
    matrices = [[kernel(b, t) for t in range(b+1)] for b in blocks]
    multiplicities = {c: prod(comb(b, t) for b, t in zip(blocks, c)) for c in cases}
    require(sum(multiplicities.values()) == 2**n)
    rows = []
    peak = -1
    maximizers = []
    for text in sorted(tables):
        values = dict(zip(cases, (1 if bit == "0" else -1 for bit in text)))
        # On every upward cover edge the sign must not increase.
        for counts in cases:
            for i, j in enumerate(counts):
                if j:
                    prior = counts[:i] + (j-1,) + counts[i+1:]
                    require(values[prior] >= values[counts])
        for axis, matrix in enumerate(matrices):
            # Transform one block axis at a time.
            layer = {}
            for counts in cases:
                layer[counts] = sum(scale * values[counts[:axis] + (j,) + counts[axis+1:]]
                                    for j, scale in enumerate(matrix[counts[axis]]) if scale)
            values = layer
        levels = [0]*(n+1)
        for counts, coef in values.items():
            levels[sum(counts)] += multiplicities[counts] * coef**2
        require(sum(levels) == 4**n)
        rows.append({"table":text, "mass":levels})
        score = sum(levels[2:])
        if score > peak:
            peak, maximizers = score, [text]
        elif score == peak:
            maximizers.append(text)
    return {"denominator":4**n, "rows":rows, "tail_peak":peak, "maximizers":maximizers}
