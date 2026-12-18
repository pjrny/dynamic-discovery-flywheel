"""Exact prefixes of a*i*i + b*j*j for positive ordered integer pairs."""

from heapq import heappop, heappush
from math import isqrt


_INPUT = frozenset(("a", "b", "k"))
_RECEIPT = _INPUT | {"cutoff", "next", "groups"}


def _fields(obj, names):
    return (type(obj) is dict and len(obj) == len(names)
            and all(type(name) is str and name in names for name in obj))


def _bounded(x, high):
    return type(x) is int and 1 <= x <= high


def _parameters(args):
    if not (_fields(args, _INPUT) and _bounded(args["a"], 100)
            and _bounded(args["b"], 100) and _bounded(args["k"], 2048)):
        raise ValueError("expected exactly a, b in 1..100 and k in 1..2048 as integers")
    return args["a"], args["b"], args["k"]


def propose(args: dict) -> dict:
    """Merge increasing rows lazily. Include every pair tied at the Kth key."""
    a, b, k = _parameters(args)
    heap = [(a + b, 1, 1)]
    groups = []
    seen = 0
    while seen < k:
        key = heap[0][0]
        pairs = []
        while heap[0][0] == key:
            _, i, j = heappop(heap)
            pairs.append([i, j])
            heappush(heap, (key + b * (2*j + 1), i, j + 1))
            # The smallest unopened row starts directly after this row's head.
            if j == 1:
                heappush(heap, (key + a * (2*i + 1), i + 1, 1))
        groups.append([key, len(pairs), pairs])
        seen += len(pairs)
    return {"a": a, "b": b, "k": k, "cutoff": key, "next": heap[0][0], "groups": groups}


def _boundary(a, b, limit):
    """Count rows by integer inversion and derive the first omitted key."""
    last_i = isqrt((limit - b) // a)
    following = a*(last_i + 1)**2 + b
    total = tied = 0
    for i in range(1, last_i + 1):
        base = a*i*i
        last_j = isqrt((limit - base) // b)
        total += last_j
        if base + b*last_j*last_j == limit:
            tied += 1
        following = min(following, base + b*(last_j + 1)**2)
    return total, tied, following


def check(args: dict, result: dict) -> bool:
    """Verify types, rank, canonical witnesses, full coverage and successor without a heap."""
    try:
        a, b, k = _parameters(args)
    except ValueError:
        return False
    if not _fields(result, _RECEIPT):
        return False
    if any(type(result[name]) is not int or result[name] != args[name] for name in _INPUT):
        return False

    # The side-by-side square supplies at least k pairs and bounds all verifier work.
    side = isqrt(k - 1) + 1
    upper = (a+b)*side*side
    limit = result["cutoff"]
    if not _bounded(limit, upper) or limit < a+b or type(result["next"]) is not int:
        return False
    total, tied, following = _boundary(a, b, limit)
    if not (total - tied < k <= total and result["next"] == following):
        return False

    groups = result["groups"]
    if type(groups) is not list or not 1 <= len(groups) <= k:
        return False
    previous = seen = 0
    for group in groups:
        if type(group) is not list or len(group) != 3:
            return False
        key, count, pairs = group
        if not (_bounded(key, limit) and key > previous and _bounded(count, total - seen)
                and type(pairs) is list and len(pairs) == count):
            return False
        last = (0, 0)
        for pair in pairs:
            if type(pair) is not list or len(pair) != 2:
                return False
            i, j = pair
            if not (_bounded(i, limit) and _bounded(j, limit) and (i, j) > last
                    and a*i*i + b*j*j == key):
                return False
            last = (i, j)
        seen += count
        previous = key
    # Equal cardinality and distinct true witnesses imply equality with the full prefix.
    return seen == total and previous == limit and groups[-1][1] == tied
