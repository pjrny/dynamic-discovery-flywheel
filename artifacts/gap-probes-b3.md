# M2 gap probes — formal-conjectures / Mathlib coverage (B3, 2026-12-08)

Method: live code search over google-deepmind/formal-conjectures
(GitHub code search, 2026-12-08) + Phase 1 knowledge of Mathlib. Lookups
only — no formalisation attempted (deferred list). Purpose: price the
Mathlib-gap cliff at G0 instead of discovering it at G1.

| Path | Probe | Result | Priced consequence |
|---|---|---|---|
| K2-P3 (Sidorenko) | search "Sidorenko" | Statement EXISTS: FormalConjectures/Wikipedia/SidorenkoConjecture.lean (+ ErdosProblems/570.lean); support file FormalConjecturesForMathlib/Combinatorics/SimpleGraph/HomDensity.lean | Statement cost is low; the gap is graphon theory itself — Mathlib has homomorphism densities only via the staging file. M2 leg remains expensive but the cliff is now *mapped*, not unknown |
| K3-P4 (sunflower) | search "sunflower" | Statement EXISTS: FormalConjectures/ErdosProblems/20.lean, Wikipedia/ErdosRadoSunflowerConjecture.lean; support FormalConjecturesForMathlib/Combinatorics/SetFamily/Sunflower.lean | Cheapest M2 on-ramp in the portfolio — but gated behind K3-P1 human sign-off, which does not exist yet |
| K1-P4 (log-rank) | search "logRank" = 0 hits; "communication" = 12 hits, all Erdos-problem texts, none about communication complexity | NO formalisation of log-rank or communication complexity found in formal-conjectures | The XL tail is real and now visible at G0: K1-P4 would start from zero infrastructure. Correct Week-2 posture: defer or re-scope, do not discover this at G1 prices |
| K4-P4 (k-server) | search "kServer" = 0 hits | NO formalisation found | Same shape as K1-P4: online algorithms are absent from the corpus. K4's live legs are P1/P2 (exact evaluator exists today), not P4 |

Bottom line: two of four M2 legs have statements waiting (K2, K3); two
have nothing (K1, K4). That asymmetry — learned for the price of four
searches — is exactly what the G0 gap probe exists to buy.
