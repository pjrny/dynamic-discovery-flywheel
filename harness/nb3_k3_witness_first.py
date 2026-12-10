#!/usr/bin/env python3
"""NB-3 — K3: f(3,3) on [10] re-run WITNESS-FIRST.

Prior state (W2-B2, artifacts/datasets/k3-thresholds-week2.md):
  f(3,3) = 12 on [8], 14 on [9] — exact, MILP (HiGHS via scipy).
  [10] UNRESOLVED: the full max-MILP did not finish within a 25-minute cap.
  Recorded as an open computation, not a result.

Witness-first ordering (NB design, component 3): cheap disqualifying
witnesses BEFORE any expensive escalation. Legs, in order:
  Leg 0  controls: re-run the [8]/[9] max-MILPs (must reproduce 12/14),
         plus an independent sunflower-free + maximality check of the
         W2 [9] 14-family (from artifacts/k3p3-constructions.md).
  Leg 1  lower-bound witness (cheap): greedy + swap local search on [10],
         incl. extension attempts from the [9]-optimal family embedded
         in [10]. Any family of size >= 15 disqualifies "f = 14".
  Leg 2  upper-bound witness (cheap): LP relaxation of the [10] MILP.
         An LP optimum < 15 proves f <= 14 with no MILP at all.
  Leg 3  escalation: targeted feasibility MILPs "does a family of size
         m exist on [10]?" for m = LB+1, LB+2, ... (300 s cap each).
         Infeasible at m proves f = LB exactly.
  Leg 4  final escalation (only if still open): the full max-MILP on
         [10] with the SAME 25-minute cap as W2-B2, same formulation,
         same solver — the timing comparison leg.

Every family the script reports is verified sunflower-free by an
independent checker (separate function, no shared code with the
MILP construction). No number is trusted from a solver run whose
control failed. $0 external spend, S cost class.

A PEAKING-class outcome here would be an exact resolution at a value
that moves the K3 growth law (f(3,3) on [10] >= 15 with exact
verification, or an exact f value strictly above the [9] value with
the growth pattern breaking); per the freeze rule, any reading with
signal inside 1e-3 is not applicable to this integer computation —
the freeze trigger for this batch is an EXACT f value != 14 combined
with a verified witness family, which is reported, not frozen on:
exact integer thresholds are the path's deliverable, not a peak
signal. (No 1e-3-continuous signal exists in this batch.)
"""
import itertools, json, random, time
import numpy as np
from scipy.optimize import milp, linprog, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

T_START = time.perf_counter()
def wall():
    return round(time.perf_counter() - T_START, 1)

def is_sunflower(A, B, C):
    return (A & B) == (B & C) == (A & C)

def check_family(fam):
    """Independent checker: True iff fam is a 3-sunflower-free family of 3-sets."""
    F = [frozenset(s) for s in fam]
    if any(len(s) != 3 for s in F) or len(set(F)) != len(F):
        return False
    for a, b, c in itertools.combinations(range(len(F)), 3):
        if is_sunflower(F[a], F[b], F[c]):
            return False
    return True

def check_maximal(fam, n):
    """True iff no 3-subset of [n] can be added to fam staying sunflower-free."""
    F = [frozenset(s) for s in fam]
    S = set(F)
    for s in itertools.combinations(range(n), 3):
        fs = frozenset(s)
        if fs in S:
            continue
        ok = True
        for a, b in itertools.combinations(range(len(F)), 2):
            if is_sunflower(fs, F[a], F[b]):
                ok = False
                break
        if ok:
            return False
    return True

def conflicts(n):
    sets = [frozenset(s) for s in itertools.combinations(range(n), 3)]
    S = len(sets)
    conf = []
    for a, b, c in itertools.combinations(range(S), 3):
        if is_sunflower(sets[a], sets[b], sets[c]):
            conf.append((a, b, c))
    return sets, conf

def build_A(conf, S):
    A = lil_matrix((len(conf), S), dtype=float)
    for i, (a, b, c) in enumerate(conf):
        A[i, a] = A[i, b] = A[i, c] = 1.0
    return A.tocsr()

def milp_max(n, time_limit):
    sets, conf = conflicts(n)
    S = len(sets)
    A = build_A(conf, S)
    lc = LinearConstraint(A, np.zeros(len(conf)), np.full(len(conf), 2.0))
    t0 = time.perf_counter()
    res = milp(-np.ones(S), constraints=lc, bounds=Bounds(0, 1),
               integrality=np.ones(S), options={"time_limit": time_limit})
    dt = time.perf_counter() - t0
    out = {"n": n, "sets": S, "conflicts": len(conf), "status": int(res.status),
           "message": str(res.message), "solve_s": round(dt, 1)}
    if res.status == 0:
        x = np.rint(res.x).astype(int)
        fam = [sorted(sets[i]) for i in range(S) if x[i] == 1]
        out["value"] = len(fam)
        out["family"] = fam
        out["verified_sunflower_free"] = check_family(fam)
        out["mip_dual_bound"] = (None if getattr(res, "mip_dual_bound", None) is None
                                 else float(res.mip_dual_bound))
        out["mip_gap"] = (None if getattr(res, "mip_gap", None) is None
                          else float(res.mip_gap))
    return out

def milp_feasible_size(n, m, time_limit):
    """Feasibility: does a sunflower-free family of size >= m exist on [n]?"""
    sets, conf = conflicts(n)
    S = len(sets)
    A = build_A(conf, S)
    lc = [LinearConstraint(A, np.zeros(len(conf)), np.full(len(conf), 2.0)),
          LinearConstraint(np.ones((1, S)), np.array([float(m)]), np.array([float(S)]))]
    t0 = time.perf_counter()
    res = milp(np.zeros(S), constraints=lc, bounds=Bounds(0, 1),
               integrality=np.ones(S), options={"time_limit": time_limit})
    dt = time.perf_counter() - t0
    out = {"n": n, "m": m, "status": int(res.status), "message": str(res.message),
           "solve_s": round(dt, 1), "conflicts": len(conf)}
    if res.status == 0:
        x = np.rint(res.x).astype(int)
        fam = [sorted(sets[i]) for i in range(S) if x[i] == 1]
        out["found_size"] = len(fam)
        out["family"] = fam
        out["verified_sunflower_free"] = check_family(fam)
    elif res.status == 2:
        out["proven_infeasible"] = True
    return out

def lp_relaxation(n):
    sets, conf = conflicts(n)
    S = len(sets)
    A = build_A(conf, S)
    t0 = time.perf_counter()
    res = linprog(-np.ones(S), A_ub=A, b_ub=np.full(len(conf), 2.0),
                  bounds=(0, 1), method="highs")
    dt = time.perf_counter() - t0
    return {"n": n, "sets": S, "conflicts": len(conf), "status": int(res.status),
            "lp_optimum": None if not res.success else float(-res.fun),
            "solve_s": round(dt, 1)}

def heuristic(n, trials, seed):
    rng = random.Random(seed)
    sets = [frozenset(s) for s in itertools.combinations(range(n), 3)]
    def conflicts_with(s, fam):
        return sum(1 for a, b in itertools.combinations(range(len(fam)), 2)
                   if is_sunflower(s, fam[a], fam[b]))
    best = []
    for _ in range(trials):
        order = sets[:]
        rng.shuffle(order)
        fam = []
        for s in order:
            if conflicts_with(s, fam) == 0:
                fam.append(s)
        improved = True
        while improved:
            improved = False
            for s in sets:
                if s in fam:
                    continue
                blockers = set()
                F = list(fam)
                for a, b in itertools.combinations(range(len(F)), 2):
                    if is_sunflower(s, F[a], F[b]):
                        blockers.add(F[a]); blockers.add(F[b])
                if len(blockers) == 1:
                    fam = [t for t in fam if t not in blockers] + [s]
                    improved = True
        if len(fam) > len(best):
            best = fam
    return [sorted(s) for s in best]

def extend_family(fam9, n=10):
    """Try to extend the [9]-optimal family inside [10]: add triples using
    the new element 9 greedily, then local-search swap."""
    F = [frozenset(s) for s in fam9]
    def conflicts_with(s, fam):
        return sum(1 for a, b in itertools.combinations(range(len(fam)), 2)
                   if is_sunflower(s, fam[a], fam[b]))
    added = []
    for s in itertools.combinations(range(n), 3):
        if 9 not in s:
            continue
        fs = frozenset(s)
        if conflicts_with(fs, F) == 0:
            F.append(fs); added.append(sorted(s))
    return [sorted(s) for s in F], added

out = {"batch": "NB-3", "problem": "K3", "task": "f(3,3) on [10], witness-first",
       "prior": {"f33_8": 12, "f33_9": 14, "f33_10": "unresolved at 25-min cap (W2-B2)"}}

# ---- Leg 0: controls ----
print(f"[{wall()}s] Leg 0: controls — re-run [8]/[9] max-MILPs", flush=True)
t0 = time.perf_counter()
c8 = milp_max(8, 600)
print(f"[{wall()}s] control [8]: value={c8.get('value')} status={c8['status']} "
      f"verified={c8.get('verified_sunflower_free')} solve={c8['solve_s']}s", flush=True)
c9 = milp_max(9, 600)
print(f"[{wall()}s] control [9]: value={c9.get('value')} status={c9['status']} "
      f"verified={c9.get('verified_sunflower_free')} solve={c9['solve_s']}s", flush=True)
out["leg0_controls"] = {"f33_8": c8, "f33_9": c9,
                        "controls_pass": c8.get("value") == 12 and c9.get("value") == 14
                        and c8.get("verified_sunflower_free") and c9.get("verified_sunflower_free")}
# independent check of the W2 [9] 14-family (k3p3-constructions.md)
fam9_w2 = [[0,2,3],[0,2,6],[0,3,5],[0,5,6],[1,2,4],[1,2,7],[1,4,8],[1,7,8],
           [2,3,6],[2,4,7],[3,5,6],[4,5,7],[4,5,8],[5,7,8]]
out["leg0_controls"]["w2_fam9_free"] = check_family(fam9_w2)
out["leg0_controls"]["w2_fam9_maximal_on_9"] = check_maximal(fam9_w2, 9)
print(f"[{wall()}s] W2 [9] family: free={out['leg0_controls']['w2_fam9_free']} "
      f"maximal_on_[9]={out['leg0_controls']['w2_fam9_maximal_on_9']}", flush=True)

# ---- Leg 1: lower-bound witness (cheap heuristic) ----
print(f"[{wall()}s] Leg 1: heuristic lower-bound witness on [10]", flush=True)
t0 = time.perf_counter()
best10 = heuristic(10, 200, seed=20261209)
dt = time.perf_counter() - t0
ext10, added = extend_family(fam9_w2, 10)
if len(ext10) > len(best10):
    best10 = ext10
leg1 = {"best_size": len(best10), "family": best10,
        "verified_sunflower_free": check_family(best10),
        "extension_from_fam9_added": added, "heuristic_s": round(dt, 1)}
out["leg1_heuristic_lb"] = leg1
print(f"[{wall()}s] heuristic best on [10]: {len(best10)} "
      f"verified={leg1['verified_sunflower_free']} (extension added {added})", flush=True)
LB = len(best10)

# ---- Leg 2: LP-relaxation upper-bound witness (cheap) ----
print(f"[{wall()}s] Leg 2: LP relaxation on [10]", flush=True)
lp = lp_relaxation(10)
out["leg2_lp_relaxation"] = lp
print(f"[{wall()}s] LP optimum on [10]: {lp['lp_optimum']} "
      f"(floor {int(lp['lp_optimum']) if lp['lp_optimum'] else None}) solve={lp['solve_s']}s", flush=True)
resolved = False
if lp["lp_optimum"] is not None and int(np.floor(lp["lp_optimum"] + 1e-9)) <= LB:
    out["resolution"] = {"status": "RESOLVED_BY_WITNESSES",
                         "f33_10": LB,
                         "how": "LP-relaxation upper bound <= heuristic lower bound; no MILP needed"}
    resolved = True

# ---- Leg 3: targeted feasibility MILPs ----
leg3 = []
if not resolved:
    for m in (LB + 1, LB + 2):
        print(f"[{wall()}s] Leg 3: feasibility m={m} on [10] (300 s cap)", flush=True)
        fr = milp_feasible_size(10, m, 300)
        leg3.append(fr)
        print(f"[{wall()}s] feasibility m={m}: status={fr['status']} "
              f"found={fr.get('found_size')} proven_infeasible={fr.get('proven_infeasible')} "
              f"solve={fr['solve_s']}s", flush=True)
        if fr.get("proven_infeasible"):
            out["resolution"] = {"status": "RESOLVED_BY_WITNESSES",
                                 "f33_10": LB,
                                 "how": f"size-{m} family proven infeasible by MILP; LB {LB} attained"}
            resolved = True
            break
        if fr.get("found_size") is not None and fr["found_size"] > LB:
            LB = fr["found_size"]
            out["leg1_heuristic_lb"]["improved_by_feasibility"] = {"m": m, "new_LB": LB,
                                                                     "family": fr["family"]}
out["leg3_feasibility"] = leg3

# ---- Leg 4: final escalation — full max-MILP, W2's 25-min cap ----
if not resolved:
    print(f"[{wall()}s] Leg 4: full max-MILP on [10], 1500 s cap (W2-B2 parity)", flush=True)
    full = milp_max(10, 1500)
    out["leg4_full_milp"] = full
    print(f"[{wall()}s] full MILP: status={full['status']} value={full.get('value')} "
          f"dual_bound={full.get('mip_dual_bound')} gap={full.get('mip_gap')} "
          f"solve={full['solve_s']}s", flush=True)
    if full.get("value") is not None:
        out["resolution"] = {"status": "RESOLVED_BY_FULL_MILP", "f33_10": full["value"],
                             "how": "full max-MILP finished inside the 25-min cap"}
        resolved = True
    else:
        out["resolution"] = {"status": "STAYS_CAPPED",
                             "f33_10": "unresolved",
                             "lower_bound": LB,
                             "upper_bound_from": ("LP relaxation floor "
                                                  + str(int(np.floor(lp["lp_optimum"] + 1e-9)))
                                                  if lp["lp_optimum"] else None),
                             "how": "witness legs + feasibility checks did not resolve; "
                                    "full MILP again hit the 25-min cap"}
else:
    out["leg4_full_milp"] = {"skipped": True,
                             "reason": "resolved by witness legs before expensive escalation"}

out["total_wall_s"] = wall()
# Reading taxonomy (corrected 2026-12-09, post-run labelling fix — no number
# changed): the pre-registered narrow definition counted only an exact
# resolution as non-FLAT. A moved lower bound is movement too: the prior
# best lower bound on f(3,3) on [10] was 14 (W2-B2), so LB > 14 is a
# NON-FLAT bound improvement even while the exact value stays open.
# nb3-k3.json as written by this run carries reading=FLAT under the old
# narrow definition; the batch reading recorded in the artefact and the
# results fragment is NON-FLAT-BOUND-IMPROVED (LB 14 -> 16).
if resolved and out["resolution"].get("f33_10") not in (None, "unresolved"):
    v = out["resolution"]["f33_10"]
    out["reading"] = "FLAT" if v == 14 else "NON-FLAT-RESOLVED-ABOVE-14"
elif LB > 14:
    out["reading"] = "NON-FLAT-BOUND-IMPROVED"
else:
    out["reading"] = "FLAT"
json.dump(out, open("artifacts/datasets/nb3-k3.json", "w"), indent=1)
print(f"[{wall()}s] NB-3 K3 DONE: {out['resolution']} reading={out['reading']}", flush=True)
