"""Independent verifier for finite monotone Boolean truth tables and Walsh level masses."""

_HEX = "0123456789abcdef"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(value, names):
    _require(type(value) is dict and len(value) == len(names)
             and all(type(key) is str and key in names for key in value),
             "Expected exactly the declared fields")


def _integer(value, low, high):
    _require(type(value) is int and low <= value <= high, "Expected a bounded integer")


def _monotone(table, dimension):
    # Each upward edge must take a set bit to another set bit.
    for point in range(1 << dimension):
        if (table >> point) & 1:
            for axis in range(dimension):
                higher = point | (1 << axis)
                if not ((table >> higher) & 1):
                    return False
    return True


def _tables(task):
    _require(type(task) is dict and len(task) in (2, 3)
             and all(type(key) is str for key in task), "Invalid task")
    mode = task.get("mode")
    _require(type(mode) is str and mode in ("all", "specified"), "Unknown mode")
    _fields(task, ("mode", "dimension") if mode == "all" else ("mode", "dimension", "tables"))
    n = task["dimension"]
    _integer(n, 1, 4 if mode == "all" else 9)
    size = 1 << n
    width = (size + 3) // 4
    if mode == "all":
        # Inspect every possible truth table, including both constants.
        return n, width, [value for value in range(1 << size) if _monotone(value, n)]

    supplied = task["tables"]
    _require(type(supplied) is list and 1 <= len(supplied) <= 16, "Invalid table count")
    values = set()
    for name in supplied:
        _require(type(name) is str and len(name) == width and all(c in _HEX for c in name),
                 "Expected fixed-width lowercase hexadecimal")
        value = int(name, 16)
        _require(value.bit_length() <= size, "Nonzero padding bits")
        _require(value not in values, "Repeated table")
        _require(_monotone(value, n), "Nonmonotone table")
        values.add(value)
    return n, width, sorted(values)


def _spectrum(table, n):
    # Each coefficient is an independent signed sum over all input points.
    signs = [1 - 2 * ((table >> x) & 1) for x in range(1 << n)]
    mass = [0] * (n + 1)
    for mask in range(1 << n):
        coefficient = sum(-sign if (mask & x).bit_count() & 1 else sign
                          for x, sign in enumerate(signs))
        mass[mask.bit_count()] += coefficient * coefficient
    return mass


def verify(task, result):
    """Return True for an exact complete answer, or raise ValueError on a mismatch.

    Bit x is the value at point x. Input order in specified mode is immaterial.
    Both result rows and all tied maximizers must be in increasing numeric order.
    """
    n, width, tables = _tables(task)
    _fields(result, ("denominator", "rows", "tail_peak", "maximizers"))
    scale = 4 ** n
    _integer(result["denominator"], scale, scale)
    _integer(result["tail_peak"], 0, scale)
    rows = result["rows"]
    winners = result["maximizers"]
    _require(type(rows) is list and len(rows) == len(tables), "Incomplete or extra rows")
    _require(type(winners) is list and 1 <= len(winners) <= len(tables)
             and all(type(w) is str for w in winners), "Invalid maximizer list")
    peak = -1
    best = []
    for table, row in zip(tables, rows, strict=True):
        _fields(row, ("table", "mass"))
        expected = format(table, f"0{width}x")
        _require(type(row["table"]) is str and row["table"] == expected, "Table mismatch or order")
        mass = row["mass"]
        _require(type(mass) is list and len(mass) == n + 1, "Invalid level count")
        for level in mass:
            _integer(level, 0, scale)
        _require(sum(mass) == scale, "Total mass mismatch")
        actual = _spectrum(table, n)
        _require(mass == actual, "Walsh level mismatch")
        tail = sum(actual[2:])
        if tail > peak:
            peak, best = tail, [expected]
        elif tail == peak:
            best.append(expected)
    _require(result["tail_peak"] == peak, "Incorrect tail maximum")
    _require(winners == best, "Missing, extra or unordered maximizers")
    return True
