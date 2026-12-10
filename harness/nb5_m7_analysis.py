#!/usr/bin/env python3
"""NB-5 follow-up analysis (reads the committed pilot run's outputs only).

Classifies the minimised rule set from state/nb-fragments/nb5-rules.json
and measures control recall. Re-derives the term enumeration
deterministically (same code paths as harness/nb5_m7_pilot.py) purely to
map rule strings back to terms for classification; no new verification
is performed here — every verified/false verdict comes from the pilot run.

Classification of a kept rule (by the shared function's behaviour on the
44-point cvec grid):
  constant : the function is constant on the grid
  n-only   : depends on n, not on k
  k-only   : depends on k, not on n
  both     : depends on both
Control recall: for each of the 7 known-true controls, whether an equal
unordered pair of show-strings appears in the kept rule set (and whether
the pair is even expressible in the enumerated language — terms of size
<= 5, sum bodies <= 5).
False-candidate anatomy: distribution of the first-mismatch n on the
held-out grid (from the pilot's recorded detail strings).
"""

import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nb5_m7_pilot as m

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAG = os.path.join(REPO, "state", "nb-fragments")


def main():
    detail = json.load(open(os.path.join(FRAG, "nb5-rules.json")))
    kept = detail["verified_rules"]
    false_cands = detail["false_candidate_list"]

    # re-derive term enumeration -> show-string map
    base = m.gen_terms(("n", "k"), 5)
    base_terms = m.all_terms(base)
    bodies = m.gen_terms(("n", "j", "k"), 5)
    body_terms = m.all_terms(bodies)
    terms = list(base_terms)
    for body in body_terms:
        for op in ("sum_n", "sum_k"):
            terms.append(m.canon((op, body)))
    show2term = {}
    for t in terms:
        show2term.setdefault(m.show(t), t)
    print("pilot counts: candidates=%d verified=%d false=%d unscored=%d "
          "fcr=%.4f fcr_scored=%.4f"
          % (detail["candidate_pairs"], detail["verified"],
             detail["false_candidates"], detail.get("unscored_overflow", 0),
             detail["false_candidate_rate"],
             detail["false_candidate_rate_scored"]))

    # classify kept rules
    cls = {"constant": 0, "n-only": 0, "k-only": 0, "both": 0,
           "unmapped": 0}
    examples = {k: [] for k in cls}
    for r in kept:
        t = show2term.get(r["lhs"])
        if t is None:
            cls["unmapped"] += 1
            examples["unmapped"].append(r)
            continue
        cv = m.cvec(t, m.CVEC_GRID)
        vals = set(cv)
        if len(vals) == 1:
            c = "constant"
        else:
            # vary_n: value changes when n changes (k fixed); vary_k:
            # value changes when k changes (n fixed)
            by_k = {}
            by_n = {}
            for (n, k), v in zip(m.CVEC_GRID, cv):
                by_k.setdefault(k, set()).add(v)
                by_n.setdefault(n, set()).add(v)
            vary_n = any(len(s) > 1 for s in by_k.values())
            vary_k = any(len(s) > 1 for s in by_n.values())
            c = "both" if (vary_n and vary_k) else ("n-only" if vary_n
                                                    else "k-only")
        cls[c] += 1
        if len(examples[c]) < 3:
            examples[c].append(r)
    print("kept-rule classification (cvec grid): %s" % json.dumps(cls))
    for c in ("constant", "n-only", "k-only", "both"):
        for r in examples[c]:
            print("  [%s] %s = %s" % (c, r["lhs"], r["rhs"]))

    # control recall: literal membership in the minimised set, and
    # entailment (endpoints connected in the kept rules' union-find —
    # the spanning-forest minimisation may keep an equivalent path
    # instead of the control pair itself, which still counts as found)
    true_ids, _, _ = m.build_controls()
    kept_pairs = {(r["lhs"], r["rhs"]) for r in kept} | \
                 {(r["rhs"], r["lhs"]) for r in kept}
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for r in kept:
        ra, rb = find(r["lhs"]), find(r["rhs"])
        if ra != rb:
            parent[ra] = rb
    for name, a, b in true_ids:
        pair = (m.show(m.canon(a)), m.show(m.canon(b)))
        expressible = pair[0] in show2term and pair[1] in show2term
        entailed = (pair[0] in parent and pair[1] in parent
                    and find(pair[0]) == find(pair[1]))
        print("control %-22s expressible=%-5s in-kept-rules=%s entailed=%s"
              "  %s = %s"
              % (name, expressible, pair in kept_pairs, entailed,
                 pair[0], pair[1]))

    # false-candidate anatomy: first-mismatch n distribution
    mm = {}
    for r in false_cands:
        mt = re.search(r"mismatch at n=(\d+) k=(\d+)", r["detail"])
        if mt:
            mm[int(mt.group(1))] = mm.get(int(mt.group(1)), 0) + 1
        else:
            mm.setdefault("other:" + r["detail"][:40], 0)
            mm["other:" + r["detail"][:40]] += 1
    print("false-candidate first-mismatch n distribution: %s"
          % json.dumps(mm, sort_keys=True))
    n8 = sum(v for k, v in mm.items()
             if isinstance(k, int) and k <= 8)
    print("false candidates dying at n<=8 (just past the cvec grid edge): "
          "%d / %d" % (n8, len(false_cands)))


if __name__ == "__main__":
    main()
