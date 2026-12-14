"""Check two complete six-vertex graph maps using forbidden edge triples."""
from itertools import combinations


def _edge_column(index, count):
    """Bit m is set when graph mask m includes the edge at index."""
    run = 1 << index
    # Start with a low run of zeroes followed by an equal run of ones.
    column = ((1 << run) - 1) << run
    width = 2 * run
    while width < count:
        column |= column << width
        width *= 2
    return column


def verify(n, result):
    """Require both labelled truth maps to match on every graph mask."""
    if type(n) is not int or n != 6:
        raise ValueError("expected six vertices")
    fields = ("matching_le_two", "degree_le_two")
    if (type(result) is not dict or any(type(k) is not str for k in result)
            or set(result) != {"vertices", *fields}
            or type(result["vertices"]) is not int or result["vertices"] != n):
        raise ValueError("invalid graph map fields")

    edges = list(combinations(range(n), 2))
    count = 1 << len(edges)
    for field in fields:
        text = result[field]
        if (type(text) is not str or len(text) != count // 4
                or any(c not in "0123456789abcdef" for c in text)):
            raise ValueError("expected a fixed-width lowercase hexadecimal map")

    columns = {edge: _edge_column(i, count) for i, edge in enumerate(edges)}
    universe = (1 << count) - 1

    # A matching of size three on six vertices covers all six exactly once.
    has_matching = 0
    for a, b, c in combinations(edges, 3):
        if len(set(a + b + c)) == n:
            has_matching |= columns[a] & columns[b] & columns[c]
    if int(result["matching_le_two"], 16) != (universe ^ has_matching):
        raise ValueError("matching map mismatch")

    # A degree above two has a witness consisting of three incident edges.
    has_star = 0
    for vertex in range(n):
        incident = [columns[e] for e in edges if vertex in e]
        for first, second, third in combinations(incident, 3):
            has_star |= first & second & third
    if int(result["degree_le_two"], 16) != (universe ^ has_star):
        raise ValueError("degree map mismatch")
    return True
