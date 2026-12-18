"""Independent exhaustive verifier for complete signed Walsh profiles."""


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _fields(record, keys):
    _require(type(record) is dict and len(record) == len(keys)
             and all(type(key) is str and key in keys for key in record),
             "incorrect record fields")


def _integers(values, count):
    _require(type(values) is list and len(values) == count
             and all(type(value) is int for value in values),
             "expected an exact integer vector")


def _monotone_tables(n):
    # Each upward edge adds one coordinate. A violation on any comparable
    # pair forces a violation on an edge along a chain between the pair.
    size = 1 << n
    edges = []
    for x in range(size):
        for axis in range(n):
            step = 1 << axis
            if not (x & step):
                edges.append((1 << x, 1 << (x | step)))
    for word in range(1 << size):
        for low, high in edges:
            if (word & low) and not (word & high):
                break
        else:
            yield word


def verify(n, result):
    """Check every table, signed coefficient, level numerator and maximizing tie."""
    _require(type(n) is int and 1 <= n <= 4, "dimension outside contract")
    _fields(result, ("dimension", "denominator", "rows", "tail_peak", "maximizers"))
    _require(type(result["dimension"]) is int and result["dimension"] == n,
             "dimension mismatch")
    size = 1 << n
    denominator = size * size
    _require(type(result["denominator"]) is int and result["denominator"] == denominator,
             "incorrect denominator")
    rows = result["rows"]
    _require(type(rows) is list, "expected a row list")
    width = (size + 3) // 4
    peak = -1
    winners = []
    count = 0
    for word in _monotone_tables(n):
        _require(count < len(rows), "missing monotone table")
        row = rows[count]
        count += 1
        _fields(row, ("table", "coefficients", "mass"))
        label = format(word, f"0{width}x")
        _require(type(row["table"]) is str and row["table"] == label,
                 "incorrect table encoding, membership or order")
        _integers(row["coefficients"], size)
        _integers(row["mass"], n + 1)

        # Bit x represents f(x). Compute each character sum directly in mask
        # order, preserving signs before squaring into the Hamming levels.
        signs = [1 - 2 * ((word >> x) & 1) for x in range(size)]
        levels = [0] * (n + 1)
        for mask in range(size):
            coefficient = 0
            for x, sign in enumerate(signs):
                if (mask & x).bit_count() % 2:
                    coefficient -= sign
                else:
                    coefficient += sign
            _require(row["coefficients"][mask] == coefficient,
                     "incorrect signed Walsh coefficient")
            levels[mask.bit_count()] += coefficient * coefficient
        _require(row["mass"] == levels and sum(levels) == denominator,
                 "incorrect level masses")
        tail = sum(levels[2:])
        if tail > peak:
            peak = tail
            winners = [label]
        elif tail == peak:
            winners.append(label)

    _require(len(rows) == count, "unexpected extra rows")
    _require(type(result["tail_peak"]) is int and result["tail_peak"] == peak,
             "incorrect tail peak")
    ties = result["maximizers"]
    _require(type(ties) is list and len(ties) == len(winners)
             and all(type(item) is str for item in ties) and ties == winners,
             "incorrect maximizing tables or order")
    return True
