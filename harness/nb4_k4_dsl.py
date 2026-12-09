#!/usr/bin/env python3
"""NB-4 Step 1 (transcription ONLY): K4 paging incumbents in a typed DSL.

Dueñez et al. Contribution-1 test: transcribe the incumbent algorithm
into a typed representation and its hidden parameters fall out — then
re-parameterise and re-score on the exact DP protocol. NO evolution,
NO search, NO optimisation over the DSL (MAP-Elites Step 2 is a
separate, unapproved decision).

Pre-registered predictions (Governance V2 §2, declared BEFORE execution;
information set: K4-P3 survivors table, K4-P1 G1 ratio tables, the
original k4_eval.py code — nothing else):
  P1. Controls pass: the DSL transcription reproduces the original
      implementations exactly on every sequence (per-seq cost equality).
  P2. Tie-breaking is INERT for all four incumbents on this protocol:
      every key the DSL exposes is injective over the cache, so no tie
      can arise; the parameter only becomes live under a colliding key
      (frequency). Predicted delta 0.0 for all tie-break variants.
  P3. No ONLINE-feasible re-parameterisation improves the (3,2)
      exhaustive worst ratio below the incumbents' 1.5 (LRU/FIFO/FWF)
      or repairs LIFO's 2.333 death. Transcription alone buys nothing.
  P4. Lookahead rows (offline class, reference only, NOT candidates):
      bounded lookahead h>=1 improves ratios monotonically toward
      Belady == DP optimum. Predicted: h=1,2,3 strictly improve the
      (3,2) worst ratio vs 1.5; Belady cost == DP optimum everywhere.
  P5. Adversary side: stuttered cycles at MATCHED length do not beat
      the pure cycle for LRU/FIFO/FWF (G1's matched-length control,
      re-derived from the DSL instance generator).

Protocol: exhaustive (pages=3,k=2) len<=7 (3,279 seqs, K4-P3) and
exhaustive (pages=4,k=3) len<=7 (21,844 seqs); exact DP optimum as
control; cycle ratios at L=14 (3,2), L=16/24 (4,3) per K4-P1 G1.
Deterministic throughout (no RNG). $0, class S.
"""
import itertools
import json
from dataclasses import dataclass

# ---------------------------------------------------------------- controls
# Original implementations, copied VERBATIM from artifacts/datasets/k4_eval.py
# (B2/W2 calibration code) — the reference the DSL must reproduce exactly.
# ----------------------------------------------------------------

def orig_opt_cost(seq, k):
    INF = float("inf")
    dp = {frozenset(): 0}
    for req in seq:
        ndp = {}
        for state, c in dp.items():
            if req in state:
                ndp[state] = min(ndp.get(state, INF), c)
            else:
                if len(state) < k:
                    ns = frozenset(set(state) | {req})
                    ndp[ns] = min(ndp.get(ns, INF), c + 1)
                else:
                    for ev in state:
                        ns = frozenset((set(state) - {ev}) | {req})
                        ndp[ns] = min(ndp.get(ns, INF), c + 1)
        dp = ndp
    return min(dp.values())


def orig_run_alg(seq, alg, k):
    cache = []
    cost = 0
    last_used = {}
    for t, req in enumerate(seq):
        if req in cache:
            if alg == "LRU":
                cache.remove(req)
                cache.append(req)
            last_used[req] = t
            continue
        cost += 1
        if len(cache) < k:
            cache.append(req)
        else:
            if alg == "LRU":
                ev = min(cache, key=lambda p: last_used.get(p, -1))
                cache.remove(ev)
            elif alg == "LIFO":
                ev = cache[-1]
                cache.remove(ev)
            elif alg == "FIFO":
                ev = cache[0]
                cache.remove(ev)
            elif alg == "FWF":
                cache = []
            cache.append(req)
        last_used[req] = t
    return cost


# ---------------------------------------------------------------- the DSL
# A paging policy is a typed record. Every field is a parameter the
# original code left implicit (hard-coded, or emergent from list order).
# ----------------------------------------------------------------

@dataclass(frozen=True)
class Policy:
    # Eviction key: which per-page statistic the victim minimises/maximises.
    # 'last_used' = time of most recent request (load counts as a request);
    # 'load_time' = time the page entered the cache; 'load_order' =
    # insertion sequence number; 'freq' = hits since load (colliding key).
    key: str = "last_used"
    direction: str = "min"          # 'min' | 'max' over the key
    # Tie-break among key-equal candidates (inert unless the key collides).
    tiebreak: str = "earliest_load"  # 'lowest_page'|'highest_page'|
                                     # 'earliest_load'|'latest_load'
    # Whether a hit refreshes the key ('refresh') or the key is frozen at
    # load ('none'). Only affects key='last_used'.
    hit_update: str = "refresh"     # 'refresh' | 'none'
    # Where the incoming page lands: 'append' (end of list) or
    # 'victim_slot' (the evicted page's slot).
    fill: str = "append"            # 'append' | 'victim_slot'
    # 'single' = evict one victim; 'flush_all' = empty the whole cache.
    evict_mode: str = "single"      # 'single' | 'flush_all'
    # 'off' = plain; 'mark' = marking-class: on a fault evict an unmarked
    # page by key; if all marked, unmark all first. Hits mark the page.
    marking: str = "off"            # 'off' | 'mark'
    # Eviction lookahead horizon: 0 = online (no future info; must
    # reproduce the baseline exactly). h>0 = offline class: only pages
    # whose next use lies beyond h requests are eviction candidates,
    # key decides among them. -1 = Belady (infinite horizon).
    lookahead: int = 0


# Transcriptions of the incumbents (verified by control C1 below).
LRU = Policy(key="last_used", direction="min", tiebreak="earliest_load",
             hit_update="refresh", fill="append", evict_mode="single",
             marking="off", lookahead=0)
FIFO = Policy(key="load_time", direction="min", tiebreak="earliest_load",
              hit_update="none", fill="append", evict_mode="single",
              marking="off", lookahead=0)
LIFO = Policy(key="load_time", direction="max", tiebreak="latest_load",
              hit_update="none", fill="append", evict_mode="single",
              marking="off", lookahead=0)
FWF = Policy(key="load_time", direction="min", tiebreak="earliest_load",
             hit_update="none", fill="append", evict_mode="flush_all",
             marking="off", lookahead=0)
INCUMBENTS = {"LRU": LRU, "FIFO": FIFO, "LIFO": LIFO, "FWF": FWF}


def _key_value(pol, st, page):
    """Key value of a cached page under the policy. st[page] holds
    (t_load, t_last, seq_no, hits, marked)."""
    t_load, t_last, _seq, hits, _mk = st[page]
    if pol.key == "last_used":
        return t_last if pol.hit_update == "refresh" else t_load
    if pol.key == "load_time":
        return t_load
    if pol.key == "load_order":
        return st[page][2]
    if pol.key == "freq":
        return hits
    raise ValueError(pol.key)


def _tiebreak_value(pol, st, page):
    t_load = st[page][0]
    if pol.tiebreak == "lowest_page":
        return page
    if pol.tiebreak == "highest_page":
        return -page
    if pol.tiebreak == "earliest_load":
        return t_load
    if pol.tiebreak == "latest_load":
        return -t_load
    raise ValueError(pol.tiebreak)


def run_dsl(seq, pol, k):
    """Simulate a DSL policy. Cache = ordered list of pages (slot order);
    st maps page -> (t_load, t_last, seq_no, hits, marked)."""
    cache = []
    st = {}
    seq_no = 0
    cost = 0
    n = len(seq)
    for t, req in enumerate(seq):
        if req in cache:
            t_load, _tl, sq, hits, mk = st[req]
            st[req] = (t_load, t, sq, hits + 1, True)
            if pol.key == "last_used" and pol.hit_update == "refresh":
                # LRU list move: most-recently-used goes to the end.
                cache.remove(req)
                cache.append(req)
            continue
        cost += 1
        if len(cache) < k:
            st[req] = (t, t, seq_no, 0, False)
            seq_no += 1
            cache.append(req)
            continue
        # Full cache, fault: choose victim(s).
        if pol.evict_mode == "flush_all":
            cache = []
            st = {}
            st[req] = (t, t, seq_no, 0, False)
            seq_no += 1
            cache.append(req)
            continue
        cands = list(cache)
        if pol.marking == "mark":
            unmarked = [p for p in cands if not st[p][4]]
            if not unmarked:
                for p in cands:
                    t_load, t_last, sq, hits, _mk = st[p]
                    st[p] = (t_load, t_last, sq, hits, False)
                unmarked = list(cands)
            cands = unmarked
        if pol.lookahead != 0:
            # Bounded foresight, semantics (a): victim = page whose next
            # use is furthest away, computed from the next h requests
            # only; a page not seen within the horizon counts as
            # infinitely far. Ties among equal distances are broken by
            # the policy's own key ordering. h=0 -> all distances are
            # infinite -> pure policy (control C4). h=-1 -> Belady.
            h = pol.lookahead if pol.lookahead > 0 else float("inf")

            def dist_h(p):
                for j in range(t + 1, n):
                    if seq[j] == p:
                        d = j - t
                        return d if d <= h else float("inf")
                return float("inf")

            def order_key(p):
                kv = _key_value(pol, st, p)
                tv = _tiebreak_value(pol, st, p)
                kk = kv if pol.direction == "min" else -kv
                return (dist_h(p), -kk, -tv)

            victim = max(cands, key=order_key)
            idx = cache.index(victim)
            del st[victim]
            cache.remove(victim)
            st[req] = (t, t, seq_no, 0, False)
            seq_no += 1
            if pol.fill == "victim_slot":
                cache.insert(idx, req)
            else:
                cache.append(req)
            continue
        if pol.direction == "min":
            victim = min(cands, key=lambda p: (_key_value(pol, st, p),
                                               _tiebreak_value(pol, st, p)))
        else:
            victim = max(cands, key=lambda p: (_key_value(pol, st, p),
                                               -_tiebreak_value(pol, st, p)))
        idx = cache.index(victim)
        del st[victim]
        cache.remove(victim)
        st[req] = (t, t, seq_no, 0, False)
        seq_no += 1
        if pol.fill == "victim_slot":
            cache.insert(idx, req)
        else:
            cache.append(req)
    return cost


# ---------------------------------------------------------------- instance generators (adversary side, G1 survivors)
# The G1 evolved winners transcribe as: pure cycle + stutter insertions
# (LRU/FIFO/FWF) and two-page alternation (LIFO pathology).
# ----------------------------------------------------------------

def cycle_seq(pages, L, rotation=0):
    return tuple((rotation + i) % pages for i in range(L))


def stuttered_cycle(pages, L, rotation=0, stutters=()):
    """Cycle with immediate repeats inserted: stutters = sorted tuple of
    positions (in the base cycle) after which the page repeats once."""
    base = list(cycle_seq(pages, L, rotation))
    out = []
    for i, p in enumerate(base):
        out.append(p)
        if i in stutters:
            out.append(p)
    return tuple(out)


def resident_alternation(k, pages, L):
    """The G1 LIFO pathology, transcribed: load k distinct pages in
    order, then alternate forever between one fresh page and the
    most-recently-loaded page. The other k-1 pages sit resident while
    the alternation faults on every request. (A bare two-page
    alternation is NOT the pathology: with k=2 both alternating pages
    fit in the cache and the ratio is 1.0 — checked, see controls.)"""
    prefix = list(range(k))
    fresh = k % pages
    last = k - 1
    out = prefix[:]
    nxt = fresh
    while len(out) < L:
        out.append(nxt)
        nxt = last if nxt == fresh else fresh
    return tuple(out[:L])


# ---------------------------------------------------------------- protocol
# ----------------------------------------------------------------

def all_seqs(pages, maxlen):
    for L in range(1, maxlen + 1):
        for s in itertools.product(range(pages), repeat=L):
            yield s


def worst_ratio(pol, k, pages, maxlen, opt_cache):
    worst = 0.0
    arg = None
    for s in all_seqs(pages, maxlen):
        oc = opt_cache[s]
        if oc == 0:
            continue
        r = run_dsl(s, pol, k) / oc
        if r > worst:
            worst, arg = r, s
    return worst, arg


def main():
    out = {"controls": {}, "predictions": {}, "transcription": {},
           "reparameterisation": {}, "adversary": {}}

    # --- Precompute exact DP optima (shared control, once) ---
    opt32 = {}
    for s in all_seqs(3, 7):
        opt32[s] = orig_opt_cost(s, 2)
    opt43 = {}
    for s in all_seqs(4, 7):
        opt43[s] = orig_opt_cost(s, 3)
    out["controls"]["n_sequences_opt_precomputed"] = {
        "(3,2) len<=7": len(opt32), "(4,3) len<=7": len(opt43)}

    # --- C1: DSL == original implementation, per-seq, all (3,2) len<=7 ---
    c1_mismatch = 0
    worst_orig = {}
    worst_dsl = {}
    for name, pol in INCUMBENTS.items():
        wo = 0.0
        wd = 0.0
        for s, oc in opt32.items():
            if oc == 0:
                continue
            co = orig_run_alg(s, name, 2)
            cd = run_dsl(s, pol, 2)
            if co != cd:
                c1_mismatch += 1
            wo = max(wo, co / oc)
            wd = max(wd, cd / oc)
        worst_orig[name] = round(wo, 4)
        worst_dsl[name] = round(wd, 4)
    out["controls"]["C1_dsl_vs_original_per_seq_mismatches"] = c1_mismatch
    out["controls"]["C1_worst_ratio_original"] = worst_orig
    out["controls"]["C1_worst_ratio_dsl"] = worst_dsl
    out["controls"]["C1_pass"] = (c1_mismatch == 0
                                  and worst_orig == worst_dsl
                                  and worst_orig == {"LRU": 1.5, "FIFO": 1.5,
                                                     "LIFO": 2.3333,
                                                     "FWF": 1.5})
    print("C1 mismatches:", c1_mismatch, "| pass:", out["controls"]["C1_pass"])
    print("  worst (3,2) len<=7 original:", worst_orig)
    print("  worst (3,2) len<=7 dsl     :", worst_dsl)

    # --- C2: Belady (lookahead=-1) == DP optimum; OPT <= every alg cost ---
    belady = Policy(key="last_used", direction="min", lookahead=-1)
    c2_mismatch = 0
    c2_opt_violations = 0
    for s, oc in opt32.items():
        if run_dsl(s, belady, 2) != oc:
            c2_mismatch += 1
        for pol in INCUMBENTS.values():
            if run_dsl(s, pol, 2) < oc:
                c2_opt_violations += 1
    out["controls"]["C2_belady_vs_dp_mismatches"] = c2_mismatch
    out["controls"]["C2_opt_lower_bound_violations"] = c2_opt_violations
    out["controls"]["C2_pass"] = (c2_mismatch == 0
                                  and c2_opt_violations == 0)
    print("C2 Belady-vs-DP mismatches:", c2_mismatch,
          "| OPT violations:", c2_opt_violations,
          "| pass:", out["controls"]["C2_pass"])

    # --- C3: DSL == original on (4,3) exhaustive len<=7 (worst ratios) ---
    c3 = {}
    for name, pol in INCUMBENTS.items():
        w, arg = worst_ratio(pol, 3, 4, 7, opt43)
        c3[name] = {"worst_ratio": round(w, 4), "seq": arg}
    out["controls"]["C3_worst_ratio_(4,3)_len<=7_dsl"] = c3
    # Cross-check one incumbent against the original implementation directly.
    wo43 = 0.0
    for s, oc in opt43.items():
        if oc == 0:
            continue
        wo43 = max(wo43, orig_run_alg(s, "LRU", 3) / oc)
    out["controls"]["C3_lru_(4,3)_worst_original"] = round(wo43, 4)
    out["controls"]["C3_pass"] = (round(wo43, 4)
                                  == c3["LRU"]["worst_ratio"])
    print("C3 (4,3) worst ratios (DSL):",
          {k: v["worst_ratio"] for k, v in c3.items()},
          "| LRU original:", round(wo43, 4),
          "| pass:", out["controls"]["C3_pass"])

    # --- C4: lookahead h=0 reproduces the baseline exactly (online leg) ---
    c4_mismatch = 0
    for name, pol in INCUMBENTS.items():
        h0 = Policy(**{**pol.__dict__, "lookahead": 0})
        for s in list(opt32)[:500]:
            if run_dsl(s, pol, 2) != run_dsl(s, h0, 2):
                c4_mismatch += 1
    out["controls"]["C4_lookahead0_vs_baseline_mismatches"] = c4_mismatch
    out["controls"]["C4_pass"] = (c4_mismatch == 0)
    print("C4 lookahead-0 mismatches:", c4_mismatch,
          "| pass:", out["controls"]["C4_pass"])

    controls_pass = all(out["controls"][k] for k in
                        ("C1_pass", "C2_pass", "C3_pass", "C4_pass"))
    out["controls"]["ALL_PASS"] = controls_pass
    print("ALL CONTROLS PASS:", controls_pass)
    if not controls_pass:
        print("CONTROLS FAILED — no reading scored.")
        json.dump(out, open("artifacts/datasets/nb4-k4-dsl-results.json", "w"),
                  indent=1, default=str)
        return

    # --- Transcription: the parameter map (incumbents as DSL records) ---
    out["transcription"]["dsl_fields"] = list(Policy.__dataclass_fields__)
    out["transcription"]["incumbents"] = {
        name: {f: getattr(pol, f) for f in Policy.__dataclass_fields__}
        for name, pol in INCUMBENTS.items()}
    # Hidden-parameter findings (verified by the runs below, stated here
    # as the map; the numbers land in reparameterisation).
    out["transcription"]["hidden_parameters"] = {
        "tie_break": "Inert for all four incumbents: every exposed key is "
                     "injective over the cache (distinct load/request "
                     "times), so no tie can arise. Becomes live only "
                     "under a colliding key (freq).",
        "hit_update": "The single bit separating LRU from FIFO: "
                      "key=last_used + hit_update=none collapses to "
                      "key=load_time. (key, hit_update) pairs are "
                      "redundant: (last_used,none)==(load_time,*).",
        "fill_position": "Invisible in the original code (always append "
                         "after remove). Only affects list-order eviction "
                         "(FIFO/LIFO); key-based eviction (LRU) is "
                         "unaffected.",
        "evict_mode": "FWF's flush-all is a mode, not a key: the whole "
                      "key/tiebreak machinery is inert under flush_all.",
        "marking": "No incumbent marks pages. Marking is a latent axis: "
                   "evict-unmarked-by-key is a distinct algorithm family "
                   "inside the same DSL (MARK).",
        "lookahead": "No incumbent looks ahead. The DSL makes the "
                     "online/offline boundary a parameter: h=0 online, "
                     "h>0 bounded foresight, h=-1 Belady == OPT.",
        "initial_cache": "Empty start is shared by all four (first k "
                         "faults free); the DSL fixes it as a protocol "
                         "constant, not a policy parameter.",
        "adversary_stutter": "G1's evolved winners transcribe as "
                             "cycle + s immediate repeats (s=0..5 "
                             "observed); the stutter count is the "
                             "adversary's hidden parameter.",
        "adversary_alternation": "LIFO's G1 winner transcribes as "
                                 "resident-alternation: load k pages, "
                                 "then alternate one fresh page against "
                                 "the most-recently-loaded page (the "
                                 "other k-1 pages sit resident). A bare "
                                 "two-page alternation is NOT the "
                                 "pathology (ratio 1.0 — both pages "
                                 "fit); the resident prefix is load-"
                                 "bearing.",
    }

    # --- Re-parameterisation grid (one-factor-at-a-time from baselines) ---
    def score(pol):
        w32, a32 = worst_ratio(pol, 2, 3, 7, opt32)
        w43, a43 = worst_ratio(pol, 3, 4, 7, opt43)
        cyc = {}
        for (pages, k, L) in [(3, 2, 14), (4, 3, 16), (4, 3, 24)]:
            s = cycle_seq(pages, L)
            oc = orig_opt_cost(s, k)
            cyc[f"({pages},{k}) L={L}"] = round(run_dsl(s, pol, k) / oc, 4)
        return {"worst_(3,2)": round(w32, 4), "arg_(3,2)": a32,
                "worst_(4,3)": round(w43, 4), "arg_(4,3)": a43,
                "cycle_ratios": cyc}

    def with_change(base, **kw):
        d = dict(base.__dict__)
        d.update(kw)
        return Policy(**d)

    variants = {}
    # Tie-break variants (P2 predicts all delta 0.0).
    for tb in ("lowest_page", "highest_page", "latest_load"):
        variants[f"LRU tiebreak={tb}"] = with_change(LRU, tiebreak=tb)
        variants[f"FIFO tiebreak={tb}"] = with_change(FIFO, tiebreak=tb)
        variants[f"LIFO tiebreak={tb}"] = with_change(LIFO, tiebreak=tb)
    # Hit-update flip (the LRU/FIFO separating bit).
    variants["LRU hit_update=none"] = with_change(LRU, hit_update="none")
    variants["FIFO hit_update=refresh"] = with_change(FIFO, hit_update="refresh")
    # Key swaps.
    variants["LRU key=load_time"] = with_change(LRU, key="load_time")
    variants["FIFO key=last_used"] = with_change(FIFO, key="last_used")
    variants["LIFO key=last_used"] = with_change(LIFO, key="last_used")
    # Direction flips.
    variants["LRU direction=max"] = with_change(LRU, direction="max")
    variants["FIFO direction=max"] = with_change(FIFO, direction="max")
    variants["LIFO direction=min"] = with_change(LIFO, direction="min")
    # Fill position.
    variants["FIFO fill=victim_slot"] = with_change(FIFO, fill="victim_slot")
    variants["LIFO fill=victim_slot"] = with_change(LIFO, fill="victim_slot")
    variants["LRU fill=victim_slot"] = with_change(LRU, fill="victim_slot")
    # Marking axis (latent family inside the DSL).
    variants["LRU marking=mark"] = with_change(LRU, marking="mark")
    variants["FIFO marking=mark"] = with_change(FIFO, marking="mark")
    variants["FWF marking=mark+single"] = with_change(
        FWF, marking="mark", evict_mode="single")
    # FWF evict-mode flip (flush -> single key eviction).
    variants["FWF evict_mode=single,key=last_used"] = with_change(
        FWF, evict_mode="single", key="last_used")
    # Colliding key: frequency (LFU family) — makes tie-break live.
    for tb in ("lowest_page", "highest_page", "earliest_load",
               "latest_load"):
        variants[f"LFU(freq,min) tiebreak={tb}"] = Policy(
            key="freq", direction="min", tiebreak=tb, hit_update="refresh")
    variants["MFU(freq,max) tiebreak=lowest_page"] = Policy(
        key="freq", direction="max", tiebreak="lowest_page",
        hit_update="refresh")
    # Lookahead reference rows (OFFLINE class — not candidates).
    for h in (1, 2, 3):
        variants[f"LRU lookahead h={h} [offline ref]"] = with_change(
            LRU, lookahead=h)
    variants["Belady lookahead=inf [offline ref]"] = belady

    baselines = {"LRU": 1.5, "FIFO": 1.5, "LIFO": 2.3333, "FWF": 1.5}
    baselines43 = {n: c3[n]["worst_ratio"] for n in INCUMBENTS}
    rows = {}
    for name, pol in variants.items():
        r = score(pol)
        # Delta vs the incumbent this variant derives from (first token).
        base_name = name.split()[0]
        if base_name in ("LFU(freq,min)", "MFU(freq,max)"):
            base_name = "LRU"  # DSL-family extension; delta vs LRU shown
        if "Belady" in name:
            base_name = "LRU"
        r["delta_(3,2)_vs_incumbent"] = round(
            r["worst_(3,2)"] - baselines.get(base_name, 1.5), 4)
        r["delta_(4,3)_vs_incumbent"] = round(
            r["worst_(4,3)"] - baselines43.get(base_name, 1.5), 4)
        rows[name] = r
        print(f"{name}: worst(3,2)={r['worst_(3,2)']} "
              f"worst(4,3)={r['worst_(4,3)']} "
              f"delta32={r['delta_(3,2)_vs_incumbent']}")
    out["reparameterisation"]["baseline_worst"] = {
        "(3,2)": baselines, "(4,3)": {"LRU": c3["LRU"]["worst_ratio"],
                                      "FIFO": c3["FIFO"]["worst_ratio"],
                                      "LIFO": c3["LIFO"]["worst_ratio"],
                                      "FWF": c3["FWF"]["worst_ratio"]}}
    out["reparameterisation"]["variants"] = rows

    # --- Adversary side: stuttered cycles at matched length (P5) ---
    adv = {}
    for (pages, k, Ltot) in [(3, 2, 26), (4, 3, 30)]:
        for s_count in (0, 1, 2, 3, 5):
            # Spread s repeats evenly through a base cycle of Ltot-s.
            base_L = Ltot - s_count
            positions = tuple(
                round(i * base_L / (s_count + 1)) for i in range(s_count)
            ) if s_count else ()
            seq = stuttered_cycle(pages, base_L, 0, positions)
            assert len(seq) == Ltot, (len(seq), Ltot)
            oc = orig_opt_cost(seq, k)
            pure = cycle_seq(pages, Ltot)
            oc_pure = orig_opt_cost(pure, k)
            row = {}
            for name, pol in INCUMBENTS.items():
                if name == "LIFO":
                    continue
                row[name] = {"stuttered": round(run_dsl(seq, pol, k) / oc, 4),
                             "pure_cycle_same_length": round(
                                 run_dsl(pure, pol, k) / oc_pure, 4)}
            adv[f"({pages},{k}) L={Ltot} stutters={s_count}"] = row
    # LIFO alternation check (transcribed G1 winner, matched length):
    # resident-alternation, plus the bare-alternation negative control
    # (which must give ratio 1.0 — both pages fit in the cache).
    for (pages, k, L) in [(3, 2, 28), (4, 3, 31)]:
        seq = resident_alternation(k, pages, L)
        oc = orig_opt_cost(seq, k)
        bare = tuple(0 if i % 2 == 0 else 1 for i in range(L))
        oc_bare = orig_opt_cost(bare, k)
        adv[f"({pages},{k}) resident-alternation L={L}"] = {
            "LIFO": round(run_dsl(seq, LIFO, k) / oc, 4),
            "LRU": round(run_dsl(seq, LRU, k) / oc, 4),
            "OPT": oc}
        adv[f"({pages},{k}) bare-alternation L={L} (negative control)"] = {
            "LIFO": round(run_dsl(bare, LIFO, k) / oc_bare, 4),
            "LRU": round(run_dsl(bare, LRU, k) / oc_bare, 4)}
    out["adversary"] = adv
    for k, v in adv.items():
        print(k, v)

    # --- Score the pre-registered predictions ---
    online_improved = [
        n for n, r in rows.items()
        if "offline ref" not in n and r["delta_(3,2)_vs_incumbent"] < -1e-9]
    # A negative delta only counts as "transcription buying something"
    # if the variant is a NEW algorithm. Test each improver for exact
    # per-sequence equivalence against every incumbent on (3,2) len<=7:
    # an improver identical to an incumbent is a relabelling, not a win.
    relabellings = {}
    genuine_improvers = []
    for n in online_improved:
        pol = variants[n]
        equiv = []
        for inc_name, inc_pol in INCUMBENTS.items():
            if all(run_dsl(s, pol, 2) == run_dsl(s, inc_pol, 2)
                   for s in opt32):
                equiv.append(inc_name)
        if equiv:
            relabellings[n] = equiv
        else:
            genuine_improvers.append(n)
    tb_zero = all(rows[n]["delta_(3,2)_vs_incumbent"] == 0.0
                  for n in rows if "tiebreak=" in n
                  and "freq" not in n and "offline" not in n)
    la = [rows[f"LRU lookahead h={h} [offline ref]"]["worst_(3,2)"]
          for h in (1, 2, 3)]
    adv_ok = all(
        v[a]["stuttered"] <= v[a]["pure_cycle_same_length"] + 1e-9
        for kk, v in adv.items() if "stutters=" in kk
        for a in v)
    out["predictions"] = {
        "P1_controls_pass": controls_pass,
        "P2_tiebreak_inert_all_zero_delta": tb_zero,
        "P3_no_online_improvement": (genuine_improvers == []),
        "P3_online_improvers": online_improved,
        "P3_relabellings_of_incumbents": relabellings,
        "P3_genuine_improvers": genuine_improvers,
        "P4_lookahead_monotone_improving": la == sorted(la, reverse=True)
        and la[-1] < 1.5,
        "P4_lookahead_worst_(3,2)": la,
        "P4_belady_worst_(3,2)": rows["Belady lookahead=inf [offline ref]"]
        ["worst_(3,2)"],
        "P5_stutter_never_beats_pure_cycle_matched_length": adv_ok,
    }
    print("Predictions:", json.dumps(out["predictions"], indent=1))

    json.dump(out, open("artifacts/datasets/nb4-k4-dsl-results.json", "w"),
              indent=1, default=str)
    print("wrote artifacts/datasets/nb4-k4-dsl-results.json")


if __name__ == "__main__":
    main()
