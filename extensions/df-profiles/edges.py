"""Separate monotonicity, mean, linear level and influence checks using cube edges."""
from itertools import product
from math import comb, prod


def counts(blocks, bits):
    n = sum(blocks)
    count = 0
    edges = [0]*len(blocks)
    steps = [prod(b+1 for b in blocks[i+1:]) for i in range(len(blocks))]
    for j, p in enumerate(product(*(range(b+1) for b in blocks))):
        weight = prod(comb(b, c) for b, c in zip(blocks, p, strict=True))
        if bits[j] == "1":
            count += weight
        for i, c in enumerate(p):
            if c < blocks[i]:
                delta = int(bits[j + steps[i]]) - int(bits[j])
                if delta < 0:
                    raise ValueError("decreasing edge")
                # Count edges in one fixed direction of the block, then use symmetry.
                edges[i] += delta * (weight*(blocks[i]-c) // blocks[i])
    return n, count, [e for b, e in zip(blocks, edges, strict=True) for _ in range(b)]


def check(task, row):
    if "blocks" in task:
        n, count, edges = counts(task["blocks"], row["table"])
    else:
        n = task["dimension"]
        x = int(row["table"], 16)
        count = x.bit_count()
        edges = []
        for i in range(n):
            d = 0
            for a in range(1 << n):
                if a & (1 << i):
                    continue
                delta = ((x >> (a + (1 << i))) & 1) - ((x >> a) & 1)
                if delta < 0:
                    raise ValueError("decreasing edge")
                d += delta
            edges.append(d)
    scale = 1 << n
    v = row["mass"]
    if (v[0] != (scale-2*count)**2 or v[1] != 4*sum(x*x for x in edges)
            or sum(k*x for k, x in enumerate(v)) != 2*scale*sum(edges)
            or sum(v[2:]) != scale**2 - v[0] - v[1]):
        raise ValueError("edge identity failed")
    return True
