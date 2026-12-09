# Phase 2 — Analysis & Coordination Layer for the Discovery Cluster

**Date:** 2026-12-08. **Status:** Design only. Nothing in this document has been built, leased, installed, or run. Phase 3 (discovery launch) is **not** approved; §7 lists what the operator must supply before it can be.
**Inputs:** Phase 1 report (same directory): cluster K1–K5, backup bench R1–R5, methods M1–M5 plus M6 (self-modifying proposer), gate/signal definitions (§5 of Phase 1), catalogue mechanics (§2 of Phase 1).
**Conventions:** Every prior, cost, and threshold below is a **design parameter with a stated default**, not a measurement. They are labelled `[PARAM]` where the operator is most likely to tune them. Method key: **M1** evolutionary program search · **M2** verifier-in-loop formal proof search · **M3** neural-guided symbolic/RL search · **M4** frontier-LLM generation + human filtering · **M5** data-driven conjecture mining · **M6** self-modifying proposer (wrapper over any of M1–M5).

---

# 1. Path Decomposition

Each problem is decomposed into attack paths. A path is one method aimed at one sub-target, with its own prior, budget, and gate schedule. First deliverables are deliberately **not** assumed to be proofs.

## K1 — Log-rank conjecture (sectors F, E, A)

| Path | Description | Method | First deliverable | Shared-infra dependencies |
|---|---|---|---|---|
| K1-P1 | Mine the finite frontier: rank vs best-known protocol cost (rectangle-cover bounds) over sampled Boolean matrices; hunt extremal outliers | M5 | **Dataset** of rank-vs-cost pairs + extremal candidate list | Finite-case harness (§5.3) |
| K1-P2 | Scope the weakest correctly-stated, actually-open special case; filter LLM proposals against the literature | M4 | **Vetted sub-case list** (statement-fidelity checked) | Human review pool (§5.4) |
| K1-P3 | Symbolic/RL search for rectangle-free colourings and protocol trees on K1-P1's extremal candidates | M3 | **Constructions** beating or matching hand bounds on candidate families | Finite-case harness; K1-P1 output |
| K1-P4 | Formalise rectangle-bound lemmas and known partial results against the catalogue statement | M2 | **Lemmas** in Lean (catalogue steps) | Lean/Mathlib env (§5.3) |
| K1-P5 | Self-modifying wrapper: rewrite the K1-P1/P3 search heuristics from their own result logs | M6 | Revised heuristics + benchmark delta report | M6 sandbox (§5.2); K1-P1/P3 logs |

## K2 — Sidorenko's conjecture (sectors F, E)

| Path | Description | Method | First deliverable | Shared-infra dependencies |
|---|---|---|---|---|
| K2-P1 | Entropy-method attack on one small unproved bipartite H: search Hölder/entropy chain shapes, every step checked symbolically/numerically on random graphons | M3 | **Verified inequality chain** for one H, or a certified map of which chain step fails | Symbolic checker in harness |
| K2-P2 | Evolutionary counterexample hunt over step graphons (densities exactly computable) for unproved H | M1 | **Constructions** (candidate counterexamples) or extremal-shape data | Finite-case harness; ShinkaEvolve slot (§5.5) |
| K2-P3 | Formalise one already-proved special case (tree / even cycle) in Lean against the catalogue statement | M2 | **Merged catalogue step** + a map of Mathlib gaps | Lean/Mathlib env |
| K2-P4 | Mine the literature: which H classes remain unproved, and at which inequality step published attempts stall | M5 | **Failure atlas** + target shortlist for K2-P1 | — |
| K2-P5 | Meta-optimise K2-P1's proposer (prompt/skill evolution over chain-search strategies) | M6 | Tuned proposer + before/after chain-success rate | Feedback-layer slot (GEPA, §5.5) |

## K3 — Sunflower, quantitative remainder (sectors F, B)

| Path | Description | Method | First deliverable | Shared-infra dependencies |
|---|---|---|---|---|
| K3-P1 | Produce a faithful formal statement of the quantitative claim (explicit base, ≤k-uniform) and get human sign-off against Erdős–Rado and the unformalised parts of the Nov 2026 manuscript | M4 | **Checked statement** (the scarcest asset in this ecosystem) | Human review pool — gating dependency for all other K3 paths |
| K3-P2 | Exhaustive/near-exhaustive computation of true thresholds for small r, k; fit base growth in r | M5 | **Dataset** + growth-law fit | Finite-case harness |
| K3-P3 | Evolutionary search for large sunflower-free families at small parameters (lower-bound pressure) | M1 | **Constructions** (sunflower-free families) | Finite-case harness |
| K3-P4 | Formalise explicit-base bounds for small r in Lean, building on K3-P1's statement | M2 | **Lemmas/proofs for small r** | Lean env; K3-P1 sign-off |
| K3-P5 | Re-run the tensor-price argument symbolically with explicit constants; locate where the constant blows up | M3 | **Explicit-constant derivation** or obstruction map | Symbolic checker |

## K4 — k-server conjecture (sectors E, D)

| Path | Description | Method | First deliverable | Shared-infra dependencies |
|---|---|---|---|---|
| K4-P1 | Adversarial co-evolution: evolve request sequences against best-known candidate algorithms on small metrics; exact evaluator = ratio vs exhaustive offline optimum (DP) | M1 | **Worst-case request sequences** + measured ratio tables | Finite-case harness |
| K4-P2 | Mine K4-P1's tables for a structural predictor of where ratio = k is achievable | M5 | **Conjectured characterisation** (candidate invariant) | K4-P1 output |
| K4-P3 | LLM-proposed potential functions / algorithm variants, human-filtered, fed unchanged into the K4-P1 evaluator | M4 | **Candidate algorithms** (survivors only) | Human review pool; K4-P1 evaluator |
| K4-P4 | Formalise small-k cases in Lean | M2 | **Lean proofs** of small cases | Lean env |
| K4-P5 | Self-modifying adversary: the request-sequence generator rewrites its own mutation strategy from K4-P1 logs | M6 | Evolved adversary strategies + coverage report | M6 sandbox; K4-P1 logs |

## K5 — Finite tensor rank / border rank, ω programme (sector E substrate, cross-cutting)

| Path | Description | Method | First deliverable | Shared-infra dependencies |
|---|---|---|---|---|
| K5-P1 | Evolutionary program search for decompositions of one specific small tensor with open/recently-improved rank; exact evaluator = decomposition verification | M1 | **Verified decomposition** (construction), or certified failure to match known rank | Finite-case harness; ShinkaEvolve slot |
| K5-P2 | RL search (AlphaTensor pattern) on the same target as a cross-check of K5-P1's ceiling; compare sample efficiency | M3 | Decompositions + **method-selection verdict** for the leg | GPU budget (§3) |
| K5-P3 | Mine rank tables for anomalies: rank/border-rank gaps, disagreements between lower-bound methods | M5 | **Target shortlist** where lower-bound methods disagree | — |
| K5-P4 | Systematise lower-bound computation (flattening, substitution) across the K5-P3 shortlist | M5 | **Certified lower-bound dataset** | Finite-case harness |
| K5-P5 | Self-modifying wrapper over K5-P1/P2 search configurations | M6 | Revised search configs + benchmark delta | M6 sandbox |

**Portfolio shape:** 24 paths total. Construction legs (K5, K4-P1, K2-P2, K3-P3) have cheap exact evaluators and compound daily; proof legs (M2 paths) are slow but produce permanent catalogue artefacts; M5 paths are the cheapest and feed targets to everyone else; M6 paths never run first — they wrap a path only after that path has produced at least one full gate cycle of logs to learn from `[PARAM: M6 unlock rule]`.

---

# 2. Bayesian Coordination Model

## 2.1 What is being predicted

For each path, the quantity is **P(interesting)** = probability the path produces something *interesting* within its first gate cycle — where "interesting" is defined per path in advance as any of: a new certified artefact (construction, counterexample, lemma, merged catalogue step), an anomaly meeting the PEAKING definition (§2.4), or a result that reprices a sibling path. A routine confirmation of known results is **not** interesting. This definition is what keeps the model honest: it prices discovery, not activity.

## 2.2 Priors (judgment calls, grounded in Phase 1 base rates)

Base-rate anchors from Phase 1 evidence:

- **Left to Solve composition:** of ~3,093 claimed "open" solves, an independent same-day recheck found only ~35 genuinely new open results dated after 2026-11-29, ~90% of solves are OEIS-class shallow items, and 1,927 proofs were flagged misstated. Base rate for *interesting* output on hard curated problems per attempt cycle: **low (≈0.05–0.15)** for direct proof assaults.
- **AlphaEvolve on Sidorenko:** found no counterexamples and no proof progress on stronger variants → discount M1 counterexample priors on K2; extremal-shape *data* is the realistic yield.
- **AlphaTensor track record:** reliably reproduced and sometimes improved known ranks → K5 search paths get the highest construction priors in the portfolio.
- **M4 failure mode:** the Erdős-#333 pattern (literature rediscovery presented as a solve) and the 1,927 misstated proofs → M4 paths are discounted unless a human fidelity check is built into the path itself (K3-P1, where the check *is* the deliverable).
- **M5 paths:** the dataset deliverable is near-guaranteed; the *anomaly* is not. Priors below price the anomaly, not the dataset.

| Path | Prior P(interesting) | Beta(α, β) | One-line justification |
|---|---|---|---|
| K1-P1 | 0.30 | (3, 7) | Finite frontier is computable today; extremal outliers plausible but the √rank barrier has absorbed decades of finite evidence |
| K1-P2 | 0.25 | (2.5, 7.5) | M4 scoping is cheap and often productive, discounted for rediscovery/misstatement base rates |
| K1-P3 | 0.15 | (1.5, 8.5) | Search beating hand bounds on extremal candidates is the hard step; usually matches, rarely beats |
| K1-P4 | 0.35 | (3.5, 6.5) | Known results → formalisation is tractable; risk is catalogue-statement fidelity (UNVERIFIED in Phase 1) |
| K1-P5 | 0.10 | (1, 9) | M6 wrappers have no track record in this domain; unlock rule delays it anyway |
| K2-P1 | 0.30 | (3, 7) | Entropy method has a real success history per-class; one small H is a fair target, chain may stall at the known hard step |
| K2-P2 | 0.20 | (2, 8) | AlphaEvolve's null result is direct evidence; prior prices extremal-shape data, not a counterexample |
| K2-P3 | 0.55 | (5.5, 4.5) | Highest in portfolio: the proof already exists, deliverable is pipeline + merged step; risk concentrated in Mathlib graphon gaps |
| K2-P4 | 0.35 | (3.5, 6.5) | Literature is rich and the stall points are documented; atlas is likely, a *usable* shortlist less certain |
| K2-P5 | 0.10 | (1, 9) | Proposer-tuning on a symbolic search with thin success signal; GEPA-class gains are real but domain transfer is unproven |
| K3-P1 | 0.50 | (5, 5) | Human-led fidelity work on a concrete text; the main risk is the remainder collapsing (which is itself a decisive, portfolio-moving answer — counted interesting) |
| K3-P2 | 0.30 | (3, 7) | Small-case thresholds are computable; distinguishing growth shapes at reachable sizes is the uncertainty |
| K3-P3 | 0.20 | (2, 8) | Beating trivial lower-bound patterns by search is possible but known constructions are strong |
| K3-P4 | 0.35 | (3.5, 6.5) | Small-r cases are finite and formalisable once K3-P1 lands; depends entirely on that sign-off |
| K3-P5 | 0.25 | (2.5, 7.5) | Tensor-price argument is recent and explicit-constant extraction is exactly what such arguments resist |
| K4-P1 | 0.40 | (4, 6) | Adversarial co-evolution with an exact DP evaluator is the best-matched method/problem pair in the E leg; worst-case sequences are a real deliverable even without a refutation |
| K4-P2 | 0.25 | (2.5, 7.5) | Pattern-mining small tables often finds nothing at reachable sizes; predictor emergence is the gamble |
| K4-P3 | 0.20 | (2, 8) | LLM-proposed potentials mostly die in the evaluator (Phase 1 first-gate shape); survivors are valuable |
| K4-P4 | 0.35 | (3.5, 6.5) | Small-k formalisation is bounded and checkable; catalogue-statement fidelity is the risk (UNVERIFIED) |
| K4-P5 | 0.10 | (1, 9) | Same M6 discount as K1-P5 |
| K5-P1 | 0.45 | (4.5, 5.5) | AlphaTensor/FunSearch lineage: matching known rank is likely, beating it on *some* target across the leg is a fair bet |
| K5-P2 | 0.40 | (4, 6) | RL tensor search is proven but sample-hungry; priced slightly below K5-P1 on cost-efficiency |
| K5-P3 | 0.35 | (3.5, 6.5) | Rank tables are extensive and lower-bound disagreements are documented; anomaly shortlist is a realistic yield |
| K5-P4 | 0.30 | (3, 7) | Lower-bound computation is deterministic work; "interesting" requires a bound that *moves*, not just computes |
| K5-P5 | 0.10 | (1, 9) | Same M6 discount |

`[PARAM]` All priors are defaults for the operator to adjust; the machinery in §2.3–2.5 does not depend on these exact values.

## 2.3 Update machinery

**Per path:** a Beta(αᵢ, βᵢ) posterior over P(interesting). A gate cycle returns a scored outcome **q ∈ [0, 1]** (0 = nothing, 0.5 = expected deliverable landed, 1 = deliverable plus anomaly) and an evidence weight **w** set by gate depth: G0 w=2, G1 w=5, G2 w=12, G3 w=30 `[PARAM]`. Update:

```
αᵢ += w · q        βᵢ += w · (1 − q)
```

**Problem-level coupling:** each problem p carries a *fertility* posterior F_p ~ Beta(α_F, β_F), initialised at the mean of its paths' priors. Every gate result on any path of p also updates F_p at a discounted rate set by the coupling coefficient **λ = 0.3** `[PARAM]`:

```
α_F += λ · w · q        β_F += λ · w · (1 − q)
```

**Effective prior for decisions:** a path's decision score blends its own evidence with the problem's fertility — this is the mechanism by which one method's result reprices its siblings:

```
scoreᵢ = (1 − λ) · mean(Betaᵢ) + λ · mean(F_p)
```

A success on K2-P2 therefore raises the *effective* score of K2-P1/P3/P4 even before they run again; a failure drags them down at 30% strength. Cross-problem coupling is **not** modelled, with one exception: the K2↔K3 entropy/tensor-price toolkit correlation identified in Phase 1 is handled by a manual rule — a PEAKING signal on either problem raises λ for the pair to 0.5 for one cycle `[PARAM]`.

**Scoring q:** q is assigned by the gate runner from a per-path rubric written *before* the cycle runs (what counts as 0 / 0.5 / 1 for this path at this gate), stored with the path. Rubrics are pre-registered in the repo to prevent post-hoc grade inflation — the ScientistTwo circularity failure (evaluator inside the loop grading its own output) is the anti-pattern this blocks.

## 2.4 Signal detection — operational definitions

Phase 1 defined the three signals qualitatively; here they are made measurable. Each path's rubric names its concrete thresholds at setup; the generic detectors are:

| Signal | Operational definition (any one trigger suffices) | Detector |
|---|---|---|
| **DAMPENING** | (a) scoreᵢ falls ≥ 0.15 below its prior after a gate cycle with no PEAKING/ORTHOGONAL flag; **or** (b) certified-artefact yield per cost unit falls for 2 consecutive cycles; **or** (c) search-specific saturation: best-objective improvement < 0.1% over the final 50% of a search budget (M1/M3 paths) | Belief updater (a); cost ledger (b); gate runner (c) |
| **PEAKING** | An extremal statistic crosses its path threshold: non-constant object within relative ε = 10⁻³ of a bound previously attained only by trivial objects (K2-P2); **any** decomposition below best-known rank (K5-P1/P2); a metric space where all known algorithms exceed ratio k while a nonstandard one does not (K4); a rectangle-cover spike non-monotone in rank at > 3σ over the path's fitted null trend (K1); small-case thresholds fitting a growth law with R² > 0.98 that differs from the claimed shape (K3-P2) | Gate runner evaluates path rubric thresholds on every artefact |
| **ORTHOGONAL** | (a) ≥ 30% of a path's top-decile artefacts share a structural property the path did **not** select for (symmetry group, alternate invariant, algebraic structure); **or** (b) a cross-problem transfer event: an artefact/lemma from one problem is applied to another (the K4→R1 calibration bridge in Phase 1 is the type specimen); **or** (c) the binding constraint in a failed proof chain is identified as a known result from another field | Artefact classifier (a); human reviewer or M4 classifier flags (b), (c) |

**Override rule (from Phase 1, hard):** any PEAKING signal, at any gate, on any path, promotes that path immediately and freezes bench promotion for the whole portfolio until the peak is investigated. ORTHOGONAL signals do not promote automatically; they open a *direction review* (human, ≤ 2 hours `[PARAM]`) that may spawn a new path.

## 2.5 Kill / promote / park

| Decision | Criterion (evaluated after every gate cycle) |
|---|---|
| **Promote** to next gate | scoreᵢ ≥ 0.45 `[PARAM]`, **or** PEAKING at any score |
| **Continue** at same gate | 0.20 ≤ scoreᵢ < 0.45 and no DAMPENING trigger |
| **Park** (zero spend, state retained, re-reviewed each portfolio cycle) | 0.08 ≤ scoreᵢ < 0.20, or DAMPENING trigger (b)/(c) once |
| **Kill** | scoreᵢ < 0.08 after G1 or later; **or** two consecutive DAMPENING cycles; **or** fidelity failure (immediate, any gate — a misstated target invalidates everything downstream) |

**Bench wiring:** a kill fires the Phase 1 §4 promotion mapping automatically — K3 fidelity failure → **R3**; K1 catalogue-statement failure → **R2**; K5 evaluator/harness failure after one repair attempt → **R4**; K4 exhausted finite frontier → **R1**; K2 entropy wall with no ORTHOGONAL bridge → **R5**. A promoted reserve enters at G0 with its own prior set by the same base-rate procedure, and inherits the killed path's remaining budget share. Reserves are catalogue-absent (Phase 1 §4), so their G0 always includes the formalisation-cost probe the mains were spared.

## 2.6 Worked example — K2 (Sidorenko), one gate result

**Setup.** Priors from §2.2: P1 (M3) Beta(3, 7), mean 0.30 · P2 (M1) Beta(2, 8), mean 0.20 · P3 (M2) Beta(5.5, 4.5), mean 0.55 · P4 (M5) Beta(3.5, 6.5), mean 0.35. Fertility F ~ Beta(3, 7), mean 0.30. λ = 0.3. Initial decision scores: P1 = 0.7(0.30)+0.3(0.30) = **0.30**; P2 = 0.7(0.20)+0.3(0.30) = **0.23**; P3 = 0.7(0.55)+0.3(0.30) = **0.475**; P4 = 0.7(0.35)+0.3(0.30) = **0.335**.

**Event.** K2-P2 runs its G1 cycle (w = 5). The evolutionary hunt finds no counterexample — but a *non-constant* step graphon ties the constant graphon within relative 2×10⁻⁴ on an unproved H. That crosses the PEAKING threshold (ε = 10⁻³, non-trivial object). Rubric score q = 0.8.

**Updates.**
- P2: α = 2 + 5(0.8) = 6.0; β = 8 + 5(0.2) = 9.0 → own mean 6/15 = **0.40**.
- Fertility: α_F = 3 + 0.3·5·0.8 = 4.2; β_F = 7 + 0.3·5·0.2 = 7.3 → F mean = 4.2/11.5 ≈ **0.365**.
- New decision scores: P2 = 0.7(0.40)+0.3(0.365) = **0.39** (was 0.23); P1 = 0.7(0.30)+0.3(0.365) = **0.32** (was 0.30); P3 = 0.7(0.55)+0.3(0.365) = **0.49** (was 0.475); P4 = 0.7(0.35)+0.3(0.365) = **0.35** (was 0.335).

**Decisions.** P2's raw score (0.39) is below the 0.45 promote threshold — but the PEAKING override fires: **P2 promotes to G2 immediately**, bench promotion freezes portfolio-wide, and K2-P1 is re-aimed at the tying graphon's H first (its chain search now has a concrete extremal shape to explain). One method's anomaly repriced all four paths and reordered the queue — that is the coordination the model exists to produce.

---

# 3. Cost Model

## 3.1 Cost classes (planning estimates, not quotes)

Phase 1 used S/M/L qualitatively; Phase 2 prices them. All figures are planning estimates for budgeting, labelled as such, in USD at typical cloud/API rates as of Dec 2026.

| Class | Compute/API spend | Wall-clock | Human time | Phase 1 meaning |
|---|---|---|---|---|
| **S** | < $50 | < 1 day | < 1 h | Hours, single machine / trivial API spend |
| **M** | $50–$500 | 1–3 days | 1–8 h | Days, modest compute or a few human-hours |
| **L** | $500–$5,000 | 1–3 weeks | 8–40 h | Days-to-weeks of compute or sustained human review |
| **XL** | > $5,000 | > 3 weeks | > 40 h | Programme-scale; requires explicit operator approval per occurrence `[PARAM]` |

## 3.2 Cost per function in the loop

| Function | Class | Notes |
|---|---|---|
| Proposer call — M4/M5 round (frontier LLM, long context) | S | Per round; dozens of rounds per gate cycle are normal and still S–M in aggregate |
| Proposer call — M3 symbolic/RL training run | M (G1) → L (G2) | GPU-hours dominate; K5-P2 is the portfolio's hungriest proposer |
| Evaluator / verifier run (exact check: decomposition, density, ratio-vs-DP) | S | The cheap exact gates are the portfolio's structural advantage; cost is in the *search*, not the checking |
| Finite-case harness run (exhaustive small-case enumeration) | S–M | Grows combinatorially with case size — see cliffs, §3.3 |
| Formalisation hour (human-guided Lean work) | M per session block | Priced in human time, not compute; the kernel check itself is S |
| Human statement-fidelity review | M per statement | The scarcest resource in the portfolio; cannot be parallelised past the available expert pool |
| M6 self-modification cycle | L | Each self-modification must be benchmark-re-validated before adoption (DGM pattern); an unvalidated self-modification is never adopted — this is a hard rule, not a cost saving opportunity |
| Feedback-layer round (GEPA-style proposer tuning) | S–M | Cheap per round; value entirely conditional on gate quality (§6 of Phase 1) |
| Signal-detection pass | S | Automated over artefacts + ledger; runs every cycle |
| Lease / PR / catalogue ops | S | Owner's machine and GitHub account (Phase 1 §2.2); negligible cash cost |

## 3.3 Portfolio budget sketch — one full gate cycle

A "full gate cycle" = G0 across all 24 paths, then G1 for paths that pass G0 (expected ≈ 10–12 paths at the §2.2 priors).

| Stage | Compute/API | Human time | Dominated by |
|---|---|---|---|
| G0 sweep (24 paths) | **$300–$900** | **10–20 h** | K3-P1 fidelity work and K1-P2 / K4-P3 human filtering — cash is trivial, expert hours are the budget |
| G1 (survivors) | **$3,000–$12,000** | **20–60 h** | K5-P1/P2 search compute; K2-P3 formalisation sessions |
| **One full cycle, cheap end** | **≈ $3,500–$13,000** | **≈ 30–80 human-hours** | — |

**Expensive cliffs** (where a path leaves the table above):

1. **Mathlib infrastructure gaps (K2-P3, any M2 path).** If graphon/Lebesgue machinery is missing, one formalisation path can consume an XL block of human-guided Lean work before producing anything. The G0 probe for every M2 path exists precisely to detect this cliff before G1 money moves.
2. **Human fidelity review throughput.** K3-P1 gates four other K3 paths. If expert review is unavailable, K3 stalls at zero cash burn but also zero progress — a scheduling cliff, not a cost cliff.
3. **Tensor search scale (K5).** Moving from small named tensors to larger targets multiplies GPU cost by orders of magnitude per target; G2+ tensor work is L–XL per target and must be target-by-target approved.
4. **M6 validation.** Each adopted self-modification costs an L-class benchmark re-validation; an enthusiastic M6 path can quietly become the portfolio's largest line item. Mitigation: M6 paths are capped at one cycle per portfolio cycle `[PARAM]`.
5. **Exhaustive enumeration walls (K1-P1, K3-P2, K4-P1).** Finite-case costs are exponential in case size; the harness must report the size at which the next case costs 10× the last, and stop there by default `[PARAM: enumeration ceiling]`.

---

# 4. Gate Ladder (G0 → G3, uniform across all paths)

| Gate | Purpose | Typical cost | Entry criteria | Exit criteria |
|---|---|---|---|---|
| **G0 — Quick check** | Kill the empty attack surfaces cheaply (hours) | S (M for human-led paths) | Path defined; rubric pre-registered; evaluator/harness exists or is itself the G0 deliverable | **Pass:** deliverable-or-signal at rubric q ≥ 0.5, or a PEAKING/ORTHOGONAL flag. **Fail:** q < 0.5 → score update; path continues only if score ≥ 0.20 |
| **G1 — First real attempt** | One full method cycle at production quality (days) | M–L | G0 pass; budget share allocated; for M2 paths, statement-fidelity sign-off on file | Certified artefact, **or** a localised obstruction (knowing exactly which step fails is a G1 success at q = 0.5), **or** clean failure → update + kill/park test |
| **G2 — Sustained attempt** | Weeks of iterated cycles with feedback-layer tuning of the proposer between rounds | L (XL by approval) | G1 artefact or PEAKING; score ≥ 0.45 or override | New artefact class (not just more of G1's), or two consecutive DAMPENING cycles → park/kill + bench test |
| **G3 — Proof-grade push** | The only stage where full Lean formalisation of *new* results enters | L–XL | G2 survivor with a complete informal argument or a construction whose proof obligation is well-scoped; **mandatory human statement-fidelity review of the exact Lean statement before work begins** | Kernel-checked proof with only permitted axioms (propext / Classical.choice / Quot.sound), human review passed → eligible for catalogue submission (a separate operator decision, §7) |

**Ladder rules.**

1. **PEAKING overrides everything** — the ladder, the promotion schedule, and bench promotion (§2.4). A peak is investigated at G2 intensity immediately, funded from the portfolio reserve `[PARAM: 15% of cycle budget held as peak reserve]`.
2. **No gate skipping for M2/G3 work.** Search paths (M1/M3) may jump G0→G2 on a PEAKING signal; proof paths may not — statement fidelity is checked at the speed of humans, not of search.
3. **Rubrics before runs.** No cycle runs without its pre-registered q-rubric (§2.3). A result that cannot be scored cannot update beliefs.
4. **Every gate exit writes to the ledger** — artefact, q, cost actuals vs class, signals — whether the path continues or not. Negative results are portfolio assets (Phase 1 failure-yields) and are stored with the same care as artefacts.

---

# 5. Infrastructure Spec (design only — nothing built)

## 5.1 GitHub repo layout

One repo, event-sourced: the append-only gate log is the source of truth; belief state is a generated view, never hand-edited.

```
discovery-flywheel/
  problems/
    K1-log-rank/  K2-sidorenko/  K3-sunflower/  K4-kserver/  K5-tensor-rank/
      problem.md            # statement, sector mapping, catalogue status
      statement.lean        # the fidelity-checked statement (once it exists)
      paths/P1..P5/
        path.md             # method, sub-target, pre-registered q-rubric
        results.jsonl       # append-only gate results for this path
  bench/  R1..R5/           # reserve problems, same structure, dormant
  state/
    beliefs.toml            # GENERATED: per-path Beta params, fertility, scores
    cost-ledger.csv         # append-only: date, path, function, class, actual $
    signals.jsonl           # append-only: signal events with detector + evidence link
  artifacts/
    constructions/  datasets/  lemmas/  counterexamples/  statements/
  reviews/
    fidelity/               # signed human statement-fidelity reviews (directory not included in this export)
  harness/                  # the Rust organizer (§5.2)
  methods/                  # per-method adapters (M1..M6) + rubrics
  docs/  phase1-report.md  phase2-design.md
```

**Check-out discipline:** an agent (or human) works a path by taking a *lease file* (`paths/Pn/lease.json`: holder, start, heartbeat, budget cap) committed to the repo — deliberately mirroring Left to Solve's lease/heartbeat mechanics (Phase 1 §2.2) so the internal loop and the external catalogue speak the same protocol. Expired leases (> 6 h without heartbeat `[PARAM]`) are reclaimable by the organizer. Work lands as PRs against the path directory; the gate runner's verdict is a required status check — an artefact without a gate record does not exist as far as beliefs are concerned.

## 5.2 The Rust organizer

A single Rust binary, five responsibilities, no discovery logic of its own:

| Component | Responsibility |
|---|---|
| **Scheduler** | Owns the path queue; allocates budget shares by decision score (§2.3); enforces lease discipline, the M6 unlock rule, and the PEAKING freeze |
| **Cost ledger** | Records actuals per function call against §3 classes; enforces per-path and per-cycle caps; halts a path at cap, never silently overruns |
| **Gate runner** | Executes evaluators/verifiers; scores q against the pre-registered rubric; writes results.jsonl entries; the *only* component allowed to mark an artefact certified |
| **Signal detector** | Runs the §2.4 detectors over new artefacts and ledger data; emits signals.jsonl events; raises the PEAKING freeze |
| **Belief updater** | Recomputes beliefs.toml from results.jsonl + signals.jsonl (Beta updates, fertility coupling, kill/promote/park flags); deterministic and replayable — same log, same beliefs |

Design constraint: the organizer is deliberately *boring* — deterministic, replayable, no LLM inside the trust path. LLM-driven components (proposers, classifiers) are workers the organizer schedules, never the organizer itself.

## 5.3 Shared infrastructure the paths depend on

- **Lean/Mathlib environment** — one pinned toolchain for all M2 work and G3; a local lemma library that grows with every formalisation (entropy method, homomorphism densities, set-family bounds — thin in Mathlib today, so building it is itself a yield, per Phase 1).
- **Finite-case harness** — exhaustive enumeration + certificate checking, shared by K1-P1/P3, K2-P2, K3-P2/P3, K4-P1, K5-P1/P4. One harness, five problems: this is the portfolio's main economies-of-scale asset.
- **Symbolic checker** — computer-algebra verification of inequality chains (K2-P1, K3-P5).

## 5.4 The two-gate kernel design (from Phase 1 §6c)

One kernel, two storeys, one human gate:

1. **Lower gate — Anneal (google/anneal) for the Rust harness itself.** Target: UB-freedom and contract compliance of the organizer's critical components (gate runner, belief updater, ledger). *Caveats carried from Phase 1, unresolved:* Anneal is alpha; its default profile covers only a pointer-free scalar subset of Rust on x86-64 Linux; it has no independent security audit. **Design consequence:** Anneal verification is specified for the small deterministic core (belief arithmetic, ledger appends) that fits the verified subset, and explicitly *not* claimed for the whole organizer until Anneal matures. Do not let the architecture depend on coverage that does not exist yet.
2. **Upper gate — Lean kernel for proof artefacts.** LTS discipline adopted wholesale: no `sorry`, no axioms beyond propext / Classical.choice / Quot.sound, no `native_decide`, statements pinned so the target cannot be weakened (`type_of%`-style check).
3. **The human gate — statement fidelity, mandatory, twice.** Once before a statement enters G3 (and before any M2 path passes G1), and again before any external submission. Phase 1's central finding — mistranslation, not proof search, is the dominant error mode (1,927 misstated LTS proofs; Anneal's own threat model concedes the same for contracts) — makes this the one step that is never automated, never delegated to a rubric, and never waived for schedule.

## 5.5 Catalog tools → slots

| Slot | Tool | Status (Phase 1 §6) |
|---|---|---|
| M1 engine | **ShinkaEvolve** (Sakana) | ✓ verified; sample-efficient evolution, bandit LLM-ensemble selection |
| M1 pattern reference | AlphaEvolve | ✓ verified but closed; design pattern only, not a dependency |
| Feedback / backprop layer | **GEPA** (prompt evolution from trajectory reflection) | ✓ verified; tunes M3/M4 proposers between gate rounds |
| Feedback layer (skills) | EvoSkill, SkillClaw | ✓ verified (EvoSkill title spelled "Evoskill" in the paper); optional at launch, add when skill reuse becomes the bottleneck |
| Empirical gate construction | **Prime Intellect `verifiers`** (rubrics) | ✓ verified; builds G0/G1 soft gates — a scorer, never an exact gate |
| Memory / reuse | EverMemOS (paper) / EverOS (product); MemSkill | ✓ verified with naming correction; cross-cycle artefact and skill memory |
| M6 slot | **Darwin Gödel Machine**, **HyperAgents** | ✓ verified; empirical (benchmark) gating only — the proof-of-benefit requirement of the original Gödel machine was dropped by both, so M6 output is adopted only after L-class benchmark re-validation (§3.2) and only inside a sandbox with its own budget cap |
| M4 generation plumbing | google-gemini/demolab deep-research skill | ✓ verified in prior research |
| M4 runtime | gemini-cli, gemini-skills | **? UNVERIFIED** — not independently confirmed in Phase 1; treat as placeholders, do not design dependencies on them |
| Exact gates | Lean kernel (upper), Anneal (lower) | §5.4 |

---

# 6. What Phase 2 deliberately does not do

- No path has been run; no prior above has been tested against a single experiment. The priors are structured judgment, and the first G0 sweep is what begins converting them into measurements.
- No catalogue lease, statement, or submission is authorised by this document. Interaction with Left to Solve remains read-only until the operator decides otherwise (§7).
- The sector-native problems (Phase 1 §1, A/B/D/S/E/F) remain outside this portfolio: they have no catalogue presence and no exact gate today. The cluster is the catalogue-native interface, not a claim that these five problems outrank the sector-native ones in importance.

---

# 7. Phase 3 Launch-Readiness Checklist

Every item below is a decision or resource the **operator** must supply; launch is blocked until all are answered.

1. **Repo creation** — approve creating the GitHub repo (§5.1), under which account/org, public or private.
2. **Budget cap** — a hard per-cycle USD cap and a per-path cap (defaults to tune: cycle ≈ $13,000 cheap-end estimate §3.3; XL spend requires per-occurrence approval — confirm or change).
3. **Human review availability** — a named statement-fidelity reviewer (or the operator) with committed hours/week; K3-P1 and all G3 work queue behind this resource.
4. **Model / agent access** — which frontier models and API keys the M4/M5 proposers may use, and any per-model spend limits.
5. **Compute** — GPU access for K5-P2 and M3 paths: existing hardware, cloud budget, or defer those paths.
6. **Lean environment** — approve the one-time setup cost (toolchain + ~10 GB Mathlib, owner machine per catalogue mechanics) — setup only; no leases implied.
7. **Left to Solve interaction level** — choose one: (a) remain read-only, all work internal; (b) lease problems and submit steps under the operator's GitHub identity; (c) formalisation contributions only (statements, not proofs). *Separate decision from launch itself; (b)/(c) are external submissions and need their own explicit go.*
8. **M6 sandboxing** — approve or defer the M6 paths (K1-P5, K2-P5, K4-P5, K5-P5): they require an isolated environment and L-class validation per adopted change; deferring them costs nothing at G0/G1.
9. **Anneal scope** — accept the §5.4 limitation (verified subset only) or defer Anneal entirely until it matures; either is compatible with launch.
10. **Peak reserve** — confirm the 15% budget reserve and the rule that a PEAKING signal can spend it without a fresh approval round.

*End of Phase 2 design. Design and analysis only — no repo created, nothing installed, leased, submitted, or run.*
