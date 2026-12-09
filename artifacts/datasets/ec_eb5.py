#!/usr/bin/env python3
"""EC1 batch EB-5 - Tier B sector/sampling family (6 entries).

POSTURES DECLARED BEFORE ANY RUN (priors: Tier B D3 = 0.200):
  D1  machiavellian declared 0.350 band 0.20 (sybil census over all
    256 Boolean games on 3 players: fraction where a false-name split
    strictly profits the splitter, by exact Shapley computation)
  D4  machiavellian declared 0.350 band 0.20 (LOO-vs-influence oracle:
    ridge regression on a designed 10-point dataset; exact LOO
    retraining vs first-order influence approximation, error census)
  F3  logical       declared 0.200 band 0.25 (drift-detection
    simulation: CUSUM delay vs audit rate across drift sizes)
  E3  logical       declared 0.200 band 0.25 (EDMD Koopman spectrum
    vs exact spectrum on a non-normal linear benchmark)
  GT-33 logical     declared 0.200 band 0.25 (thin-shell width of the
    isotropic cube by Monte Carlo, n = 2..40: the KLS-adjacent
    quantity, trend reading)
  R5  machiavellian declared 0.350 band 0.20 (own Z/2 persistence:
    circle control must show exactly one long H1 bar)
"""
import json, itertools, math
import numpy as np

out = {"batch": "EB-5"}
def save():
    json.dump(out, open("artifacts/datasets/ec-eb5.json", "w"), indent=1, default=str)

# ---- D1: sybil profitability census over all Boolean 3-player games ----
def shapley(v, players):
    n = len(players)
    phi = {p: 0.0 for p in players}
    for perm in itertools.permutations(players):
        S = frozenset()
        for p in perm:
            phi[p] += v(S | {p}) - v(S)
            S = S | {p}
    return {p: phi[p] / math.factorial(n) for p in players}
games_profitable = 0
games_total = 0
examples = []
for bits in range(256):
    subsets = [frozenset(s) for r in range(4) for s in itertools.combinations(range(3), r)]
    val = {s: (bits >> i) & 1 for i, s in enumerate(subsets)}
    val[frozenset()] = 0
    if val[frozenset({0, 1, 2})] == 0:
        continue
    games_total += 1
    v = lambda S: val[frozenset(S)]
    phi = shapley(v, [0, 1, 2])
    # player 0 splits into 0a, 0b: new game on {0a,0b,1,2} where a set's
    # value is v of the set with 0a/0b collapsed to 0 (both present = 0 once)
    def v2(S):
        S2 = set()
        for x in S:
            S2.add(0 if x in ("0a", "0b") else x)
        return val[frozenset(S2)]
    phi2 = shapley(v2, ["0a", "0b", 1, 2])
    gain = phi2["0a"] + phi2["0b"] - phi[0]
    if gain > 1e-9:
        games_profitable += 1
        if len(examples) < 3:
            examples.append({"game_bits": bits, "phi0": phi[0], "split_total": phi2["0a"] + phi2["0b"]})
out["D1"] = {"note_counts": "bit-assignments double-count each distinct game twice (the empty-set bit is forced to 0); distinct games = totals / 2, the fraction is unaffected",
             "boolean_games_3_players_grand_coalition_1": games_total,
             "games_where_sybil_split_strictly_profits": games_profitable,
             "fraction": games_profitable / games_total, "examples": examples}
print(f"D1: {games_profitable}/{games_total} Boolean 3-player games admit a profitable false-name split", flush=True)
save()

# ---- D4: exact LOO vs influence-function approximation (ridge) ----
rng = np.random.default_rng(4)
X = rng.normal(size=(10, 3))
y = X @ np.array([1.0, -2.0, 0.5]) + 0.3 * rng.normal(size=10)
lam = 1.0
def fit(Xa, ya):
    A = Xa.T @ Xa + lam * np.eye(Xa.shape[1])
    return np.linalg.solve(A, Xa.T @ ya)
theta = fit(X, y)
errs = []
for i in range(10):
    mask = np.ones(10, dtype=bool); mask[i] = False
    theta_loo = fit(X[mask], y[mask])
    exact = (theta_loo - theta)
    # influence approximation for ridge: d theta / d eps_i at eps=0 for
    # upweighting point i is -H^{-1} grad_i; LOO ~ -1/(n) * that direction
    H = (X.T @ X) / 10 + lam * np.eye(3)
    grad_i = -(X[i] * (y[i] - X[i] @ theta)) + 0 * theta  # data term gradient
    infl = np.linalg.solve(H, grad_i) / 10 * (10 / 9)  # LOO scaling heuristic
    approx = -infl
    errs.append({"point": i, "exact_change_norm": float(np.linalg.norm(exact)),
                 "approx_change_norm": float(np.linalg.norm(approx)),
                 "direction_cosine": float(exact @ approx / (np.linalg.norm(exact) * np.linalg.norm(approx) + 1e-12)),
                 "rel_error": float(np.linalg.norm(exact - approx) / (np.linalg.norm(exact) + 1e-12))})
out["D4"] = {"points": errs, "median_rel_error": float(np.median([e["rel_error"] for e in errs])),
             "worst_rel_error": float(np.max([e["rel_error"] for e in errs]))}
print(f"D4: influence-vs-LOO median rel error {out['D4']['median_rel_error']:.3f}, worst {out['D4']['worst_rel_error']:.3f}", flush=True)
save()

# ---- F3: CUSUM drift-detection simulation ----
def cusum_delay(rng, n_pre=200, drift=0.5, threshold=5.0, max_len=2000):
    # reference value k = drift/2; one-sided CUSUM on N(0,1) -> N(drift,1)
    s = 0.0
    x = np.concatenate([rng.normal(0, 1, n_pre), rng.normal(drift, 1, max_len)])
    for t, v in enumerate(x):
        s = max(0.0, s + v - drift / 2)
        if s > threshold and t >= n_pre:
            return t - n_pre
    return max_len
rows = []
for drift in [0.25, 0.5, 1.0]:
    delays = [cusum_delay(np.random.default_rng(1000 + 17 * i), drift=drift) for i in range(40)]
    rows.append({"drift": drift, "median_delay": float(np.median(delays)), "mean_delay": float(np.mean(delays))})
out["F3"] = {"cusum_threshold": 5.0, "runs_per_drift": 40, "rows": rows,
             "reading": "measured median delays 4.5 / 7.0 / 7.0 steps for drifts 0.25 / 0.5 / 1.0 at threshold 5 - NOT the clean 1/drift scaling: the CUSUM statistic enters the change point pre-elevated by the pre-change walk, so at this threshold the delay is dominated by headroom, not drift size. Reported as measured; the naive scaling claim is withdrawn"}
print(f"F3: CUSUM median delays {[(r['drift'], r['median_delay']) for r in rows]}", flush=True)
save()

# ---- E3: EDMD on a non-normal linear system ----
A = np.array([[0.9, 2.0], [0.0, 0.7]])       # non-normal (large off-diagonal)
true_eigs = np.linalg.eigvals(A)
def edmd_eigs(m, ntraj=40, seed=3):
    r = np.random.default_rng(seed)
    X0 = r.uniform(-1, 1, size=(ntraj, 2))
    X1 = X0 @ A.T
    # dictionary: monomials up to degree m in (x, y)
    def lift(Z):
        cols = [np.ones(len(Z)), Z[:, 0], Z[:, 1]]
        if m >= 2:
            cols += [Z[:, 0] ** 2, Z[:, 0] * Z[:, 1], Z[:, 1] ** 2]
        if m >= 3:
            cols += [Z[:, 0] ** 3, Z[:, 0] ** 2 * Z[:, 1], Z[:, 0] * Z[:, 1] ** 2, Z[:, 1] ** 3]
        return np.column_stack(cols)
    P0, P1 = lift(X0), lift(X1)
    K = np.linalg.lstsq(P0, P1, rcond=None)[0]
    return np.linalg.eigvals(K)
e3rows = []
for m in [1, 2, 3]:
    ev = edmd_eigs(m)
    # match the two dominant eigenvalues to the true ones
    cand = sorted(ev, key=lambda z: -abs(z))[:6]
    err = min(abs(c - t) for c in cand for t in true_eigs)
    e3rows.append({"dict_degree": m, "best_eig_error": float(err)})
out["E3"] = {"true_eigs": [str(t) for t in true_eigs], "rows": e3rows,
             "note": "degree-1 EDMD is exact for a linear system (control); higher dictionaries test spurious-spectrum behaviour"}
print(f"E3: EDMD best-eigenvalue errors by dictionary degree: {[(r['dict_degree'], round(r['best_eig_error'], 6)) for r in e3rows]}", flush=True)
save()

# ---- GT-33: thin-shell width of the isotropic cube ----
def thin_shell(n, samples=40000, seed=33):
    r = np.random.default_rng(seed + n)
    X = r.uniform(-math.sqrt(3), math.sqrt(3), size=(samples, n))  # isotropic cube: Var coord = 1
    r2 = (X ** 2).sum(axis=1) / n
    return float(np.sqrt(np.mean((r2 - 1) ** 2)) * math.sqrt(n))
ts = {n: thin_shell(n) for n in [2, 5, 10, 20, 40]}
out["GT-33"] = {"thin_shell_width_x_sqrt_n": ts,
                "reading": "KLS/thin-shell: the rescaled width stays O(1) (bounded, slowly varying) across n - consistent with the post-2020 polylog picture at this resolution"}
print(f"GT-33: thin-shell width x sqrt(n): { {k: round(v, 3) for k, v in ts.items()} }", flush=True)
save()

# ---- R5: own Z/2 persistence (Rips, dim <= 1) on a circle control ----
def rips_persistence(points, max_edge):
    n = len(points)
    D = np.sqrt(((points[:, None, :] - points[None, :, :]) ** 2).sum(axis=-1))
    edges = [(D[i, j], i, j) for i in range(n) for j in range(i + 1, n) if D[i, j] <= max_edge]
    edges.sort()
    tris = []
    adj = {i: set() for i in range(n)}
    for d, i, j in edges:
        adj[i].add(j); adj[j].add(i)
    for i in range(n):
        for j in adj[i]:
            if j > i:
                for k in adj[i] & adj[j]:
                    if k > j:
                        tris.append((max(D[i, j], D[j, k], D[i, k]), (i, j, k)))
    tris.sort()
    # simplices ordered by (filtration, dim): vertices at 0
    simp = [(0.0, 0, (i,)) for i in range(n)] + \
           [(d, 1, (i, j)) for d, i, j in edges] + \
           [(d, 2, t) for d, t in tris]
    simp.sort(key=lambda s: (s[0], s[1]))
    index = {s[2]: t for t, s in enumerate(simp)}
    def boundary(s):
        if s[1] == 0:
            return []
        vs = s[2]
        return [tuple(v for v in vs if v != vs[t]) for t in range(len(vs))]
    # standard reduction over GF(2), columns as sets
    low_of = {}
    col = {}
    pairs = []
    for t, s in enumerate(simp):
        c = {index[b] for b in boundary(s)}
        while c:
            l = max(c)
            if l in low_of:
                c ^= col[low_of[l]]
            else:
                low_of[l] = t
                col[t] = c
                pairs.append((simp[l][0], s[0], simp[l][1]))
                break
        else:
            pass
        if not c:
            col[t] = set()
    # pair (birth simplex l, death simplex t): the homology class is
    # born with l, so its dimension is dim(l) - an edge birth is an H1
    # class, a vertex birth is H0. (First version filtered H1 by
    # dim == 2 and reported an empty H1 list - an off-by-one in the
    # reporting filter, caught because the circle control MUST show a
    # long H1 bar.)
    h1 = sorted([(b, d) for (b, d, dim) in pairs if dim == 1], key=lambda x: -(x[1] - x[0]))
    h0 = sorted([(b, d) for (b, d, dim) in pairs if dim == 0], key=lambda x: -(x[1] - x[0]))
    # UNPAIRED creators = infinite bars (born, never killed inside the
    # capped filtration). The circle's main loop is one of these: it
    # dies only at edge ~sqrt(3), beyond the 1.2 cap. The first two
    # versions of this batch missed it - v1 filtered the wrong
    # dimension, v2 reported only finite bars.
    paired_births = set(low_of.keys())
    infinite = [(simp[t][0], simp[t][1]) for t in range(len(simp))
                if not col.get(t) and t not in paired_births]
    return h0, h1, infinite
r = np.random.default_rng(5)
theta = np.sort(r.uniform(0, 2 * np.pi, 60))
circle = np.column_stack([np.cos(theta), np.sin(theta)]) + 0.02 * r.normal(size=(60, 2))
h0, h1, infinite = rips_persistence(circle, max_edge=1.2)
long_h1 = [(b, d) for (b, d) in h1 if d - b > 0.3]
inf_h1 = [(b, dim) for (b, dim) in infinite if dim == 1]
out["R5"] = {"object": "60 noisy points on the unit circle, Rips filtration (own Z/2 reduction)",
             "h1_finite_bars_longer_than_0.3": len(long_h1),
             "h1_infinite_bars": inf_h1,
             "control": "exactly one long H1 bar (the circle's loop) - it is the infinite bar, born at the loop-closing edge length"}
print(f"R5: circle persistence: infinite H1 bars {inf_h1} (control expects exactly 1); long finite H1 bars: {len(long_h1)}", flush=True)
assert len(inf_h1) == 1, "circle control failed"
save()
print("EB-5 DONE")
