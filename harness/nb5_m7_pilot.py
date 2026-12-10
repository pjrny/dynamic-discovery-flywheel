#!/usr/bin/env python3
"""NB-5 M7 pilot — Enumo-style e-graph rule synthesis over binomial-coefficient
identities (exact rational/integer verification).

Family: pool entry EX-08 (OEIS conjectures, Tier B; QS verdict PARK, q=0.25,
"finite verification per selected OEIS entry (evaluator built at intake)").
Concrete sub-family exercised here: binomial-coefficient identities — the
generating-function identity family par excellence (coefficients of (1+x)^n;
OEIS A007318, Pascal's triangle). Why this family:
  * exactly checkable in exact integer arithmetic (Python ints, no floats,
    no tolerances) — the "exact evaluator" is unambiguous. Binomial
    coefficient under the generalised (polynomial-extension) convention
    C(a,b) = a(a-1)...(a-b+1)/b! for b >= 0, 0 for b < 0 — agreed with the
    counting convention on 0 <= b <= a, and chosen because it makes
    Pascal's rule hold at n = 0 too, so no boundary artifact can
    masquerade as a false candidate;
  * known-true and known-false controls exist, so meta-metric section 2
    (controls first) can be honoured before any live candidate is trusted;
  * term language small enough for genuine Enumo-style enumeration +
    cvec (characteristic-vector) candidate generation at S cost;
  * it is the intake-style selection EX-08's sweep mode calls for, without
    re-scoring EX-08 itself (no-redo rule; EX-08 PARK stands).

Method (Enumo lineage: enumeration + cvec candidate generation + ruleset
minimisation; egg/CCLemma lineage noted, not used — no e-graph library is
installed and none is needed at this scale):
  1. CONTROLS FIRST: the exact verifier is run on 7 known-true identities
     (must accept all), 6 known-false identities (must reject all), and 1
     hand-built cvec-collision stress pair (C(n,8) = 0, true on the small
     cvec grid, false beyond — the verifier must reject it). The live phase
     does not run if any control fails.
  2. ENUMERATION: terms over variables n, k built from {0,1,2,3, n, k,
     2^n, 2^k, +, -, *, C(.,.)} up to size 5, plus sum terms
     S_n(body) = sum_{j=0}^{n} body(n,j,k) and S_k(body) = sum_{j=0}^{k}
     body(n,j,k) with body size <= 5. Canonical form sorts commutative
     operands; a strong normal form (flatten assoc chains, drop 0/1
     identity elements, x-x -> 0) filters structural trivialities.
  3. CVEC CANDIDATES: each term evaluated exactly on the cvec grid
     (n in 0..7, k in 0..n+1, 44 points); terms sharing a cvec form
     candidate identity pairs (capped at the 10 smallest terms per group).
  4. EXACT VERIFICATION of every candidate pair, two tiers:
     - GRID: exact integer evaluation on a held-out grid (n in 0..40,
       k in 0..n+1, 902 points). Any mismatch -> FALSE CANDIDATE.
       A term exceeding the overflow guard on the held-out grid is
       UNSCORED (never counted as false) — see MAXV note in the code.
     - POLY: where the structural degree bound is finite (no 2^n / 2^k
       atoms, no n-dependent binomial second argument), the identity is
       additionally proved for all n at each k in 0..12 by the polynomial
       identity argument (agreement at D+1 points, D the degree bound).
       Pairs passing GRID but not POLY-eligible are recorded as
       GRID-verified (finite verification, grid stated); POLY pairs are
       proved for all n, k <= 12.
  5. MINIMISATION: spanning forest over the verified-equivalence graph
     (union-find on canonical terms) — transitivity redundancy removed.
     Verified rules are classified binomial-content (involves C or a sum)
     vs purely algebraic (only +, -, *).

Deliverable: verified rule set + false-candidate rate (a detector-precision
reading). Unverified candidates are logged as false candidates, never as
results. No Lean output of any kind; no G3; no M6; $0 external spend.

Outputs (this script writes all of them; every number in
artifacts/nb5-m7-pilot.md comes from this run):
  state/nb-fragments/nb5-results.jsonl  (pool/results.jsonl schema)
  state/nb-fragments/nb5-cost.csv      (state/cost-ledger.csv schema)
  state/nb-fragments/nb5-rules.json    (full rule/false-candidate detail)
"""

import json
import math
import os
import sys
import time
from collections import defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAG = os.path.join(REPO, "state", "nb-fragments")
DATE = "2026-12-09"

MAXV = 10 ** 2000  # overflow guard: only guards pathological blowup.
# Worst values in this language on the held-out grid (n <= 40) are
# ~1e1330 (products of C(2^40, k)-scale terms), so 1e2000 leaves ample
# headroom; anything still overflowing is genuinely unscored, never
# counted as false (see the UNSCORED bucket in main()).

# ---------------------------------------------------------------- terms
# Term tuples:
#   ('const', c) ('n',) ('k',) ('j',) ('pow2n',) ('pow2k',)
#   ('add', a, b) ('sub', a, b) ('mul', a, b)
#   ('C', a, b)                       binomial coefficient
#   ('sum_n', body) ('sum_k', body)   sum_{j=0}^{n|k} body(n,j,k)


class Overflow(Exception):
    pass


def _chk(v):
    if abs(v) > MAXV:
        raise Overflow()
    return v


def ev(t, n, k, j=0):
    """Exact integer evaluation. env: n, k, j."""
    op = t[0]
    if op == "const":
        return t[1]
    if op == "n":
        return n
    if op == "k":
        return k
    if op == "j":
        return j
    if op == "pow2n":
        return _chk(1 << n)
    if op == "pow2k":
        return _chk(1 << k)
    if op == "add":
        return _chk(ev(t[1], n, k, j) + ev(t[2], n, k, j))
    if op == "sub":
        return _chk(ev(t[1], n, k, j) - ev(t[2], n, k, j))
    if op == "mul":
        return _chk(ev(t[1], n, k, j) * ev(t[2], n, k, j))
    if op == "C":
        a = ev(t[1], n, k, j)
        b = ev(t[2], n, k, j)
        # Generalised binomial coefficient: C(a, b) = a(a-1)...(a-b+1)/b!
        # for integer b >= 0 (an integer for all integer a), and 0 for b < 0.
        # This is the polynomial-extension convention: unlike the
        # counting convention (0 outside 0 <= b <= a) it makes Pascal's
        # rule hold at n = 0 as well (C(-1, 0) = 1), so no boundary
        # artifact can masquerade as a false candidate. It agrees with
        # the counting convention wherever 0 <= b <= a.
        if b < 0:
            return 0
        if b == 0:
            return 1
        if 0 <= b <= a:
            # fast C path (math.comb); identical value to the falling
            # product in this range
            return _chk(math.comb(a, b))
        if a >= 0:
            # b > a >= 0: falling product contains a zero factor
            return 0
        # a < 0, b >= 1: genuine generalised-binomial case (rare)
        num = 1
        for i in range(b):
            num = _chk(num * (a - i))
        return _chk(num // math.factorial(b))
    if op == "sum_n":
        s = 0
        for jj in range(n + 1):
            s = _chk(s + ev(t[1], n, k, jj))
        return s
    if op == "sum_k":
        s = 0
        for jj in range(k + 1):
            s = _chk(s + ev(t[1], n, k, jj))
        return s
    raise ValueError(op)


def size(t):
    op = t[0]
    if op in ("const", "n", "k", "j", "pow2n", "pow2k"):
        return 1
    if op in ("add", "sub", "mul", "C"):
        return 1 + size(t[1]) + size(t[2])
    return 1 + size(t[1])  # sum_n / sum_k


def canon(t):
    """Canonical form: sort operands of commutative ops by repr."""
    op = t[0]
    if op in ("const", "n", "k", "j", "pow2n", "pow2k"):
        return t
    if op in ("add", "mul"):
        a, b = canon(t[1]), canon(t[2])
        if repr(a) > repr(b):
            a, b = b, a
        return (op, a, b)
    if op in ("sub", "C"):
        return (op, canon(t[1]), canon(t[2]))
    return (op, canon(t[1]))


def _flat(op, t, acc):
    if t[0] == op:
        _flat(op, t[1], acc)
        _flat(op, t[2], acc)
    else:
        acc.append(t)


def snf(t):
    """Strong normal form: flatten assoc chains, sort, drop 0/1 identity
    elements, x-x -> 0, 0*x -> 0. Removes ONLY assoc/comm/identity
    trivialities — no binomial fact is normalised away."""
    op = t[0]
    if op in ("const", "n", "k", "j", "pow2n", "pow2k"):
        return t
    if op == "add":
        parts = []
        _flat("add", snf(t[1]), parts)
        _flat("add", snf(t[2]), parts)
        parts = [p for p in parts if p != ("const", 0)]
        if not parts:
            return ("const", 0)
        parts.sort(key=repr)
        r = parts[0]
        for p in parts[1:]:
            r = ("add", r, p)
        return r
    if op == "mul":
        parts = []
        _flat("mul", snf(t[1]), parts)
        _flat("mul", snf(t[2]), parts)
        if any(p == ("const", 0) for p in parts):
            return ("const", 0)
        parts = [p for p in parts if p != ("const", 1)]
        if not parts:
            return ("const", 1)
        parts.sort(key=repr)
        r = parts[0]
        for p in parts[1:]:
            r = ("mul", r, p)
        return r
    if op == "sub":
        a, b = snf(t[1]), snf(t[2])
        if a == b:
            return ("const", 0)
        if b == ("const", 0):
            return a
        return ("sub", a, b)
    if op == "C":
        return ("C", snf(t[1]), snf(t[2]))
    return (op, snf(t[1]))


def show(t):
    op = t[0]
    if op == "const":
        return str(t[1])
    if op in ("n", "k", "j"):
        return op
    if op == "pow2n":
        return "2^n"
    if op == "pow2k":
        return "2^k"
    if op == "add":
        return "(%s + %s)" % (show(t[1]), show(t[2]))
    if op == "sub":
        return "(%s - %s)" % (show(t[1]), show(t[2]))
    if op == "mul":
        return "(%s * %s)" % (show(t[1]), show(t[2]))
    if op == "C":
        return "C(%s, %s)" % (show(t[1]), show(t[2]))
    if op == "sum_n":
        return "sum_{j=0}^{n} %s" % show(t[1])
    if op == "sum_k":
        return "sum_{j=0}^{k} %s" % show(t[1])
    raise ValueError(op)


def has_binom_or_sum(t):
    if t[0] in ("C", "sum_n", "sum_k"):
        return True
    return any(has_binom_or_sum(c) for c in t[1:] if isinstance(c, tuple))


# ------------------------------------------------------- degree bounds
# deg(t, kval) -> (dn, dj) with deg in n <= dn, deg in j <= dj for the
# FIXED value k=kval, or None if the term is not polynomial in (n, j)
# at that k (2^n / 2^k atoms, or a binomial whose second argument
# depends on n or j). Composition rule for C(u, v) with v constant in
# (n, j): C(u, c) is polynomial in u of degree c.


def deg(t, kval):
    op = t[0]
    if op == "const":
        return (0, 0)
    if op == "n":
        return (1, 0)
    if op == "j":
        return (0, 1)
    if op == "k":
        return (0, 0)
    if op in ("pow2n", "pow2k"):
        return None
    if op in ("add", "sub"):
        a, b = deg(t[1], kval), deg(t[2], kval)
        if a is None or b is None:
            return None
        return (max(a[0], b[0]), max(a[1], b[1]))
    if op == "mul":
        a, b = deg(t[1], kval), deg(t[2], kval)
        if a is None or b is None:
            return None
        return (a[0] + b[0], a[1] + b[1])
    if op == "C":
        dv = deg(t[2], kval)
        if dv is None or dv != (0, 0):
            return None
        c = ev(t[2], 0, kval, 0)
        if c < 0:
            return (0, 0)
        du = deg(t[1], kval)
        if du is None:
            return None
        return (du[0] * c, du[1] * c)
    if op == "sum_n":
        d = deg(t[1], kval)
        if d is None:
            return None
        return (d[0] + d[1] + 1, 0)
    if op == "sum_k":
        d = deg(t[1], kval)
        if d is None:
            return None
        return (d[0], 0)
    raise ValueError(op)


# ------------------------------------------------------------- verifier
CVEC_GRID = [(n, k) for n in range(8) for k in range(n + 2)]
HELD_GRID = [(n, k) for n in range(41) for k in range(n + 2)]
POLY_KS = list(range(13))  # polynomial-identity check for k = 0..12


def cvec(t, grid):
    try:
        return tuple(ev(t, n, k) for n, k in grid)
    except Overflow:
        return None


def verify_pair(a, b, held_cache=None):
    """Exact verification of the candidate identity a == b.
    Returns (accepted: bool, tier: 'POLY'|'GRID'|'REJECT', detail: str).
    held_cache (optional) maps a term to its precomputed held-out-grid
    cvec, so each distinct term is evaluated on the 902-point grid once
    no matter how many pairs it appears in."""
    if held_cache is not None:
        va, vb = held_cache.get(a), held_cache.get(b)
    else:
        va, vb = cvec(a, HELD_GRID), cvec(b, HELD_GRID)
    if va is None or vb is None:
        # UNSCORED, not false: the guard tripped before any comparison
        # could be made. Callers must bucket this separately.
        return (False, "UNSCORED", "overflow on held-out grid")
    if va != vb:
        # first mismatch point, for the log
        for (n, k), x, y in zip(HELD_GRID, va, vb):
            if x != y:
                return (False, "REJECT",
                        "mismatch at n=%d k=%d: %s vs %s" % (n, k, x, y))
    # grid passed: try the polynomial-identity proof for k = 0..12
    for kval in POLY_KS:
        da, db = deg(a, kval), deg(b, kval)
        if da is None or db is None:
            return (True, "GRID",
                    "held-out grid n<=40 exact; POLY not applicable "
                    "(non-polynomial term)")
        d = max(da[0], db[0])
        for n in range(d + 1):
            if ev(a, n, kval) != ev(b, n, kval):
                return (False, "REJECT",
                        "poly-check mismatch at k=%d n=%d" % (kval, n))
    return (True, "POLY", "proved for all n at k=0..12 (degree bound)")


# ------------------------------------------------------------ enumeration
def gen_terms(variables, max_size, max_c_arg=3):
    """All canonical terms up to max_size over the given variables.
    Binomial arguments are capped at size max_c_arg (keeps the language
    finite and the values sane). Returns dict size -> list of terms."""
    atoms = [("const", c) for c in (0, 1, 2, 3)]
    atoms += [(v,) for v in variables]
    if "n" in variables:
        atoms.append(("pow2n",))
    if "k" in variables:
        atoms.append(("pow2k",))
    by_size = {1: atoms}
    seen = {repr(t) for t in atoms}
    for s in range(2, max_size + 1):
        out = []
        for s1 in range(1, s - 1):
            s2 = s - 1 - s1
            if s2 < 1:
                continue
            for a in by_size.get(s1, []):
                for b in by_size.get(s2, []):
                    for op in ("add", "sub", "mul"):
                        t = canon((op, a, b))
                        if repr(t) not in seen:
                            seen.add(repr(t))
                            out.append(t)
                    if s1 <= max_c_arg and s2 <= max_c_arg:
                        t = canon(("C", a, b))
                        if repr(t) not in seen:
                            seen.add(repr(t))
                            out.append(t)
        by_size[s] = out
    return by_size


def all_terms(by_size):
    ts = []
    for s in sorted(by_size):
        ts.extend(by_size[s])
    return ts


# --------------------------------------------------------------- controls
def T(name, a, b):
    return (name, a, b)


def build_controls():
    n, k, j = ("n",), ("k",), ("j",)
    one, two = ("const", 1), ("const", 2)
    C = lambda a, b: ("C", a, b)
    true_identities = [
        T("T1-pascal", C(n, k),
          ("add", C(("sub", n, one), k), C(("sub", n, one), ("sub", k, one)))),
        T("T2-symmetry", C(n, k), C(n, ("sub", n, k))),
        T("T3-C(n,0)=1", C(n, ("const", 0)), one),
        T("T4-hockey-stick", ("sum_n", C(j, k)),
          C(("add", n, one), ("add", k, one))),
        T("T5-binomial-theorem", ("sum_n", C(n, j)), ("pow2n",)),
        T("T6-sum-of-squares", ("sum_n", ("mul", C(n, j), C(n, j))),
          C(("mul", two, n), n)),
        T("T7-absorption", ("mul", k, C(n, k)),
          ("mul", n, C(("sub", n, one), ("sub", k, one)))),
    ]
    false_identities = [
        T("F1-C(n,k)=C(n,k+1)", C(n, k), C(n, ("add", k, one))),
        T("F2-sum-C(n,j)=2^k", ("sum_n", C(n, j)), ("pow2k",)),
        T("F3-C(n,k)=C(n+1,k)", C(n, k), C(("add", n, one), k)),
        T("F4-hockey-off-by-one", ("sum_n", C(j, k)), C(n, ("add", k, one))),
        T("F5-wrong-absorption", ("mul", k, C(n, k)), C(n, ("sub", k, one))),
        T("F6-square-vs-C(2n,2k)", ("mul", C(n, k), C(n, k)),
          C(("mul", two, n), ("mul", two, k))),
    ]
    stress = [
        # C(n,8) == 0 holds on the whole cvec grid (n <= 7) and is false
        # beyond it. Hand-built (const 8 is outside the enumerated
        # language); tests that the held-out grid is the guard, not the
        # cvec grid.
        T("S1-C(n,8)=0-cvec-collision", C(n, ("const", 8)), ("const", 0)),
    ]
    return true_identities, false_identities, stress


# ------------------------------------------------------------------- main
def main():
    t0 = time.time()
    os.makedirs(FRAG, exist_ok=True)

    # ---- 1. CONTROLS FIRST ----
    true_ids, false_ids, stress = build_controls()
    control_rows = []
    controls_ok = True
    for name, a, b in true_ids:
        acc, tier, detail = verify_pair(canon(a), canon(b))
        ok = acc
        controls_ok &= ok
        control_rows.append({"control": name, "expected": "ACCEPT",
                             "got": "ACCEPT" if acc else "REJECT",
                             "tier": tier, "detail": detail, "pass": ok})
        print("control %-28s expect ACCEPT got %-6s [%s] %s"
              % (name, "ACCEPT" if acc else "REJECT", tier, detail))
    for name, a, b in false_ids + stress:
        acc, tier, detail = verify_pair(canon(a), canon(b))
        ok = not acc
        controls_ok &= ok
        control_rows.append({"control": name, "expected": "REJECT",
                             "got": "ACCEPT" if acc else "REJECT",
                             "tier": tier, "detail": detail, "pass": ok})
        print("control %-28s expect REJECT got %-6s [%s] %s"
              % (name, "ACCEPT" if acc else "REJECT", tier, detail))
    print("CONTROLS: %d/%d passed"
          % (sum(r["pass"] for r in control_rows), len(control_rows)))
    if not controls_ok:
        print("CONTROL FAILURE — live phase aborted, no candidates trusted.")
        sys.exit(2)

    # ---- 2. ENUMERATION ----
    base = gen_terms(("n", "k"), 5)
    base_terms = all_terms(base)
    bodies = gen_terms(("n", "j", "k"), 5)
    body_terms = all_terms(bodies)
    sum_terms = []
    for body in body_terms:
        for op in ("sum_n", "sum_k"):
            sum_terms.append(canon((op, body)))
    terms = base_terms + sum_terms
    print("enumerated base terms: %d (sizes %s)"
          % (len(base_terms), {s: len(v) for s, v in base.items()}))
    print("enumerated sum bodies: %d -> sum terms: %d"
          % (len(body_terms), len(sum_terms)))
    print("total terms: %d" % len(terms))

    # ---- 3. CVEC CANDIDATE GENERATION ----
    groups = defaultdict(list)
    n_overflow = 0
    for t in terms:
        cv = cvec(t, CVEC_GRID)
        if cv is None:
            n_overflow += 1
            continue
        groups[cv].append(t)
    multi = {cv: ts for cv, ts in groups.items() if len(ts) > 1}
    print("cvec groups: %d total, %d multi-term, %d terms overflow-skipped"
          % (len(groups), len(multi), n_overflow))

    CAP = 10  # smallest terms kept per cvec group
    pairs = []
    n_capped = 0
    for cv, ts in multi.items():
        ts = sorted(ts, key=lambda t: (size(t), repr(t)))
        if len(ts) > CAP:
            n_capped += len(ts) - CAP
            ts = ts[:CAP]
        for i in range(len(ts)):
            for j2 in range(i + 1, len(ts)):
                a, b = ts[i], ts[j2]
                if snf(a) == snf(b):
                    continue  # structural triviality, not a rule
                if a[0] == "const" and b[0] == "const":
                    continue
                pairs.append((a, b))
    print("candidate pairs proposed: %d (group cap %d dropped %d terms)"
          % (len(pairs), CAP, n_capped))

    # ---- 4. EXACT VERIFICATION ----
    # Memoise the held-out grid per distinct term first: each term is
    # evaluated on the 902-point grid once, however many pairs use it.
    distinct = set()
    for a, b in pairs:
        distinct.add(a)
        distinct.add(b)
    print("distinct terms in candidate pairs: %d" % len(distinct),
          flush=True)
    t_held = time.time()
    held_cache = {t: cvec(t, HELD_GRID) for t in distinct}
    print("held-out grid evaluated for %d terms in %.1fs"
          % (len(distinct), time.time() - t_held), flush=True)
    verified, false_cands, unscored = [], [], []
    for a, b in pairs:
        acc, tier, detail = verify_pair(a, b, held_cache)
        rec = {"lhs": show(a), "rhs": show(b),
               "lhs_size": size(a), "rhs_size": size(b),
               "tier": tier, "detail": detail}
        if tier == "UNSCORED":
            unscored.append(rec)
        elif acc:
            verified.append(rec)
        else:
            false_cands.append(rec)
    print("verified: %d, false candidates: %d, unscored (overflow): %d"
          % (len(verified), len(false_cands), len(unscored)))
    for r in false_cands[:20]:
        print("  FALSE: %s = %s (%s)" % (r["lhs"], r["rhs"], r["detail"]))

    # ---- 5. MINIMISATION (spanning forest over verified pairs) ----
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    kept, dropped_transitive = [], 0
    for r in sorted(verified, key=lambda r: (r["lhs_size"] + r["rhs_size"],
                                             r["lhs"], r["rhs"])):
        ra, rb = find(r["lhs"]), find(r["rhs"])
        if ra == rb:
            dropped_transitive += 1
            continue
        parent[ra] = rb
        kept.append(r)
    # classify by re-parsing is overkill: classify on the shown text
    def is_binom(r):
        return ("C(" in r["lhs"] or "C(" in r["rhs"]
                or "sum_" in r["lhs"] or "sum_" in r["rhs"])
    binom_kept = [r for r in kept if is_binom(r)]
    alg_kept = [r for r in kept if not is_binom(r)]
    poly_n = sum(1 for r in kept if r["tier"] == "POLY")
    grid_n = sum(1 for r in kept if r["tier"] == "GRID")
    print("minimised rule set: %d kept (%d binomial-content, %d algebraic); "
          "transitivity-dropped: %d; tiers POLY %d / GRID %d"
          % (len(kept), len(binom_kept), len(alg_kept),
             dropped_transitive, poly_n, grid_n))

    fcr = (len(false_cands) / len(pairs)) if pairs else 0.0
    fcr_scored = (len(false_cands) / (len(verified) + len(false_cands))
                  if (verified or false_cands) else 0.0)
    print("FALSE-CANDIDATE RATE: %d/%d proposed = %.4f; "
          "%d/%d scored = %.4f; unscored (overflow) %d"
          % (len(false_cands), len(pairs), fcr,
             len(false_cands), len(verified) + len(false_cands),
             fcr_scored, len(unscored)))
    print("wall time: %.1fs" % (time.time() - t0))

    # ---- outputs ----
    detail = {
        "batch": "NB-5", "date": DATE, "family": "EX-08",
        "sub_family": "binomial-coefficient identities (generating-function "
                      "identities, OEIS A007318)",
        "controls": control_rows,
        "controls_passed": "%d/%d" % (sum(r["pass"] for r in control_rows),
                                      len(control_rows)),
        "terms_enumerated": len(terms),
        "base_terms": len(base_terms),
        "sum_terms": len(sum_terms),
        "cvec_grid": "n=0..7, k=0..n+1 (44 points)",
        "held_out_grid": "n=0..40, k=0..n+1 (902 points)",
        "poly_ks": POLY_KS,
        "cvec_groups_multi": len(multi),
        "group_cap": CAP,
        "terms_dropped_by_cap": n_capped,
        "overflow_skipped_terms": n_overflow,
        "candidate_pairs": len(pairs),
        "verified": len(verified),
        "false_candidates": len(false_cands),
        "unscored_overflow": len(unscored),
        "false_candidate_rate": fcr,
        "false_candidate_rate_scored": fcr_scored,
        "minimised_rules_kept": len(kept),
        "binomial_content_rules": len(binom_kept),
        "algebraic_rules": len(alg_kept),
        "transitivity_dropped": dropped_transitive,
        "tiers": {"POLY": poly_n, "GRID": grid_n},
        "verified_rules": kept,
        "false_candidate_list": false_cands,
        "unscored_list": unscored,
        "wall_seconds": round(time.time() - t0, 1),
    }
    with open(os.path.join(FRAG, "nb5-rules.json"), "w") as f:
        json.dump(detail, f, indent=1)

    row = {"date": DATE, "batch": "NB-5", "entry": "NB-5", "gate": "G0",
           "q": 0.5, "w": 2, "prior_mean": 0.4, "posture": "logical",
           "reading": "FLAT",
           "artefact": "artifacts/nb5-m7-pilot.md"}
    with open(os.path.join(FRAG, "nb5-results.jsonl"), "w") as f:
        f.write(json.dumps(row) + "\n")

    cost_path = os.path.join(FRAG, "nb5-cost.csv")
    with open(cost_path, "w") as f:
        f.write("date,batch,path,function,class,actual_usd,notes\n")
        f.write("%s,NB-5,NB-5,M7 pilot: Enumo-style rule synthesis over "
                "binomial identities (EX-08 family) + controls,S,0,"
                "agent session only; stdlib python exact arithmetic; "
                "no external spend\n" % DATE)

    print("\nRULE SET (minimised, %d rules):" % len(kept))
    for r in kept:
        print("  [%s] %s = %s" % (r["tier"], r["lhs"], r["rhs"]))
    print("wrote state/nb-fragments/nb5-rules.json, nb5-results.jsonl, "
          "nb5-cost.csv")


if __name__ == "__main__":
    main()
