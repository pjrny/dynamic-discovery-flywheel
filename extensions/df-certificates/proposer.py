"""Monotone truth tables by minimal true sets, with exact integer Walsh profiles."""


def _upsets(size):
    """Generate each upward-closed set from its unique antichain of minima."""
    cones = [
        sum(1 << y for y in range(size) if x & y == x)
        for x in range(size)
    ]

    def extend(available, table):
        # Stopping here selects exactly the minima chosen so far.
        yield table
        while available:
            bit = available & -available
            available ^= bit
            cone = cones[bit.bit_length() - 1]
            # Remaining indices are larger, so none can be a strict subset
            # of this minimum. Removing its supersets leaves incomparable sets.
            yield from extend(available & ~cone, table | cone)

    yield from extend((1 << size) - 1, 0)


def _coefficients(table, n):
    """Expand each character as a product of factors (1 - 2*x_i)."""
    size = 1 << n
    values = [1 - 2 * ((table >> x) & 1) for x in range(size)]
    # Superset zeta transform. Entry J sums the signs at x containing J.
    for i in range(n):
        bit = 1 << i
        for j in range(size):
            if not j & bit:
                values[j] += values[j | bit]

    # In the character for S, each monomial J contained in S has weight
    # (-2)^|J|. A subset zeta transform collects all such terms for each S.
    for j in range(size):
        values[j] *= (-2) ** j.bit_count()
    for i in range(n):
        bit = 1 << i
        for mask in range(size):
            if mask & bit:
                values[mask] += values[mask ^ bit]
    return values


def solve(n):
    """Return all profiles in numeric table order, including every tied maximum."""
    if type(n) is not int or not 1 <= n <= 4:
        raise ValueError("dimension must be an integer from 1 through 4")

    size = 1 << n
    width = (size + 3) // 4
    rows = []
    peak = -1
    winners = []
    for table in sorted(_upsets(size)):
        text = format(table, f"0{width}x")
        coefficients = _coefficients(table, n)
        mass = [0] * (n + 1)
        for mask, value in enumerate(coefficients):
            mass[mask.bit_count()] += value * value
        rows.append({"table": text, "coefficients": coefficients, "mass": mass})
        tail = sum(mass[2:])
        if tail > peak:
            peak = tail
            winners = [text]
        elif tail == peak:
            winners.append(text)

    return {"dimension": n, "denominator": size * size, "rows": rows,
            "tail_peak": peak, "maximizers": winners}
