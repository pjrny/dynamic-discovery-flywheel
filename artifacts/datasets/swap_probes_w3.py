#!/usr/bin/env python3
"""Method-swap probes (W3-B4). Question: are two Week 1-2 readings
artefacts of the method that produced them?

Probe 1 - K2-P1 (native M3): Week 2's min R = 1.031 for K_{5,5}\\C_{10}
  came from UNIFORM RANDOM sampling of 3-step graphons. Swap in M1:
  evolutionary minimisation of R over symmetric step graphons
  (k = 3, 4), seeded with Week 2's argmin. Pre-registered verdicts:
  evo min <= 1.01 -> FLAG band crossed, reading method-dependent;
  1.01 < evo min < 1.031 -> number improves, substance robust;
  evo min >= 1.031 -> reading robust.
Probe 2 - K1-P3 (native M3): Week 2's cover numbers came from exact
  ILP over maximal rectangles. Swap in M1: randomised greedy set cover
  over the same rectangle family, many restarts; every candidate cover
  verified exactly (a cover is a certificate). Pre-registered verdicts:
  any verified cover < ILP chi -> reading method-dependent (and the
  ILP result caught wrong); heuristic matches chi everywhere ->
  reading robust.
"""
import itertools, json
import numpy as np

out = {}
rng = np.random.default_rng(4242)

# ================= Probe 1: K2-P1 M1 swap =================
# H = K_{5,5} minus C10: right vertex j misses left j and j-1 (mod 5).
NB = {0: (1, 2, 3), 1: (2, 3, 4), 2: (0, 3, 4), 3: (0, 1, 4), 4: (0, 1, 2)}
LET = "abcde"
SUBS = []
for j in range(5):
    SUBS.append("".join(LET[i] for i in NB[j]))
EINSUM = ",".join(SUBS) + "->"

def tH(P):
    k = P.shape[0]
    G = np.einsum("xb,yb,zb->xyz", P, P, P) / k
    return float(np.einsum(EINSUM, G, G, G, G, G, optimize=True)) / k**5

def R_of(P):
    return tH(P) / P.mean()**15

# sanity: constant graphon must give R = 1 exactly; C4 control ~1.0045
Pc = np.full((3, 3), 0.4)
assert abs(R_of(Pc) - 1.0) < 1e-9, "evaluator wrong on constant graphon"
def tC4(P):
    k = P.shape[0]
    G2 = np.einsum("xb,yb->xy", P, P) / k
    return float(np.sum(G2 * G2)) / k**2
def RC4(P):
    return tC4(P) / P.mean()**4
mins_c4 = min(RC4(rng.uniform(size=(3, 3))) for _ in range(400))
# note: Week 2 used symmetric graphons; symmetrise for the control too
mins_c4s = min(RC4((lambda M: (M + M.T) / 2)(rng.uniform(size=(3, 3)))) for _ in range(400))
print(f"sanity: R(const)=1 exact; C4 control min over 400 sym graphons = {mins_c4s:.4f} (W2: 1.0045)", flush=True)
out["C4_control_min"] = mins_c4s

def sym_rand(k):
    M = rng.uniform(0.02, 0.98, size=(k, k))
    return (M + M.T) / 2

def random_scan(k, n):
    return min(R_of(sym_rand(k)) for _ in range(n))

def evolve(k, gens=80, pop=24, seed_mats=()):
    P = [sym_rand(k) for _ in range(pop)]
    for M in seed_mats:
        if M.shape == (k, k): P[0] = M.copy()
    vals = [R_of(M) for M in P]
    for g in range(gens):
        order = np.argsort(vals)
        P = [P[i] for i in order]; vals = [vals[i] for i in order]
        elites, evals = P[:8], vals[:8]
        sigma = 0.10 * (0.02 / 0.10) ** (g / gens)
        while len(P) < pop:
            base = elites[rng.integers(len(elites))]
            M = base + rng.normal(0, sigma, size=(k, k))
            M = np.clip((M + M.T) / 2, 0.02, 0.98)
            P.append(M); vals.append(R_of(M))
        P, vals = P[:pop], vals[:pop]
    i = int(np.argmin(vals))
    return vals[i], P[i]

w2_argmin = np.array([[0.643, 0.558, 0.329], [0.558, 0.316, 0.666], [0.329, 0.666, 0.475]])
print(f"W2 argmin re-evaluated: R = {R_of(w2_argmin):.4f} (W2 reported 1.0306)", flush=True)
probe1 = {}
for k in (3, 4):
    rs = random_scan(k, 2000)
    ev, _ = evolve(k, seed_mats=(w2_argmin,))
    probe1[k] = {"random2000_min": rs, "evolution_min": ev}
    print(f"k={k}: random-scan(2000) min R = {rs:.4f}; evolutionary min R = {ev:.4f}", flush=True)
out["probe1_K2P1"] = probe1

# ================= Probe 2: K1-P3 M1 swap =================
def matrices(n):
    N = 1 << n; full = N - 1
    def M(f):
        return np.array([[1 if f(x, y) else 0 for y in range(N)] for x in range(N)], dtype=int)
    return {"EQ": M(lambda x, y: x == y), "IP": M(lambda x, y: bin(x & y).count("1") % 2 == 1),
            "GT": M(lambda x, y: x > y), "DISJ": M(lambda x, y: x & y == 0),
            "AND": M(lambda x, y: (x & y) == full), "OR": M(lambda x, y: (x | y) != 0)}

def maximal_rectangles(A):
    N = A.shape[0]; rects = []
    for rmask in range(1, 1 << N):
        rows = [i for i in range(N) if rmask >> i & 1]
        common = np.all(A[rows, :] == 1, axis=0)
        cols = tuple(j for j in range(N) if common[j])
        if cols: rects.append((tuple(rows), cols))
    uniq = list(set(rects)); keep = []
    for i, (r1, c1) in enumerate(uniq):
        if not any(i != j and set(r1) <= set(r2) and set(c1) <= set(c2)
                   for j, (r2, c2) in enumerate(uniq)):
            keep.append((r1, c1))
    return keep

def greedy_cover(A, rects, restarts, rng):
    ones = {(i, j) for i in range(A.shape[0]) for j in range(A.shape[1]) if A[i, j] == 1}
    cells = [frozenset((i, j) for i in r for j in c) for r, c in rects]
    best = None
    for _ in range(restarts):
        w = rng.uniform(0.5, 1.5, size=len(rects))
        uncovered = set(ones); chosen = []
        while uncovered:
            gains = [len(c & uncovered) / w[idx] for idx, c in enumerate(cells)]
            j = int(np.argmax(gains))
            if gains[j] <= 0: break
            chosen.append(j); uncovered -= cells[j]
        if not uncovered and (best is None or len(chosen) < len(best)):
            # exact verification of the certificate
            cov = set()
            for j in chosen: cov |= cells[j]
            assert cov >= ones
            best = chosen
    return None if best is None else len(best)

ILP = {("EQ", 2): 4, ("IP", 2): 3, ("GT", 2): 3, ("DISJ", 2): 4, ("AND", 2): 1, ("OR", 2): 2,
       ("EQ", 3): 8, ("IP", 3): 7, ("GT", 3): 7, ("DISJ", 3): 8, ("AND", 3): 1, ("OR", 3): 2}
probe2 = {}
for n in (2, 3):
    for name, A in matrices(n).items():
        rects = maximal_rectangles(A)
        got = greedy_cover(A, rects, restarts=800, rng=rng)
        probe2[f"{name}{n}"] = {"ilp_chi": ILP[(name, n)], "greedy_best": got}
        print(f"K1-P3 swap {name} n={n}: ILP chi = {ILP[(name, n)]}, greedy best = {got}", flush=True)
out["probe2_K1P3"] = probe2

json.dump(out, open("/tmp/swap_probes.json", "w"), indent=1)
print("DONE", flush=True)
