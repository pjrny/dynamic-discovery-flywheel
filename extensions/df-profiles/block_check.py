"""Exact checks for monotone Boolean functions specified on a product of count chains."""
from itertools import product


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(obj, keys):
    _check(type(obj) is dict and len(obj) == len(keys)
           and all(type(k) is str and k in keys for k in obj), "Invalid fields")


def _integer(value, low, high):
    _check(type(value) is int and low <= value <= high, "Invalid integer")


def _validate(task):
    _fields(task, ("blocks", "tables"))
    blocks = task["blocks"]
    tables = task["tables"]
    _check(type(blocks) is list and 1 <= len(blocks) <= 3, "Invalid block count")
    size = 1
    for b in blocks:
        _integer(b, 1, 20)
        size *= b + 1
    _check(sum(blocks) <= 20, "Dimension exceeds limit")
    _check(type(tables) is list and 1 <= len(tables) <= 4, "Invalid table count")
    for bits in tables:
        _check(type(bits) is str and len(bits) == size and all(c in "01" for c in bits),
               "Invalid table encoding")
        # Compare each cell with its immediate successor on each count axis.
        stride = 1
        for b in reversed(blocks):
            for i, value in enumerate(bits):
                if (i // stride) % (b + 1) < b:
                    _check(value <= bits[i + stride], "Decreasing table")
            stride *= b + 1
    _check(len(set(tables)) == len(tables), "Duplicate table")
    return blocks, sorted(tables)


def _line(values):
    """Sum signs over a block for one fixed character of each possible weight."""
    coefficients = []
    # Eliminating a selected bit takes adjacent differences. Eliminating an
    # unselected bit takes sums. After j differences, sum over the rest.
    while values:
        layer = values
        while len(layer) > 1:
            layer = [left + right for left, right in zip(layer, layer[1:])]
        coefficients.append(layer[0])
        values = [left - right for left, right in zip(values, values[1:])]
    return coefficients


def _multiplicity(size):
    # Count the choices of selected bit positions by extending a subset
    # with an absent or a present bit at each step.
    counts = [1]
    for _ in range(size):
        counts = [a + b for a, b in zip([0] + counts, counts + [0])]
    return counts


def _levels(blocks, bits):
    values = [1 if bit == "0" else -1 for bit in bits]
    for b in reversed(blocks):
        width = b + 1
        lines = [_line(values[i:i + width]) for i in range(0, len(values), width)]
        # Move the transformed last axis to the front. A full rotation
        # restores the input block order, now indexed by character weights.
        values = [v for column in zip(*lines, strict=True) for v in column]
    factors = [_multiplicity(b) for b in blocks]
    levels = [0] * (sum(blocks) + 1)
    weights = product(*(range(b + 1) for b in blocks))
    for index, coefficient in zip(weights, values, strict=True):
        contribution = coefficient * coefficient
        for layer, j in zip(factors, index, strict=True):
            contribution *= layer[j]
        levels[sum(index)] += contribution
    return levels


def verify(task, result):
    """Return True for precisely the requested spectra, maximum and ties, else raise ValueError."""
    blocks, tables = _validate(task)
    _fields(result, ("denominator", "rows", "tail_peak", "maximizers"))
    n = sum(blocks)
    denominator = 4 ** n
    _integer(result["denominator"], denominator, denominator)
    _integer(result["tail_peak"], 0, denominator)
    rows = result["rows"]
    winners = result["maximizers"]
    _check(type(rows) is list and len(rows) == len(tables), "Row count mismatch")
    _check(type(winners) is list and 1 <= len(winners) <= len(tables)
           and all(type(t) is str for t in winners), "Invalid maximizers")
    peak = -1
    best = []
    for bits, row in zip(tables, rows, strict=True):
        _fields(row, ("table", "mass"))
        _check(type(row["table"]) is str and row["table"] == bits, "Table or ordering mismatch")
        mass = row["mass"]
        _check(type(mass) is list and len(mass) == n + 1, "Level count mismatch")
        for value in mass:
            _integer(value, 0, denominator)
        _check(sum(mass) == denominator, "Total mass mismatch")
        expected = _levels(blocks, bits)
        _check(mass == expected, "Level mass mismatch")
        tail = sum(expected[2:])
        if tail > peak:
            peak, best = tail, [bits]
        elif tail == peak:
            best.append(bits)
    _check(result["tail_peak"] == peak, "Tail maximum mismatch")
    _check(winners == best, "Maximizer or ordering mismatch")
    return True
