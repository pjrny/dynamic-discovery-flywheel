#!/usr/bin/env python3
"""K4-P1 G1 (W4-B3): cycle-seeded adversarial co-evolution.

Sub-target (path.md): evolve request sequences against best-known
candidate algorithms on small metrics; exact evaluator = ratio vs
exhaustive offline optimum (DP). First deliverable: worst-case
request sequences + measured ratio tables.

Design: seeds are the full (k+1)-page cycles and their prefixes
(K4-P2's W2 characterisation: finite-horizon extremal sequences are
cycle prefixes), NOT random sequences. Evolution = mutation (point /
swap / insert / delete / reversal) + crossover, elitist selection,
fitness = ALG cost / exact DP OPT cost, per algorithm and for the
panel maximum. Instances: (pages=3, k=2) control (proved regime) and
(pages=4, k=3) target (first open regime). The pre-registered
question: does evolution find ANY sequence whose ratio beats the
pure cycle construction at matched length? If not, the deliverable
is the ratio tables + the localised statement that at this scale
the adversary's optimum is the known construction.
"""
import itertools, json
import numpy as np

rng = np.random.default_rng(20261208)

def opt_cost(seq, k):
    INF = float("inf")
    dp = {frozenset(): 0}
    for req in seq:
        ndp = {}
        for state, c in dp.items():
            if req in state:
                ndp[state] = min(ndp.get(state, INF), c)
            elif len(state) < k:
                ns = frozenset(set(state) | {req})
                ndp[ns] = min(ndp.get(ns, INF), c + 1)
            else:
                for ev in state:
                    ns = frozenset((set(state) - {ev}) | {req})
                    ndp[ns] = min(ndp.get(ns, INF), c + 1)
        dp = ndp
    return min(dp.values())

def run_alg(seq, alg, k):
    cache = []
    cost = 0
    last_used = {}
    for t, req in enumerate(seq):
        if req in cache:
            if alg == "LRU":
                cache.remove(req); cache.append(req)
            last_used[req] = t
            continue
        cost += 1
        if len(cache) < k:
            cache.append(req)
        else:
            if alg == "LRU":
                ev = min(cache, key=lambda p: last_used.get(p, -1)); cache.remove(ev)
            elif alg == "LIFO":
                ev = cache[-1]; cache.remove(ev)
            elif alg == "FIFO":
                ev = cache[0]; cache.remove(ev)
            elif alg == "FWF":
                cache = []
            cache.append(req)
        last_used[req] = t
    return cost

ALGS = ["LRU", "FIFO", "LIFO", "FWF"]

def ratio(seq, alg, k, oc=None):
    if oc is None:
        oc = opt_cost(seq, k)
    return run_alg(seq, alg, k) / oc if oc > 0 else 0.0

def cycle_seq(pages, L):
    return tuple(i % pages for i in range(L))

def mutate(seq, pages):
    s = list(seq)
    op = rng.integers(5)
    if op == 0 and s:
        s[rng.integers(len(s))] = int(rng.integers(pages))
    elif op == 1 and len(s) >= 2:
        i, j = rng.integers(len(s)), rng.integers(len(s))
        s[i], s[j] = s[j], s[i]
    elif op == 2:
        s.insert(int(rng.integers(len(s) + 1)), int(rng.integers(pages)))
    elif op == 3 and len(s) > 4:
        del s[rng.integers(len(s))]
    elif op == 4 and len(s) >= 3:
        i = int(rng.integers(len(s) - 1)); j = int(rng.integers(i + 1, len(s)))
        s[i:j] = reversed(s[i:j])
    return tuple(s)

def crossover(a, b):
    if len(a) < 2 or len(b) < 2:
        return a
    i = int(rng.integers(1, len(a))); j = int(rng.integers(1, len(b)))
    return a[:i] + b[j:]

def evolve(pages, k, alg, L, gens=60, pop=40):
    seeds = []
    base = cycle_seq(pages, L)
    for shift in range(pages):
        seeds.append(tuple((x + shift) % pages for x in base))
    seeds.append(base[: L // 2])  # cycle prefix
    P = seeds + [tuple(int(x) for x in rng.integers(pages, size=L)) for _ in range(pop - len(seeds))]
    def fit(s):
        return ratio(s, alg, k)
    vals = [fit(s) for s in P]
    for g in range(gens):
        order = np.argsort(vals)[::-1]
        P = [P[i] for i in order]; vals = [vals[i] for i in order]
        elites = P[:10]
        newP = elites[:]
        while len(newP) < pop:
            if rng.random() < 0.3 and len(elites) >= 2:
                child = crossover(elites[rng.integers(len(elites))], elites[rng.integers(len(elites))])
            else:
                child = elites[rng.integers(len(elites))]
            child = mutate(child, pages)
            if 6 <= len(child) <= 2 * L:
                newP.append(child)
        P = newP
        vals = [fit(s) for s in P]
    i = int(np.argmax(vals))
    return vals[i], P[i]

out = {}
for pages, k, L in [(3, 2, 14), (4, 3, 16), (4, 3, 24)]:
    inst = {}
    cyc = cycle_seq(pages, L)
    oc = opt_cost(cyc, k)
    inst["cycle_baseline"] = {a: round(ratio(cyc, a, k, oc), 4) for a in ALGS}
    inst["evolved"] = {}
    for a in ALGS:
        best, seq = evolve(pages, k, a, L)
        inst["evolved"][a] = {"ratio": round(best, 4), "seq": list(seq),
                              "beats_cycle": bool(best > inst["cycle_baseline"][a] + 1e-9),
                              "is_cycle_rotation": sorted(set(seq)) == list(range(pages)) and all(seq[i] != seq[(i + 1) % len(seq)] for i in range(len(seq) - 1))}
    out[f"pages{pages}_k{k}_len{L}"] = inst
    print(f"pages={pages} k={k} L={L}: cycle={inst['cycle_baseline']}")
    for a in ALGS:
        e = inst["evolved"][a]
        print(f"  {a}: evolved {e['ratio']} beats_cycle={e['beats_cycle']}")

json.dump(out, open("artifacts/datasets/k4p1-coevolution-g1.json", "w"), indent=1)
print("wrote artifacts/datasets/k4p1-coevolution-g1.json")
