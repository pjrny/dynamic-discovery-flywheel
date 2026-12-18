"""Independent witness checks for small, fixed, binary assignments."""


def _is_bits(row: object) -> bool:
    return type(row) is list and all(type(bit) is int and bit in (0, 1) for bit in row)


def oracle(profile: str, payload: object) -> list[list[int]]:
    """Return sorted, unique violation witnesses or reject a malformed input."""
    if type(profile) is not str or type(payload) is not list:
        raise ValueError("Expected a profile string and a list")
    n = len(payload)
    witnesses = []
    if profile in ("mono.all.v1", "mono.except_diagonal.v1", "mono.distinct.v1"):
        if not 1 <= n <= 16 or not _is_bits(payload):
            raise ValueError("Expected 1 to 16 integer bits")
        # Iterate one-based indices in witness order, counting each pair once.
        for x in range(1, n + 1):
            for y in range(x, n + 1):
                for z in range(1, n + 1):
                    if x + y != z * z:
                        continue
                    if profile == "mono.except_diagonal.v1" and x == y == z:
                        continue
                    if profile == "mono.distinct.v1" and len({x, y, z}) != 3:
                        continue
                    if payload[x - 1] == payload[y - 1] == payload[z - 1]:
                        witnesses.append([x, y, z])
        return witnesses

    if profile not in ("grid.corner.v1", "grid.square.v1"):
        raise ValueError("Unknown profile")
    if not 1 <= n <= 6 or not all(_is_bits(row) and len(row) == n for row in payload):
        raise ValueError("Expected a square grid of 1 to 6 rows of integer bits")
    occupied = {
        (r, c)
        for r, row in enumerate(payload)
        for c, bit in enumerate(row)
        if bit == 1
    }
    for r, c in sorted(occupied):
        down = {i - r for i, j in occupied if j == c and i > r}
        right = {j - c for i, j in occupied if i == r and j > c}
        for d in sorted(down & right):
            if profile == "grid.square.v1" and (r + d, c + d) not in occupied:
                continue
            witnesses.append([r, c, d])
    return witnesses
