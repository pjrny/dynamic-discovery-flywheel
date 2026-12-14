"""Finite greedy extension of a prescribed three-term-progression-free prefix."""

MAX_CAP = 200_000
MAX_TERMS = 1_500


def _shape(value, keys):
    return (type(value) is dict and len(value) == len(keys)
            and all(type(key) is str and key in keys for key in value))


def _ordered(values, cap):
    prev = -1
    for x in values:
        if type(x) is not int or not prev < x <= cap:
            return False
        prev = x
    return True


def _inputs(args):
    if not _shape(args, ("seed", "cap", "terms")):
        raise ValueError("expected seed, cap and terms")
    seed, cap, terms = args["seed"], args["cap"], args["terms"]
    if type(cap) is not int or not 0 <= cap <= MAX_CAP:
        raise ValueError("cap out of bounds")
    if type(terms) is not int or not 1 <= terms <= MAX_TERMS:
        raise ValueError("term limit out of bounds")
    if type(seed) is not list or not 1 <= len(seed) <= terms or not _ordered(seed, cap):
        raise ValueError("seed must be nonempty, strictly increasing and within limits")
    # For every endpoint pair, test whether the exact midpoint also belongs to the seed.
    members = set(seed)
    for j, right in enumerate(seed):
        for i in range(j):
            total = seed[i] + right
            if total % 2 == 0 and total // 2 in members:
                raise ValueError("seed contains a progression")
    return seed, cap, terms


def propose(args: dict) -> dict:
    """Include every seed element, then admit the least legal larger integers."""
    seed, cap, terms = _inputs(args)
    prefix = []
    blocked = bytearray(cap + 1)

    def append(y):
        for x in prefix:
            z = 2 * y - x
            if y < z <= cap:
                blocked[z] = 1
        prefix.append(y)

    for y in seed:
        append(y)
    for z in range(seed[-1] + 1, cap + 1):
        if len(prefix) == terms:
            break
        if not blocked[z]:
            append(z)
    full = len(prefix) == terms
    return {"prefix": prefix, "through": prefix[-1] if full else cap,
            "stop": "terms" if full else "cap"}


def check(args: dict, result: dict) -> bool:
    """Verify the entire bounded prefix by reflection, independent of the forward marks."""
    seed, cap, terms = _inputs(args)
    if not _shape(result, ("prefix", "through", "stop")):
        return False
    prefix, end, stop = result["prefix"], result["through"], result["stop"]
    if (type(prefix) is not list or not len(seed) <= len(prefix) <= terms
            or not _ordered(prefix, cap) or prefix[:len(seed)] != seed
            or type(end) is not int or type(stop) is not str):
        return False
    full = len(prefix) == terms
    if end != (prefix[-1] if full else cap) or stop != ("terms" if full else "cap"):
        return False

    # Reflect all prefix points x around each chosen center y at once. The bit
    # at end-x moves to 2*y-x. Restrict to y < z <= end, hence x < y < z.
    universe = (1 << (end + 1)) - 1
    admitted = sum(1 << x for x in prefix)
    reversed_bits = sum(1 << (end - x) for x in prefix)
    forbidden = 0
    for y in prefix:
        reflection = (reversed_bits << (2 * y)) >> end
        future = universe ^ ((1 << (y + 1)) - 1)
        forbidden |= reflection & future
    if forbidden & admitted:
        return False
    required = universe ^ ((1 << (seed[-1] + 1)) - 1)
    return (admitted | forbidden) & required == required
