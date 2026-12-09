# Corpus 2 Audit — "Dynamic Discovery Corpus of Methodologies" (PDF + 4D Workbench HTML)

**Date:** 2026-12-08 · **Auditor:** subagent, for the Discovery Flywheel programme
**Sources audited (externally supplied, treated as untrusted claims):**
- `Optimizing_Forensic_Dissection_and_Synthesis_of_the_Dynamic_Discovery_Corpus_of_Methodologies.pdf` — a two-part synthesis ("Optimizing Dynamic Discovery Methodologies…" + "Forensic Dissection and Synthesis… v2.0 Protocol, Phases 0–7") over 32 artifact groups (A01–A32), evaluated as of 2026-12-06.
- `the_4d_industrial_dynamic_discovery_flywheel_self_optimizing_research_workbench.html` — an interactive mock ("4D Industrial Dynamic Discovery Flywheel") presenting 9 "discovery engines," a self-optimization runtime, and live telemetry.

**Audit standard:** every claim checked against primary sources (arXiv full texts, journal versions, official repos), never the corpus's own say-so — same standard as the previous method-catalogue audit recorded in `methods/README.md`.

**Programme context used:** the internal operations log (not included in this export), `docs/` (phase2-design, expansion-sweep-plan, meta-metric-spec, risk-reward-layer), `methods/README.md`, `pool/pool.jsonl` (300 entries: Tier A 28 / B 159 / C 113), `state/`. Standing constraints honoured throughout this design: $0 external spend, S cost class preferred, no G3, no Lean beyond lookups, M6 locked, no Left to Solve interaction, K3 fidelity review remains the operator's alone.

---

## 0. Corpus-level findings (read first)

1. **The PDF and the HTML are not the same corpus.** The PDF's method set is: d_H routing, TEMPO-BP, EBBI, QDistEvol (as it mis-describes it), GraphMP, MetaBBO Λθ, Chain Theory ledgers, Family 379 geometry, plus DFT/NIF assimilation. **Two of the HTML's nine "engines" do not appear in the PDF at all**: #7 (egg/Enumo/CCLemma — zero mentions) and #9 (Nuclear_DNA/Jaffe — zero mentions). Conversely the PDF's KAIST substrate-gate material (A03) is promoted in the HTML into a named "MOF Guard" that no source paper contains.
2. **The PDF itself is a genuine, largely faithful forensic synthesis of real late-2026 preprints.** Its artifact census (A01–A32) checks out wherever spot-verified, and several of its internal numbers are exact (see §2). Its failure mode is *conflation*: it merges distinct papers into single "methodologies" (worst case: EBBI + QDistEvol + Bicycle Race, §1.3).
3. **The HTML layer is where fabrication concentrates.** Its telemetry is decorative invention: intermediate distillation values G₁ = 5.82%, G₂ = 3.91% (no paper reports these), "Open-Gate Discharges LEAN 4: 12/74", "Substrate Rejections: 15", triplet scores a = 14, b = 89.4%, c = 0.78, J(φ) values L₀ = 0.0264 / L(φ) = 0.0258 — none traceable to any source. The HTML should be treated as a UI sketch over the PDF, not as evidence.
4. **Almost everything real in the corpus is QEC-decoding research.** Six of the nine engines (1, 2, 3, 4, 5, and the QEC half of 8's examples) come from one literature cluster: qLDPC decoding and code search, Sep–Nov 2026. The corpus's "discovery methodology" framing is a re-narration of decoder engineering. Transfer value to the flywheel is real but indirect — it lives in the *allocation and gating patterns*, not the algorithms (§3).

---

## 1. Per-method verdict cards

### 1.1 Disagreement Triage — d_H (BP vs OSD-0), adaptive qLDPC decoding

- **What it actually is:** A per-instance compute router for qLDPC decoders. Run cheap BP + OSD-0; the Hamming distance d_H = ‖ê_BP ⊕ ê_OSD0‖₀ between the probabilistic hard decision and the syndrome-consistent algebraic correction is a zero-cost internal risk signal; escalate only the top-risk fraction to a truncated 1FV search.
- **Primary source:** Wang & Coveney, "Adaptive decoding of quantum LDPC codes through decoder disagreement," arXiv:2609.37629 (30 Sep 2026). **REAL.**
- **Number provenance:**
  - **0.951 AUROC — TRACEABLE, with a provenance caveat.** It is the *radial* lifted-product code (n = 90, k = 8) at p = 0.008: AUROC 0.951 [0.946, 0.956], vs r_BP 0.832 and w_s 0.707 — exact match to the paper's §V/table. On the headline [[144,12,12]] code the figures are 0.958 / 0.958 / 0.937 (p = 0.006/0.007/0.008). The HTML displays "0.951" as the flywheel's generic failure-prediction AUROC with no provenance; the PDF at least attaches it to the radial code. Also real: hardware AUROC 0.853 on Quantinuum H2 (the HTML's "H2: 0.853" is genuine).
  - **91.5% gain recovery at 20% escalation — TRACEABLE.** It is the p = 0.007 operating point of 91.9% / 91.5% / 84.9% (p = 0.006/0.007/0.008); the paper's abstract range is 85–92%. Corpus use is fair.
  - **Caveat the corpus itself records (Phase 4.1):** on the [[72,12,6]] low-headroom control, OSD-0 and full 1FV both fail 83/300 shots — the signal ranks risk perfectly and buys *nothing* when the deep solver has no headroom. Any adoption must include a headroom check (the HTML's "Discordant Headroom Monitor" is, unusually, a faithful import of this caveat).

### 1.2 TEMPO-BP predictive memory

- **What it actually is:** A BP decoder variant that adapts each variable node's memory strength γ_i online via local feedback (brake/hold around a target Γ), breaking the limit-cycle trapping sets that stall memory-BP on loopy Tanner graphs.
- **Primary source:** You, Li, Yuan, Yao, "Closing the loop on memory," arXiv:2611.21086 (16 Nov 2026); open code (github.com/Yomure/tempo-bp). **REAL.**
- **Number/formula provenance:** The corpus's update form R_i^(t+1)(γ_i) = [L_i + Q_i^(t+1)] + γ_i[R_i^(t) − L_i] is the standard memory-BP recursion with TEMPO's state-dependent γ_i — faithful. Headline paper results (gross code p = 0.4%: 0.73% vs 2.51% failure vs BP+OSD+CS-10; ~16-iteration convergence on the illustrative hard shot) match the abstract/full text. No fabricated numbers found.
- **Note:** Pure decoder-internal algorithm. Nothing in it is a "discovery method" beyond the generic principle *damp an oscillating iterative solver with local feedback* — a principle the programme already uses (ALS damping, detector variance floors).

### 1.3 EBBI bandit pruning + "witness ladders / QDistEvol"

- **What it actually is — three real things welded into one fictional pipeline:**
  - **EBBI** (Evolution-Based Best-arm Identification) is real: Bønnelykke, Joecker, Krogstrup, Michal, Svendsen, "Decoder- and Noise-Aware Optimization Framework for Clifford-Deformed Quantum Error-Correcting Codes," arXiv:2610.13589 (9 Oct 2026). It searches *Clifford deformations of the rotated surface code* with PyMatching as the black-box decoder: Beta(α = #faults+1, β = #successes+1) posteriors per candidate, sample the max-std arm until its std shrinks 1.5× (1.25S extra shots), prune when the 2.5% lower quantile of one arm exceeds another's 97.5% upper quantile (γ = 2.5%, verified verbatim in the paper), repopulate by mutating the current best.
  - **QDistEvol** is also real but is a *different algorithm by different people*: Webster & Browne, "Engineering Quantum Error Correction Codes Using Evolutionary Algorithms," IEEE Trans. Quantum Eng. 2025 (arXiv:2409.13017) — an evolutionary *code-distance estimation* heuristic. It has no bandit, no Beta posteriors, no bicycle-code discovery pipeline, no staged circuit scheduling.
  - The **~1 ms witness rejection** and the staged exact-distance funnel belong to Lee's *Bicycle Race* census (arXiv:2610.13880, corpus A07): randomized witness searches + dist-m4ri exact verification over 12,448 two-block codes.
- **Verdict: REAL BUT DIFFERENT — the corpus's composite "methodology #3" does not exist in any source.** The PDF narrates EBBI as the inner loop of "QDistEvol's bicycle-code discovery pipeline"; no such pipeline exists. The HTML then inherits the weld ("EBBI Bandit & Witness Ladders").
- **Number provenance:**
  - **30×–1,100× shot cuts — TRACEABLE to the EBBI paper.** Abstract: "up to ~1100× fewer shots than random search" at distance 3. The 30× (HBD-SI1000, p = 0.1%) and ~450× (HBD, 0.1%) points are the paper's other operating points as reported consistently across the PDF's Phases 0/4/6. Caveat: the baseline is *random search*, not a tuned competitor — the multiplier prices EBBI against the weakest possible baseline.
  - **γ = 2.5% — TRACEABLE** (paper: "We use γ = 2.5%… non-overlap of the central 95% credible regions").
  - **~1 ms witness — TRACEABLE but mis-filed**: it is Bicycle Race's witness search, not EBBI/QDistEvol.
  - **B-XZZX discovery — TRACEABLE** to the EBBI paper (abstract-verbatim: differs from XZZX on O(d⁻¹) of qubits, advantage ~5% at d = 3 → ~12% at d = 11). The PDF's failure-mode discussion (16/25 → 0/25 convergence collapse as p_search rises 0.1% → 0.5%) is the paper's own §V safeguard material — genuinely useful, see §3.

### 1.4 GE-DSL / MAP-Elites grammatical evolution

- **What it actually is:** Published BP decoders rewritten in a typed DSL (38 operations, 8 groups), then grammatical evolution + MAP-Elites (1-D cost-behaviour archive acting as an explicit Pareto-front discoverer) searches program space — *no LLM in the variation loop* (the paper is explicit, and positions itself against LLM-driven program search).
- **Primary source:** Dueñez, Hernandez Sanchez, Duéñez-Guzmán, Sadedin, "Evolving Decoding Algorithms for Quantum Error Correction," arXiv:2611.25880 (19 Nov 2026), NeurIPS 2026 EvoRobust Workshop. **REAL.**
- **Number provenance:**
  - **38 typed ops — TRACEABLE** (paper §2: "38 typed operations in eight groups"; the corpus's Phase 3 group-by-group unrolling sums correctly: 9+5+5+7+3+2+5+2 = 38).
  - **17.1×–41.0× "speedup" — TRACEABLE BUT MISATTRIBUTED in the HTML.** Paper Table 1: those factors are what you get by *re-parameterising the published decoders with BP damping, before any search* — and **every damped member is less accurate** (e.g., BP+OSD-0: 41.0× faster, LER 0.04355 → 0.05525). Evolution's own wins are different and smaller (C03: 23% fewer errors than the damped reference at 0.64× its time). The HTML markets "17.1×–41.0×" as the GE-DSL/MAP-Elites Pareto achievement, erasing both the true cause (a hidden parameter exposed by transcription) and the accuracy cost. The PDF is more careful but still files the number under the method's headline gains.
  - The transferable lesson is the paper's Contribution 1, not its evolution results: *transcribe the incumbent algorithm into a typed representation and its hidden parameters fall out* — one of them (damping) was worth 17–41×.

### 1.5 GraphMP model factory (distillation G₀→G₃)

- **What it actually is:** Expert iteration for qLDPC decoding. A small learned message-passing decoder (GraphMP) is embedded in beam search (width W, depth R); verified search trajectories are distilled into the next generation (G₀→G₃), with collection difficulty raised across generations. Demonstrated **in simulation only**, on the Mitten150 code family (corpus A19 flags this itself).
- **Primary source:** Bilgin, Hou, Srinivas Murali, You, "Distilling Knowledge from Search: Decoder Model Factory for Quantum LDPC Codes," arXiv:2610.41398 (30 Oct 2026), EdenCode. **REAL.**
- **Number provenance:**
  - **8.17% → 2.64% — TRACEABLE TO v1, SUPERSEDED.** v1 of the paper: "pooled single-pass logical error rate is 8.17%; search lowers it to 3.67% at W=8, R=10 and 2.64% at W=32, R=10." The **current v2 revises these to 7.99% → 3.76% → 2.86%**. The corpus (frozen 2026-12-06) quotes v1. Anyone citing 8.17→2.64 today is citing retracted-by-revision numbers.
  - **10,753 parameters — TRACEABLE** (paper, model-size discussion: "GraphMP has 10,753 model parameters"). Note it is the *decoder's* size, not a "compact core" the factory converges to, as the HTML implies.
  - **HTML-only fabrications:** the per-generation ladder G₁ = 5.82%, G₂ = 3.91% appears in no version of the paper. The paper reports beam-search endpoints and factory-run aggregates, not that staircase.
  - **Terminology collision (programme-relevant):** the corpus's "G₀→G₃" are *model generations*. In this programme G0–G3 are the *gate ladder*, and G3 means proof-grade. Importing GraphMP vocabulary unmarked would corrupt gate-ledger semantics. See §5.

### 1.6 MetaBBO dynamic landscape Λθ

- **What it actually is:** NeurELA — a two-stage attention network that replaces hand-crafted Exploratory Landscape Analysis features in meta-black-box-optimization, mapping a live candidate population {X_i^t, y_i^t} to an h-dimensional dynamic optimisation-status vector s_i^t = Λθ(·), which a meta-policy uses to configure the low-level optimiser online.
- **Primary source:** Ma, Chen, Guo, Gong, "Neural Exploratory Landscape Analysis for Meta-Black-Box-Optimization," arXiv:2408.10672 (ICLR 2025); code public (GMC-DRL/Neur-ELA). **REAL** — the corpus's formula and its "replaces expensive 50-feature static ELA" line are NeurELA's abstract, near-verbatim. The corpus never names NeurELA, presenting "MetaBBO Λθ" as if it were a method from its own notebook cluster; it is in fact a 2024/25 ML paper from an unrelated community, and it is **not among the PDF's 32 artifact groups** — it enters only through the DNO synthesis prose.

### 1.7 E-Graph theory exploration (egg / Enumo / CCLemma)

- **What they actually are — all three REAL, none in the PDF:**
  - **egg**: Willsey et al., "egg: Fast and Extensible Equality Saturation," POPL 2021 — the standard e-graph library.
  - **Enumo**: Pal et al., "Equality saturation theory exploration à la carte," arXiv:2609.14527 (Sep 2026) — a DSL for programmable rewrite-rule synthesis (workloads, cvec candidate generation, ruleset minimisation; `candidates_by_diff` is its real extraction operator, correctly quoted in the operator's build prompt).
  - **CCLemma**: Kurashige et al., "CCLemma: E-Graph Guided Lemma Discovery for Inductive Equational Proofs," Proc. ACM Program. Lang. 8 (ICFP 2024), doi:10.1145/3674653 — equality saturation over stuck proof states proposes *connector lemmas* for inductive equational goals; solves 50% more problems than the next-best tool on its hard benchmark set.
- **Discrepancies in the corpus's presentation:** (a) the trio is an HTML-layer assembly, absent from the PDF's census; (b) the HTML's claim that e-classes "lock under emerald Lean 4 nodes" is not a property of any of the three tools — CCLemma is a standalone prover for equational goals over recursive definitions, egg/Enumo are Rust/Haskell-side libraries; **none has a Lean integration**. Any pipeline "e-graph → Lean lock" would be new engineering, and the Lean end of it sits behind this programme's hard stops (§5).

### 1.8 Hybrid geometry & open-gate ledger (Family 379 hull + Chain Theory)

- **Family 379 part — REAL, already known to the programme.** OpenAI, "Euclidean Geometry in the Asymptotic Spectrum of Tensors" (openai/math, 24 Nov 2026): for sites S sharing a q-valued label tensor, H(Δ_S(q)) = W(S)·log₂ q with W the Gaussian mean width of conv(S); two sites → Euclidean distance; interior sites → zero marginal price. The finite-dimensional CAT(0) case is Lean-formalised (SpectralFlatLaw.lean); the infinite-dimensional lift and several companion bounds are **not** formalised, and the companion ω = 9/4 claim remains unverified — exactly as the programme's own Expanded Cycle 1 watch already records. The corpus's treatment of this is, to its credit, appropriately hedged.
- **Chain Theory part — REAL ARTIFACT, SELF-PUBLISHED, claims UNVERIFIED.** Wissner-Gross's self-hosted compendium (alexwg.org, Oct 2026): the 74 open results / 48 re-posed questions / 133 conditional clauses are counts from *its own tables* (238.1/239.1/240.1), its "dual-engine byte-equal" checks are internal, and there is no external peer review. The corpus repeats its self-description ("correspondence by name" for the Standard-Model identification is the author's own hedge). As a *method*, the "open-gate ledger" is disciplined bookkeeping of claim status and premise direction — which this programme already implements (state files, gate ledger, fidelity queue). Nothing new to adopt; nothing safe to cite as external validation.
- **Verdict: REAL BUT DIFFERENT** — a real theorem (379) plus a real-but-un refereed ledger practice, presented as one "engine." The hull formula prices *lemma reuse*, and the corpus's own Cost Correspondence section correctly warns it is **not** a research-cost estimate — the HTML's "zero marginal cost inside hull" scheduling gloss drops that warning.

### 1.9 Unconstrained representation & substrate gate ("Nuclear_DNA", Jaffe, "MOF Guard")

- **The underlying paper is REAL:** Richardson, Trifinopoulos, Williams, "The DNA of nuclear models: How AI predicts nuclear masses," arXiv:2508.08370; journal version in *Communications AI & Computing* (Nature Portfolio, 2026), doi:10.1038/s44488-026-00017-9. An interpretable NN on (Z, N) embeddings learns a double-helix representation, and its accuracy gain over symbolic models is attributable to rediscovering **Jaffe's 1969 factorisation** E_mic ≈ F_Z(Z) + F_N(N) (localized form). All of that checks out, including the 1969 date.
- **But the corpus's "methodology #9" is an HTML-layer invention:** the name **"Nuclear_DNA" appears in no source** (it is a compression of the paper's title metaphor); the paper contains no "substrate gate," no MOF anything, and no discovery-engine claims. The **"MOF Guard"** is the corpus's own name for a *proposed* gate synthesised in the PDF's Phase 5 from Kim's KAIST 16-agent MOF study (arXiv:2609.23957 — the 15/16-agents-converge-on-an-anion-deficient-framework result, which is real as reported there). Welding a nuclear-mass representation result to a materials-database hygiene gate and presenting the weld as a ninth "engine" is **LIKELY FABRICATED as a methodology**, over two real ingredients.
- The genuinely transferable content is (a) M5-style: inspect learned representations for rediscovered structure — no current pool target runs a learned model, so no S-cost application exists today; and (b) the substrate gate as *process*: verify inputs before solver time is spent — which the programme already practices (control-before-scoring; the standing artefact rule after the EA-1/EA-3 corrections).

---

## 2. Headline-number provenance table

| Claim (as presented) | Source check | Verdict |
|---|---|---|
| d_H AUROC 0.951 | arXiv:2609.37629 — radial code, p = 0.008 (main code: 0.958) | Traceable; HTML strips provenance |
| 91.5% gain recovery @ 20% escalation | arXiv:2609.37629 — p = 0.007 point of 91.9/91.5/84.9% | Traceable |
| EBBI γ = 2.5% quantile prune | arXiv:2610.13589 — verbatim | Traceable |
| 30×–1,100× shot cuts | arXiv:2610.13589 — "up to ~1100× fewer shots than random search" (d = 3); 30× is the SI1000 operating point | Traceable; baseline is random search |
| ~1 ms witness rejection | arXiv:2610.13880 (Bicycle Race), not EBBI/QDistEvol | Traceable, mis-filed |
| 38 typed DSL ops | arXiv:2611.25880 §2 — verbatim | Traceable |
| 17.1×–41.0× speedup | arXiv:2611.25880 Table 1 — *damping re-parameterisation, pre-search, at higher LER* | Traceable, misattributed by HTML |
| GraphMP 8.17% → 2.64% | arXiv:2610.41398 **v1**; v2 revises to 7.99% → 2.86% | Traceable to a superseded version |
| GraphMP 10,753 params | arXiv:2610.41398 — verbatim | Traceable |
| G₁ 5.82% / G₂ 3.91% staircase | No source | **Fabricated (HTML)** |
| "12/74 Lean gate discharges", "15 substrate rejections", a/b/c = 14 / 89.4% / 0.78, J(φ) L₀ = 0.0264 | No source | **Fabricated (HTML telemetry)** |
| H(Δ_S(q)) = W(S) log₂ q | OpenAI Fam. 379, Thm 1.1 | Traceable (finite-dim Lean; ∞-dim open) |
| 74 open / 133 conditional (Chain Theory) | The compendium's own tables only | Self-reported, unverifiable externally |
| Jaffe F_Z(Z) + F_N(N), 1969 | arXiv:2508.08370 / Nat. Commun. AI & Comput. 2026 | Traceable |

**Counts:** of the 9 engines — REAL as described: **4** (d_H, TEMPO-BP, GE-DSL with the attribution caveat, MetaBBO/NeurELA). REAL BUT DIFFERENT / composite: **4** (EBBI-weld, GraphMP, e-graph trio as presented, hull+ledger). LIKELY FABRICATED as a methodology: **1** (Nuclear_DNA & MOF Guard). Every *individual* headline number in the PDF traces to a real paper; the fabrications live in the HTML layer and in the welds between papers.

## 2b. Additional named methods in the PDF beyond the 9

Worth recording for the methods file: **DAWG+LSD-0** sparsified post-processing (A20a, arXiv:2610.35735); **PPPS** parity-push post-selection with soft slack λ (A21b, arXiv:2611.23759); **Hoyt et al.'s drift selector** S_α pairing Δ with W = min(C₀,C₁) via mid-CDFs (A21a, arXiv:2609.29018) — this is where the HTML's "S_α" in engine #1 comes from, a *third* paper welded into the triage card; **Bicycle Race** exact-distance census machinery (pynauty canonical keys + dist-m4ri, A07); **sQetch** GPU distance estimation (A09); **EVENET** cross-grid pretraining transfer (Cluster V); **ECM** positive empirical cubature for kinetic ROMs (A29); **CLEAR-DC** five-axis data-centre control spec (A32a — explicitly *unimplemented*); **PB-SAV** and symbolic optimisers (A05); SPARC-DFT screening + NIF post-shot assimilation loops. None changes the taxonomy conclusions below; DAWG/PPPS/S_α are decoder-internal and domain-bound like their siblings.

---

## 3. Domain-binding assessment

**Domain-bound as algorithms (no direct pool application):** TEMPO-BP (a BP decoder), GraphMP (a learned decoder), DAWG+LSD-0, PPPS, the EBBI *search space* (Clifford deformations), the GE-DSL *operation set* (decoder steps). None of these runs on a combinatorics problem as-is.

**Transferable as patterns, with concrete pool targets:**

| Pattern (source) | Transfers to | Concrete first deliverable + gate | Cost |
|---|---|---|---|
| **Dual-evaluator disagreement routing** (d_H; S_α) | Any path with two independent cheap evaluators. K2 (graphon-scan statistic vs entropy/step bound), K5 (ALS residual vs flattening bound), and systematically: Tier B sweeps, where EC1 already produced 11 control catches by hand | Disagreement log over the next Tier B tranche: every entry scored by evaluator + an independent bound/second implementation; disagreements escalate to the exact check; report the flag's precision against outcomes (AUROC-style, on controls first — the programme's detector-precision meta-metric, spec §2) | S |
| **EBBI allocation + quantile pruning** (arXiv:2610.13589) | The programme's own Bayesian coordination layer — this is a *refinement of existing machinery*, not a new engine: sample-the-max-std-arm allocation for evaluator budget across Tier B entries; Beta-quantile non-overlap (γ = 2.5%) as an additional park/kill test alongside the 0.05/0.25 score bands | Matched-budget a/b: next ~15 Tier B entries run under (a) incumbent queue rule vs (b) EBBI allocation+prune, same evaluator budget; deliverable = scored-events-per-ledger-row comparison (meta-metric §3 yield) + the paper's §V safeguard imported verbatim: inject uniform-random candidates when consecutive prunes fire, so the prune rule cannot silently eat a B-XZZX-shaped outlier | S |
| **Witness-first ladders** (Bicycle Race) | K3 (sunflower thresholds), K5 (rank targets), Tier B exact-table entries (Sidon, cap sets, Zarankiewicz…) | K3: re-run the unresolved f(3,3) on [10] computation witness-first (cheap disqualifying-configuration search before MILP escalation), report wall-time vs the W2-B2 capped run. K5: rank-22 probes gated by flattening/border witnesses before ALS time is spent. Gate = the existing exact evaluators; the ladder only reorders spend | S |
| **Typed-DSL transcription → hidden parameters → grammatical evolution** (Dueñez et al.) | **K4 k-server/paging first**: the incumbents (LRU/FIFO/LIFO/FWF) are already DSL-shaped; K4-P1's ad-hoc co-evolution becomes a typed-op search with the existing exact DP evaluator as gate. Second: K1 rectangle-cover heuristics | Step 1 (the paper's real lesson): transcribe LRU/FIFO/LIFO/FWF + K4-P1's evolved survivors into a typed paging DSL and expose hidden parameters (tie-breaking, eviction lookahead) — deliverable = parameter map + any free speed/quality win from re-parameterisation alone, scored on the (3,2)/(4,3) DP protocol. Step 2 (only if Step 1 pays): MAP-Elites over the DSL, gate = exact DP optimum ratios | S (Step 1); S–M (Step 2) |
| **E-graph rule synthesis** (Enumo/egg) | Pool entries whose content is *algebraic identities*: Tier B generating-function / OEIS-adjacent families and the R-track's equational candidates; also evaluator-internal simplification for K5 decomposition identities | Enumo-style candidate-identity mining on ONE Tier B family with a exact numeric/symbolic gate: enumerate terms, cvec-match candidates, verify every proposed identity exactly (rational arithmetic) before it is recorded; deliverable = verified rule set + false-candidate rate (a detector-precision reading) | S |
| **Expert-iteration distillation** (GraphMP) | K4 adversarial-sequence generation; K1 cover search — *in principle* | None at S cost: needs a trainable proposer + GPU budget. The program already defers exactly this under M3 ("GPU-gated, deferred"). Record as an M3 design note only | — (deferred) |
| **Λθ landscape state** (NeurELA) | Queue/meta layer — *in principle* | None at S cost: needs training infrastructure the programme doesn't run. The meta-metric spec's four scalar metrics already cover the decision need at this scale. Defer | — |
| **Substrate gate as process** (Kim A03 → corpus Phase 5) | Tier B evaluator *intake* | A one-page pre-intake checklist (schema sanity, canonical keys, boundary/statement check) applied at each Tier B intake batch — formalises what EC1 did ad hoc. Deliverable = checklist + first application log | S |
| **Hull pricing** (Fam. 379) | Already in programme context (K5 tensor price; K3-P5 obstruction map) | No new work; do **not** adopt as a scheduling cost — corpus's own warning | — |
| **Open-gate ledger** (Chain Theory) | Already implemented (state/gate-ledger/fidelity queue) | No new work | — |

**Bench note:** R4 (small-instance correlated-noise QEC) is the one pool-adjacent item where the QEC-native algorithms apply *literally* (EBBI-style allocation over noise-model instances; d_H-style disagreement between two decoders on R4's burst-vs-iid simulation). Worth one line in the next bench review; the bench is dormant by rule, so this is a note, not a batch item.

---

## 4. Taxonomy mapping (against M1–M6 and the methods/ slots)

Precedent applied (previous catalogue audit): GEPA/EvoSkill were classified as *components of a layer*, not new methods; LeanTrail (no primary source) was ruled not plannable. Same ruler here:

| Corpus item | Classification | Slot action proposed |
|---|---|---|
| GE-DSL grammatical evolution (Dueñez) | **M1 engine candidate** — grammar-based variation, no LLM in loop; a genuine alternative engine beside ShinkaEvolve, sharing M1's exact-evaluator gate | Add to `methods/` as "M1 engine (candidate): GE-DSL pattern" — adoption gated on the K4 Step-1 transcription paying off |
| EBBI allocation/pruning | **Component** of the Bayesian coordination layer (beliefs/queue), like GEPA was for the feedback layer | Trial as NB-1 (§5); if it wins the a/b, fold the two rules (max-std allocation; γ = 2.5% non-overlap prune + random-injection safeguard) into the coordination spec |
| d_H / S_α disagreement | **Component** — a new *detector* for the signal layer, sibling to the PEAKING/DAMPENING detectors | Add as a scored detector with control-first precision measurement (meta-metric §2 discipline) |
| Witness-first ladders | **Component** — a spend-ordering rule inside existing evaluators (the G0→G1 ladder already embodies it informally) | Formalise in NB-3 |
| GraphMP distillation | **M3 component** (expert iteration is the AlphaTensor-pattern's core loop) | Design note only; stays GPU-deferred with M3 |
| MetaBBO Λθ (NeurELA) | **Feedback-layer component candidate** | Defer; no slot until a trainable proposer exists |
| egg / Enumo / CCLemma | **Genuinely new method → propose M7: equality-saturation theory exploration** (e-graph rule/lemma mining with exact gates). Not a component of M5 (which mines tables/datasets for conjectures) nor of M2 (no proof production; CCLemma's prover is not Lean and stays outside the gate) | Create M7 slot as *candidate*, first exercise = NB-5 identity mining under exact verification |
| Family 379 hull pricing | Already programme context (K5/K3-P5) | No slot |
| Chain Theory ledger; substrate gate | Process, already implemented / to formalise at intake | No slot |
| TEMPO-BP; Nuclear_DNA paper | Domain-bound algorithm / M5 exemplar | No slot |
| Corpus's "Recursive Self-Optimization Runtime" + J(φ) anti-regression self-modification | **This is M6** (self-modifying proposer) under a new name | **Stays locked** — see §5 |

**Net taxonomy change proposed: one new slot (M7, candidate), one new M1 engine candidate, three components, two deferrals, one explicit non-adoption (the runtime).**

---

## 5. Conflicts with the programme's hard stops

1. **The workbench's centrepiece is prohibited.** The "Recursive Self-Optimization Runtime" whose default target is "Entire Discovery Engine (Self)," with self-modification gated only by J(φ) = L(φ) + 2[L(φ) − L₀]₊, *is* the M6 pattern (self-modifying proposer) that the programme keeps locked until a host path completes a full gate cycle + sandbox + explicit operator approval. The penalised objective does not change that classification — DGM/HyperAgents with a regression penalty is still M6. **Do not adopt the runtime, the twice-daily self-run, or the "Living Research Paper" auto-versioning.** (The existing loop cron is untouched by this audit, per instructions and per programme rules.)
2. **Lean escalation as a routine Tier-2 step.** The corpus's blueprint routes survivors to "Lean 4 kernel checking" as a normal pipeline stage, and the HTML shows "Lean 4 lock" as a flywheel station. In this programme Lean beyond lookups is deferred and G3 has 0% standing allocation. The e-graph card's "lock under Lean 4 nodes" is additionally a fiction about the tools (§1.7). M7 as proposed here keeps e-graph output on the *evaluator* side: identities are verified exactly in rational/symbolic arithmetic, never promoted to Lean statements.
3. **Vocabulary collision:** corpus "G₃" (GraphMP generation 3) vs programme Gate G3 (proof-grade). Any imported notes must rename the former (e.g., "factory gen-3") to protect gate-ledger semantics.
4. **No conflicts found** re: Left to Solve (the corpus never mentions it), K3 fidelity (nothing in the corpus touches statement review; NB-3 below is computation on the existing exact evaluator only and does not touch the queued draft statement), or the $0-spend cap (all proposed batches are local compute).
5. **A softer warning:** the corpus's Phase 7 "Invention III" proposes scheduling priority for problems "inside the convex hull of verified hubs" — importing hull pricing as a *queue priority* would contradict the corpus's own Cost Correspondence warning and the programme's anti-Goodhart ordering (detector precision vetoes yield). Not adopted.

---

## 6. Costed sketch — "the same round with these methods" (proposed batch NB)

Design rule: re-run the current queue's next tranche under the new *components*, matched-budget against the incumbent rules, everything S class, $0 external, no gate-ladder movement. Five batches, mirroring EC1 cadence (~one focused session each), all inside the standing 10–20% weekly allotment, piecemeal. **Nothing here is authorised by this report; it is a menu for the operator's batch-by-batch approval, same as the Week 5+ menu.**

| Batch | Content | Deliverable / gate | Cost |
|---|---|---|---|
| **NB-1 EBBI a/b** | Next ~15 Tier B entries (from entry #43 of 159 in `pool/queue-ec1.json` order): arm (a) incumbent queue rule, arm (b) EBBI max-std allocation + γ = 2.5% Beta-quantile prune + random-injection safeguard | Scored-events-per-ledger-row per arm; q grades under the enacted 0.25 grade; prune decisions logged with posteriors. Gate: existing evaluators, unchanged | S |
| **NB-2 Disagreement detector** | Same tranche (shared with NB-1): every entry gets evaluator + independent bound/second implementation; disagreements escalate to exact check | Detector-precision reading on controls first, then live precision; AUROC-style summary vs outcomes. Gate: control-before-scoring (meta-metric §2) | S |
| **NB-3 Witness-first incumbents** | K3: f(3,3) on [10] re-run, witness-first ordering vs the W2-B2 capped MILP run. K5: rank-22 probes with flattening/border witnesses before ALS | Timing + result table vs prior runs; K5 seed (Laderman, verified exact in EC1) unchanged as control. **Computation only — the K3 fidelity queue is untouched** | S |
| **NB-4 GE-DSL pilot (K4)** | Step 1 only: transcribe LRU/FIFO/LIFO/FWF + K4-P1 survivors into a typed paging DSL; expose hidden parameters; re-parameterise and re-score on the exact DP protocol ((3,2), (4,3)) | Parameter map + re-parameterisation delta table (the Dueñez Contribution-1 test: does transcription alone buy anything?). Step 2 (MAP-Elites evolution) is a *separate* later decision, only if Step 1 pays | S |
| **NB-5 M7 pilot (e-graph identity mining)** | One Tier B algebraic-identity family: Enumo-style enumeration + cvec candidate generation; every candidate identity verified exactly before recording | Verified rule set + false-candidate rate; M7 slot created as *candidate* in the design doc only if the pilot produces ≥1 verified non-trivial identity at S cost | S |

**Explicitly excluded from the round:** the self-optimization runtime and J(φ) (M6, locked); any Lean work beyond lookups; GraphMP-style distillation and Λθ training (deferred with M3/feedback layer); Chain Theory/Family 379 as scheduling inputs; all HTML telemetry values (none may be quoted as programme targets — the honest benchmarks are the papers': d_H AUROC on *decoding* tasks, EBBI vs *random search*, GE-DSL damping deltas on *decoders*).

**Expected yield, honestly stated:** like EC1, the likely yield is infrastructure + calibration, not peaks: a tested allocation rule, a precision-measured disagreement detector, one resolved-or-better-bounded K3 computation, a K4 parameter map, and a yes/no on M7. That is the same shape of return the programme has gotten from every prior round, and the corpus — for all its real content — contains nothing that changes the base rate: its strongest verified results are about *spending compute well inside a solved evaluator loop*, which is what NB-1…NB-5 import.

---

## 7. Bottom line

The corpus is worth mining, not adopting. Its PDF is a competent forensic synthesis of a real, coherent QEC-decoding literature (with one three-paper weld at its centre), and its HTML is a sales surface whose telemetry and two of whose nine engines were assembled after the fact. The flywheel should take: **EBBI's allocation/prune rules** (as a coordination-layer component, a/b-tested), **disagreement routing** (as a scored detector), **witness-first ordering** (formalised in K3/K5), the **GE-DSL transcription lesson** (pilot on K4), and **e-graph rule synthesis** (new candidate slot M7, evaluator-side only). It should decline: the self-optimizing runtime (M6 in disguise), Lean escalation, hull-priced scheduling, and every number that appears only in the HTML.
