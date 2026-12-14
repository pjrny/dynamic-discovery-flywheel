"""Finite graph predicate truth tables in lexicographic edge order."""


def matching_le(edgesel, r):
    def rec(i, used, cnt):
        if cnt > r:
            return False
        if i == len(edgesel):
            return True
        u, v = edgesel[i]
        if not rec(i+1, used, cnt):
            return False
        if not (used >> u) & 1 and not (used >> v) & 1:
            return rec(i+1, used | (1 << u) | (1 << v), cnt+1)
        return True
    return rec(0, 0, 0)


def solve(n):
    if type(n) is not int or n != 6:
        raise ValueError("expected six labelled vertices")
    edges = [(u, v) for u in range(n) for v in range(u + 1, n)]
    matching_bits = degree_bits = 0
    for mask in range(1 << len(edges)):
        selected = [edge for bit, edge in enumerate(edges) if (mask >> bit) & 1]
        if matching_le(selected, 2):
            matching_bits |= 1 << mask
        degrees = [0] * n
        for u, v in selected:
            degrees[u] += 1
            degrees[v] += 1
        if max(degrees) <= 2:
            degree_bits |= 1 << mask
    return {
        "vertices": n,
        "matching_le_two": f"{matching_bits:08192x}",
        "degree_le_two": f"{degree_bits:08192x}",
    }
