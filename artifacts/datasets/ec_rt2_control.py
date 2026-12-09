#!/usr/bin/env python3
"""EC1 batch EC-RT2 - Reconstruction track CONTROL case (only RT-2
runs this cycle, per the operator decision; the single-proof mutation
run is next cycle).

Question: does the route-novelty metric - novelty(A vs B) =
1 - shared lemma mass / route mass, measured on lemma-dependency
sets - actually separate genuinely distinct classical proofs of the
SAME theorem, while scoring a paraphrase as ~0?

Proxy level (declared): routes are encoded as lemma sets from the
standard textbook presentations of the four classical routes to
quadratic reciprocity. The real measurement would extract these sets
from formal dependency graphs (Lean blueprints); that infrastructure
is next-cycle. The control verdict is about the METRIC on faithful
proxy encodings.

PRE-REGISTERED VERDICT RULE: metric VALIDATED at proxy level iff
(a) every pair of distinct classical routes has novelty >= 0.3 in
both directions, AND (b) the paraphrase control scores < 0.1.
Otherwise the track parks itself and the failure is reported plainly.
RT-2 is excluded from gate-ledger calibration (its own rubric).
"""
import json, itertools

# lemma nodes: (name, proof-mass weight; glue lemmas weigh less)
LEMMAS = {
    "euler_criterion": 1.0,
    "gauss_lemma": 1.0,
    "floor_sum_parity": 0.8,
    "eisenstein_lemma": 1.0,
    "lattice_rectangle_counting": 1.0,
    "zolotarev_permutation_sign": 1.2,
    "permutation_group_theory": 0.8,
    "gauss_sums_character_theory": 1.2,
    "gauss_sum_square_evaluation": 1.0,
    "cyclotomic_frobenius": 1.2,
    "elementary_congruence_glue": 0.2,
}
ROUTES = {
    "gauss_lemma_route": {"euler_criterion", "gauss_lemma", "floor_sum_parity",
                          "elementary_congruence_glue"},
    "eisenstein_route": {"euler_criterion", "eisenstein_lemma", "lattice_rectangle_counting",
                         "elementary_congruence_glue"},
    "zolotarev_route": {"zolotarev_permutation_sign", "permutation_group_theory",
                        "elementary_congruence_glue"},
    "gauss_sum_route": {"euler_criterion", "gauss_sums_character_theory",
                        "gauss_sum_square_evaluation", "cyclotomic_frobenius"},
    # paraphrase control: Gauss's route re-narrated (different prose,
    # same lemma dependencies) - must score ~0 against the original.
    "gauss_lemma_route_paraphrase": {"euler_criterion", "gauss_lemma", "floor_sum_parity",
                                     "elementary_congruence_glue"},
    # diagnostic only (not in the verdict): a survey hybrid presenting
    # two routes - a merged route should NOT look like a new route
    # against either parent.
    "survey_hybrid_gauss_eisenstein": {"euler_criterion", "gauss_lemma", "floor_sum_parity",
                                       "eisenstein_lemma", "lattice_rectangle_counting",
                                       "elementary_congruence_glue"},
}
def mass(S, weighted):
    return sum(LEMMAS[x] for x in S) if weighted else float(len(S))
def novelty(A, B, weighted=True):
    # novelty of A measured against B: fraction of A's mass not in B
    return 1.0 - mass(A & B, weighted) / mass(A, weighted)

pairs = {}
for a, b in itertools.permutations(
        ["gauss_lemma_route", "eisenstein_route", "zolotarev_route", "gauss_sum_route"], 2):
    pairs[f"{a} vs {b}"] = novelty(ROUTES[a], ROUTES[b], weighted=True)
distinct_min = min(pairs.values())
para = novelty(ROUTES["gauss_lemma_route_paraphrase"], ROUTES["gauss_lemma_route"], weighted=True)
para_rev = novelty(ROUTES["gauss_lemma_route"], ROUTES["gauss_lemma_route_paraphrase"], weighted=True)
hybrid = {"hybrid vs gauss": novelty(ROUTES["survey_hybrid_gauss_eisenstein"], ROUTES["gauss_lemma_route"]),
          "hybrid vs eisenstein": novelty(ROUTES["survey_hybrid_gauss_eisenstein"], ROUTES["eisenstein_route"])}
validated = distinct_min >= 0.3 and para < 0.1 and para_rev < 0.1
out = {"batch": "EC-RT2", "level": "proxy (textbook lemma sets); formal-graph extraction is next-cycle infrastructure",
       "pairwise_novelty_weighted": pairs, "distinct_route_min_novelty": distinct_min,
       "paraphrase_novelty": para, "paraphrase_novelty_reverse": para_rev,
       "hybrid_diagnostic": hybrid,
       "verdict": "METRIC VALIDATED at proxy level" if validated else "METRIC FAILED - track parks itself",
       "criterion": "distinct pairs >= 0.3 both directions AND paraphrase < 0.1 (pre-registered)"}
print(json.dumps(out, indent=1))
json.dump(out, open("artifacts/datasets/ec-rt2.json", "w"), indent=1)
print("EC-RT2 DONE")
