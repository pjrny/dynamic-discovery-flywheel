#!/usr/bin/env python3
"""K4 Week 2: paging evaluator (pages=3, k=2), extended from B2 calibration.
K4-P3 (M4 survivors table): FIFO / LIFO / FWF / LRU vs exact DP optimum on all
sequences len<=7, plus sampled len<=12.
K4-P2 (M5 mining): structure of LRU max-ratio sequences (which sequences attain
the worst ratios; does the ratio climb toward k=2 as length grows?).
"""
import itertools, json
from functools import lru_cache

PAGES = (0, 1, 2); K = 2

def opt_cost(seq):
    # DP over cache states (frozenset of size<=K), start empty
    INF = float("inf")
    dp = {frozenset(): 0}
    for req in seq:
        ndp = {}
        for state, c in dp.items():
            if req in state:
                ndp[state] = min(ndp.get(state, INF), c)
            else:
                if len(state) < K:
                    ns = frozenset(set(state) | {req})
                    ndp[ns] = min(ndp.get(ns, INF), c + 1)
                else:
                    for ev in state:
                        ns = frozenset((set(state) - {ev}) | {req})
                        ndp[ns] = min(ndp.get(ns, INF), c + 1)
        dp = ndp
    return min(dp.values())

def run_alg(seq, alg):
    cache = []  # ordered list; semantics per alg
    cost = 0
    last_used = {}
    for t, req in enumerate(seq):
        if req in cache:
            if alg == "LRU": cache.remove(req); cache.append(req)
            elif alg == "LIFO": pass
            elif alg == "FIFO": pass
            elif alg == "FWF": pass
            last_used[req] = t
            continue
        cost += 1
        if len(cache) < K:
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

def all_seqs(maxlen):
    for L in range(1, maxlen + 1):
        for s in itertools.product(PAGES, repeat=L):
            yield s

out = {}
algs = ["LRU", "FIFO", "LIFO", "FWF"]
worst = {a: (0.0, None) for a in algs}
lru_rows = []
n = 0
for s in all_seqs(7):
    n += 1
    oc = opt_cost(s)
    if oc == 0: continue
    for a in algs:
        r = run_alg(s, a) / oc
        if r > worst[a][0]: worst[a] = (r, s)
    lru_rows.append((run_alg(s, "LRU") / oc, s))
out["n_sequences_len_le_7"] = n
out["worst_ratio_len_le_7"] = {a: {"ratio": round(worst[a][0], 4), "seq": worst[a][1]} for a in algs}
print("sequences:", n)
for a in algs: print(a, "worst ratio len<=7:", round(worst[a][0], 4), "at", worst[a][1])

# K4-P2 mining: top LRU sequences and their structure
lru_rows.sort(reverse=True)
top = lru_rows[:20]
def is_cyclic(s):
    return all(s[i] != s[i + 1] for i in range(len(s) - 1)) and len(set(s)) == 3
out["lru_top20"] = [{"ratio": round(r, 4), "seq": s, "no_immediate_repeat_all3pages": is_cyclic(s)} for r, s in top]
out["lru_top20_cyclic_fraction"] = sum(1 for r, s in top if is_cyclic(s)) / len(top)
print("LRU top-20 cyclic(no-repeat, all 3 pages) fraction:", out["lru_top20_cyclic_fraction"])

# length trend for LRU: exhaustive len 8, 9
for L in (8, 9):
    mx = 0.0; arg = None; cnt = 0
    for s in itertools.product(PAGES, repeat=L):
        oc = opt_cost(s)
        if oc == 0: continue
        cnt += 1
        r = run_alg(s, "LRU") / oc
        if r > mx: mx, arg = r, s
    out[f"lru_worst_len_{L}"] = {"ratio": round(mx, 4), "seq": arg, "count": cnt}
    print("LRU worst at len", L, ":", round(mx, 4), "at", arg)
json.dump(out, open("/tmp/k4_results.json", "w"), indent=1, default=str)
print("saved")
