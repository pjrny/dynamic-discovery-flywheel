"""Exact Walsh level masses for bounded monotone Boolean truth tables."""


def _monotone_tables(n):
    """Split on the highest variable and require the low half <= the high half."""
    if n == 0:
        return [0, 1]
    half = 1 << (n - 1)
    parts = _monotone_tables(n - 1)
    # The high half is the major key, so this preserves increasing integer order.
    return [
        (high << half) | low
        for high in parts
        for low in parts
        if low & high == low
    ]


def _parse_tables(tables, n, width):
    if type(tables) is not list or not 1 <= len(tables) <= 16:
        raise ValueError("expected 1 to 16 truth tables")
    values = set()
    size = 1 << n
    for text in tables:
        if (type(text) is not str or len(text) != width
                or any(c not in "0123456789abcdef" for c in text)):
            raise ValueError("expected fixed-width lowercase hexadecimal")
        value = int(text, 16)
        if value.bit_length() > size:
            raise ValueError("nonzero padding bits")
        if value in values:
            raise ValueError("duplicate table")
        # Monotonicity on every one-bit extension suffices by transitivity.
        for x in range(size):
            if (value >> x) & 1:
                for i in range(n):
                    above = x | (1 << i)
                    if not ((value >> above) & 1):
                        raise ValueError("table is not monotone")
        values.add(value)
    return sorted(values)


def _mass(value, n):
    """Unnormalized integer Walsh-Hadamard transform of the sign vector."""
    size = 1 << n
    coeffs = [1 - 2 * ((value >> x) & 1) for x in range(size)]
    step = 1
    while step < size:
        for start in range(0, size, 2 * step):
            for i in range(start, start + step):
                a, b = coeffs[i], coeffs[i + step]
                coeffs[i], coeffs[i + step] = a + b, a - b
        step *= 2
    levels = [0] * (n + 1)
    for mask, coefficient in enumerate(coeffs):
        levels[mask.bit_count()] += coefficient * coefficient
    return levels


def solve(task):
    """Return integer level masses and the peak tail over exactly the requested set.

    Bit x is f(x). The common denominator normalizes the squared coefficients.
    The tail starts at level two. All tables attaining its maximum are returned.
    """
    if type(task) is not dict or any(type(k) is not str for k in task):
        raise ValueError("expected a task object with string keys")
    mode = task.get("mode")
    n = task.get("dimension")
    if type(mode) is not str or mode not in ("all", "specified"):
        raise ValueError("invalid mode")
    keys = {"dimension", "mode"}
    if mode == "specified":
        keys.add("tables")
    if task.keys() != keys:
        raise ValueError("missing or extra fields")
    if type(n) is not int or not 1 <= n <= (4 if mode == "all" else 9):
        raise ValueError("invalid dimension for mode")

    width = ((1 << n) + 3) // 4
    values = (_monotone_tables(n) if mode == "all"
              else _parse_tables(task["tables"], n, width))
    rows = []
    peak = -1
    maximizers = []
    for value in values:
        text = format(value, f"0{width}x")
        levels = _mass(value, n)
        rows.append({"table": text, "mass": levels})
        tail = sum(levels[2:])
        if tail > peak:
            peak = tail
            maximizers = [text]
        elif tail == peak:
            maximizers.append(text)
    return {"denominator": 4 ** n, "rows": rows, "tail_peak": peak,
            "maximizers": maximizers}
