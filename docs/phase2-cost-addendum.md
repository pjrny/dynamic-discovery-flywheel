# Phase 2 Addendum — Cost Optimisation, Signal-First Thresholds, Piecemeal Batch Plan

**Date:** 2026-12-08. **Status:** Design only. Nothing installed, built, leased, submitted, or run. This addendum amends `phase2-design.md` (§§2–4); where the two conflict, this addendum wins.
**Operator constraints applied:** (1) problem set unchanged — K1–K5 and bench R1–R5 all stay; (2) thresholds retuned toward **signal sensitivity** — detecting PEAKING / DAMPENING / ORTHOGONAL signals outranks completing proofs; (3) execution is **piecemeal** under a hard agent-usage cap (see §4). Every changed number is labelled `[PARAM]`.
**Verification method:** each pasted tool was checked against a primary source (arXiv abstract page, project repo, or programme's own site) on 2026-12-08. Vendor self-benchmarks are marked as such.

---

# 1. Tool Verification Table

| Tool (as pasted) | Real? — source checked | Claim as pasted | Claim as verified | Usable now? |
|---|---|---|---|---|
| **ProofPatch** (arXiv:2611.01357) | ✅ Yes — arXiv abstract + full text (Che, Xu, Xiang, Khan, UNC Charlotte; submitted 31 Oct 2026) | Fingerprints elaborated terms + dependencies; invalidates review only on semantic change; ~13× less re-review noise than text diffs; flags unfaithful statements at high precision; pins declarations | Matches. On 229 Mathlib revision pairs: 118 of 12,898 receipts sent back for re-review, **zero needless, zero missed**; every text-based alternative missed ≥38 or sent back ≥13× as many. Kernel probes flag unfaithful statements at precision **0.88–0.96**. Pinning held in 344 LLM-agent runs (0 changes to locked statements got through). ⚠️ **Omitted from the paste: probe recall is only ~5–8%** — the probes rarely fire, so ProofPatch *preserves* reviews and *occasionally* catches a bad statement; it is not a fidelity detector | **Concept + design pattern now**; research prototype (preprint) — public code availability not confirmed from the paper. Adopt the receipt/fingerprint pattern in our own state files; do not plan on the binary |
| **Comparator** | ✅ Yes — leanprover/comparator (Lean FRO), Reservoir listing | Matches submission against trusted Lean statement, lists axioms, rechecks export, flags mismatches/gaps | Matches, and stronger than pasted: builds trusted Challenge + untrusted Solution in a sandbox (landrun), checks the solution proves *exactly* the challenge statements, enforces the permitted-axiom list, replays through the Lean kernel and optionally **nanoda**. **Merged into Lean core as `lake comparator` / `lake check` in v4.35.0** | ✅ **Yes, now** — the certification gate. Linux + Landlock required |
| **LeanTrail** | ⚠️ **Partially verified** — appears in the Turing Post "18 Tools and Papers" overview and one secondary write-up ("traces a paper's claims to their formal declarations and dependencies"); **no primary repo or paper found** in this check | Model compares paper claims with Lean statements; dependency check flags proof gaps / mistranslations | Consistent across the two secondary sources, but no primary source located — treat the capability description as **unverified** | ❌ Not plannable. Do not design a dependency on it; revisit if a primary source surfaces |
| **MathEye** ("From Sorry to QED") | ✅ Yes — arXiv:2611.22103 (Chen et al.; 17 Nov 2026) | Isolates remaining missing steps so experts touch only residual gaps | Matches and is quantified: angelic execution replaces failing fragments with placeholders; MaxSAT over a proof-dependence graph selects a minimal set of essential obligations for the human. On 30 benchmarks: **93.3% solved, 55% fewer user interactions** vs querying every residual goal | **Concept now**; research prototype, code availability unconfirmed. Its obligation-selection idea is adoptable as a rubric pattern for human-review batching |
| **HumanLean** | ✅ Yes — ETH Zurich (Vechev group); Wired, 4 Dec 2026 | Produces more readable/faithful artifacts so experts only touch residual gaps | Real but narrower than pasted: a multi-agent audit/annotate/reconstruct pipeline that flags inconsistencies for human review and annotates proofs with assumptions + citations. Tested on **9 papers**, no mismatches found by human reviewers. It is a research system demonstrated in Dec 2026 press coverage — **no public tool release found** | ❌ Not yet. Watch item only |
| **"Beyond Compilation"** (arXiv:2606.31002) | ✅ Yes — arXiv (Zhang et al.; v1 30 Jun 2026, v4 15 Oct 2026) | Quantifies compile-vs-faithful gap; calibrated LLM-judge protocols usable as first-pass filter | Matches. Compile−faithfulness gap across 8 systems: **1.3–29.5 percentage points** (version-dependent statement set, 227–400 statements); most of the gap is genuine translation error. Dual-judge criterion (compile + two cross-family LLM judges at ≥9/10) agrees with human majority **~90%** (89.7% v2 audit; 91.5% v4) and is *conservative* — rarely accepts unfaithful output, sometimes rejects faithful output. Code and data released per the paper | ✅ **Yes, as a protocol** — this is the pre-filter design for §2.1 below |
| **google-deepmind/formal-conjectures** | ✅ Yes — GitHub repo + arXiv:2605.13171 | Formalized statements of open conjectures; highlights missing Mathlib infrastructure; clean benchmark | Repo real and active (Apache-2.0). Benchmark paper: **7,559 statements, incl. 1,642 open research conjectures**, 2,923 solved, 2,994 supporting. "Highlights missing infrastructure" is **soft** — the repo catalogues statements and carries a `FormalConjecturesForMathlib` staging area; it is a gap *map*, not a gap *analysis*. Repo itself warns formalisation inaccuracies occur | ✅ **Yes, now** — G0 gap probe source (§2.2) |
| **DeepMind Formal Papers / PaperLib + "Formalization Notes"** | ✅ Yes — github.com/google-deepmind/formal-papers (created 4 Dec 2026) + independent count (i10X, 5 Dec 2026) | ~28k AI formalizations + 85k-file library; notes list gaps, counterexamples, hard translation points | Substantially matches: **27,939 papers** counted 5 Dec 2026 (⚠️ count is volatile — 25,051 later the same day after unexplained removals); PaperLib = **85,809 Lean files**; megatheorems (statement-as-axiom with dependency tracking in `formalization.yaml`) confirmed; per-paper README notes do document translation discrepancies — the paste's "Formalization Notes" is a fair paraphrase, not a verbatim feature name. README's own warning: **"expect mistakes"** — all content is AI-generated and uncurated | ✅ **Yes, as starting material + gap taxonomy** — never as trusted statements; everything drawn from it still passes the fidelity gate |
| **Mathlib Initiative — Formal Frontier** | ✅ Yes — mathlib-initiative.org/formal-frontier + roadmap | Standards + open tooling for responsible autoformalization aimed at filling Mathlib gaps | Programme real (Mathlib Initiative / Renaissance Philanthropy, XTX-funded). ⚠️ **The specification was announced (May 2026) but not yet released as of late Nov 2026**; Phase 1 (incl. 20 autoformalized textbooks) is due end of Dec 2026. It does maintain the `formalization.yaml` standard and tools (`aftk`, `tend`) | **Partially** — adopt `formalization.yaml` now; the faithfulness standard itself is still in progress |
| **Leaner** (uncharted-intelligence/leaner) | ✅ Yes — GitHub repo (Apache-2.0, created 1 Dec 2026, v0.7.0) + vendor blog (Uncharted Intelligence) | Shared Mathlib import + 125 optimizations; 10k Mathlib proofs in ~4 s vs ~417 s stock (~100×) | Headline confirmed **as a vendor benchmark**: 10,000 proofs, stock 416.88 s → Leaner 3.98 s = **104.8× full-batch wall time**; 125 optimizations confirmed. ⚠️ Two caveats the paste omits: (1) with imports pre-loaded in *both* engines, the median per-proof speedup is only **~2.1×** — the 100× is mostly "don't reload Mathlib per proof" + parallelism; (2) Leaner checks with a **modified kernel** (it ships `--export-delta` to re-verify accepted terms with stock Lean). Repo is days old (8 stars at check time) | ✅ **Yes, for batch re-validation** — with a stock-kernel/Comparator pass retained for anything certified (§2.3) |
| **danromik/lean-optimizations ("leanopt")** | ✅ Yes — GitHub repo + paper (Romik, *Optimizing the Lean and Mathlib toolchain*, 9 Sep 2026) | Mathlib import ~10 s / 5.7 GB → ~2.3 s / 1.4 GB; full builds roughly halve; byte-identical results | Matches exactly: warm `import Mathlib` 10.2 s · 5.7 GB → **2.3 s · 1.4 GB**, byte-identical output; 1,387-file full build 47.7 → 23.0 min. ⚠️ Adoption cost: it is a **fork of Lean v4.33.1** — using it means building Lean from source (~25 min on an M2 Pro) and pinning to that version | ✅ **Yes** — one-time setup cost, then a permanent ~2× on builds/imports |
| **lean4lean** | ✅ Yes — Lean reference manual (External Kernels) + Kernel Arena | Independent checker for cheap extra assurance | Confirmed: Mario Carneiro's kernel re-implementation *in Lean*, partly formally verified against a formalisation of Lean's type theory; runs 20–50% slower than the C++ kernel; has checked all of Mathlib; historically **found a real soundness bug in the Lean kernel** | ✅ Yes |
| **nanoda** | ✅ Yes — Lean reference manual + Arena | Independent Rust kernel checker | Confirmed: independent Rust implementation (<5,000 lines), reads lean4export NDJSON, Comparator runs it by default. ⚠️ Version discipline matters: an *outdated* nanoda copy missed a Jul 2026 kernel exploit that current versions reject | ✅ Yes — pin current version |
| **Lean Kernel Arena** | ✅ Yes — Lean FRO (opened Apr 2026); bitfilter.org survey | Side-by-side checker testbed | Confirmed: public accept/reject test suite, **35 checkers listed**; official kernel checks all of Mathlib in ~32 min, fastest independents ~70–80 s. ⚠️ The paste's "amortised kernel checks in the microseconds-per-declaration range once warm" was **not verified** in any source checked — do not quote it | ✅ Yes (as a reference, not a runtime dependency) |
| **PrimeGapsLib** (pasted in passing) | ✅ Yes — AxiomMath/PrimeGapsLib (Apache-2.0, Aug 2026) | Exemplar formalization repo using formalization.yaml | Confirmed, incl. a self-contained Comparator challenge and `formalization.yaml`. Useful as a *structural template* for our own repo layout; not itself a cost tool | ✅ Yes (as a template) |
| **formalization.yaml schema** (pasted in passing) | ✅ Yes — used by Formal Papers, PrimeGapsLib, Palomar registry; standard maintained under Formal Frontier | Indexed/taxonomy layer for formalized-vs-missing tracking | Confirmed as the emerging community metadata standard | ✅ Yes — adopt for our state files |

**Verification bottom line:** the paste was unusually accurate — 13 of 15 entries confirmed against primary sources with claims intact. The corrections that matter for planning: ProofPatch's flagging **recall is 5–8%** (it preserves reviews; it does not find most bad statements), LeanTrail has **no primary source**, HumanLean and Formal Frontier's spec are **announced research, not released tools**, and Leaner's 100× is a **batch wall-time** figure (~2.1× per proof warm).

---

# 2. Revised Cost Model — the Three Cliffs Repriced

Old baseline (phase2-design §3.3): one full gate cycle ≈ **$3,500–$13,000 and 30–80 human-hours**.

## 2.1 Cliff 1 — Statement-fidelity review (was: the scarcest resource; gates all of K3 and every G3)

**Stack applied:** Beyond Compilation dual-judge pre-filter → ProofPatch receipts → human review of the residue only.

| Mechanism | What it actually saves | Evidence |
|---|---|---|
| Dual-judge pre-filter (Beyond Compilation protocol) | Statements both judges accept at ≥9/10 skip full human review; humans see judge *disagreements*, judge *rejections*, and a ~10% calibration sample `[PARAM]` of accepted statements | Criterion agrees with human majority ~90% and errs conservative (false rejections, not false acceptances) — measured on graduate-level statements |
| ProofPatch receipts | A review, once done, **survives revision**: only semantically changed statements return to the queue (~0.9% of receipts per Mathlib revision pair, vs ≥13× that under text diffs). Kills the re-review treadmill across cycles | Measured on 229 Mathlib revision pairs — but with *synthetic* receipts; real-review invalidation rates are an extrapolation |
| Statement pinning (ProofPatch locks / LTS `type_of%` discipline) | Agents cannot silently weaken a reviewed statement — removes a whole class of wasted downstream review | 0/344 agent runs bypassed a lock |

**Honest limits:** none of this compresses the **first-pass** review of a genuinely new statement (K3-P1 stays a human-led M). The judge protocol was calibrated on graduate-level textbook statements, not research-frontier conjectures — expect worse agreement on K1–K5 statements until locally recalibrated. ProofPatch's 5–8% probe recall means its flagging contributes almost nothing; the saving is durability, not detection.

**Repriced:** fidelity-review human time per cycle **−40–55%** `[PARAM estimate]` — real for re-review and triage, speculative for first-pass frontier statements.

## 2.2 Cliff 2 — Mathlib gaps (was: an M2 path can fall into an XL formalisation block)

**Stack applied:** formal-conjectures (statement + gap map) → PaperLib (starting material + megatheorem dependency data) → Formal Frontier artifacts as they land.

| Mechanism | What it actually saves |
|---|---|
| G0 gap probe against formal-conjectures + PaperLib coverage | The cliff is no longer *discovered* at G1 prices: before any M2 path is funded, we know which background theory exists, which exists only as PaperLib material (usable, uncurated), and which is a true gap. Converts surprise XL blocks into priced, scheduled work — or into a park decision |
| PaperLib starting material | Background definitions/theorems that would otherwise be formalised from scratch may already exist in the 85,809-file library. ⚠️ AI-generated and explicitly "expect mistakes": reuse saves *drafting* time, not *review* time |
| `formalization.yaml` tracking | Gap state per path is recorded in the community schema, so gap knowledge compounds across cycles instead of being rediscovered |

**Honest limits:** the gap itself does not shrink — if graphon machinery is missing, someone still formalises it. The saving is in **avoidance and scheduling** (fewer expeditions into unknown gaps, better G0 kill/park decisions), estimated **−10–25%** `[PARAM estimate]` on M2-path expected cost, mostly by truncating the bad tail. Formal Frontier's 20 textbooks (due end Dec 2026) may improve this further; not counted.

**Repriced:** M2-path G0 probes drop a cost class (M → S) because they become lookups, not explorations; the XL tail risk remains but is now *visible at G0*.

## 2.3 Cliff 3 — Re-validation, incl. M6 (was: every adopted self-modification costs an L-class re-validation)

**Stack applied:** Leaner (batch checking) → leanopt fork (build/import speed) → Comparator + nanoda (certification only).

| Mechanism | What it actually saves |
|---|---|
| Leaner batch mode | Batch re-validation wall time ÷ ~100 (vendor figure; ÷ ~2 per proof warm). A full artefact re-check goes from a scheduling event to a background step. Also ships a `--strict` mode enforcing exactly our axiom/sorry policy, and `serve`/`tactics` modes suited to gate-runner integration |
| leanopt fork | ~2× on full builds, ~4.4× on import time, ~4× less memory — byte-identical output, so no trust cost. One-time ~25-min source build `[PARAM: setup]` |
| Comparator + nanoda | Certification stays on the **stock** kernel + independent Rust kernel. This is deliberately *not* optimised away: Leaner's modified kernel is a throughput tool, never the trust anchor |

**Honest limits:** re-validation was never the dominant *dollar* line (evaluator runs were already class S); what collapses is **wall-clock and iteration latency**, which is what throttles M6 cycles and signal-detection passes. M6 re-validation drops **L → M** `[PARAM]` in elapsed terms; the benchmark-re-run itself (does the modified proposer still perform?) is unchanged — only its checking overhead shrinks.

## 2.4 New per-cycle estimate

| Stage | Old (cash) | New (cash) `[PARAM]` | Old (human) | New (human) `[PARAM]` |
|---|---|---|---|---|
| G0 sweep (24 paths) | $300–$900 | $250–$800 | 10–20 h | 6–12 h |
| G1 (survivors) | $3,000–$12,000 | $2,400–$9,200 | 20–60 h | 12–35 h |
| **Full cycle** | **≈ $3,500–$13,000** | **≈ $2,700–$10,000** | **≈ 30–80 h** | **≈ 18–47 h** |

**Plain statement of what's real:** the human-hour saving (~40%) is the real prize and it comes almost entirely from §2.1 (judge triage + review durability). The cash saving (~20–25%) is modest because cash was never dominated by checking. The §2.3 speedup is real but buys *latency*, not dollars. The §2.2 saving is the most speculative of the three — it is a tail-risk reduction, and if PaperLib material proves too error-dense to reuse, it tends toward zero. **First-pass expert judgment does not compress under any tool verified here.** Anyone quoting a larger saving is selling something.

---

# 3. Retuned Thresholds & Budget Allocation — Signal-First

Design principle for every change below: a gate cycle's primary product is **directional information** (which way is this problem's frontier moving, where is the anomaly, where is the dead end). Artefacts are the second product. Proofs are a distant third and are funded only when a signal demands it.

## 3.1 Threshold changes (old → new)

| Parameter | Old (phase2-design) | New `[PARAM]` | Rationale |
|---|---|---|---|
| Signal tiers | Single tier: a signal is a signal | **Two tiers: SIGNAL-FLAG** (low bar, triggers a cheap look) vs **CONFIRMED SIGNAL** (old bar, triggers spend) | Cheap flags are nearly free to raise and expensive to miss; spend decisions keep the strict bar |
| PEAKING flag threshold (K2-type ε) | ε = 10⁻³ (single tier) | FLAG at **ε = 10⁻²**; CONFIRMED stays **10⁻³** | A non-trivial object within 1% of a bound is worth a probe cycle even if it never confirms |
| PEAKING promotion | Any PEAKING → immediate G2 + portfolio freeze | **CONFIRMED** PEAKING → as before. **FLAG** → one micro-probe (S class, from peak reserve) before any freeze | Keeps the override's teeth while stopping 10×-looser flags from freezing the portfolio weekly |
| ORTHOGONAL trigger (a) | ≥30% of top-decile artefacts share an unselected property | **≥20%** `[PARAM]`, minimum 5 artefacts `[PARAM]` | Orthogonal directions are the operator's stated highest-value output; the detector was tuned too conservatively to ever fire at G0/G1 sample sizes |
| DAMPENING trigger (a) | Score falls ≥ 0.15 below prior in one cycle | Score falls **≥ 0.10** `[PARAM]` | Dampening is also a prized signal (it redirects the whole portfolio); detect it a cycle earlier. Triggers (b)/(c) unchanged |
| Direction review (ORTHOGONAL) | Human, ≤ 2 h | Human, ≤ 2 h, **scheduled within the same batch week** `[PARAM]` | A direction reading decays in value if the portfolio has already moved on |
| Promote threshold (full G2) | score ≥ 0.45 | **0.45 — unchanged** for full sustained spend | The strict bar protects the scarcest resource (sustained cycles) |
| **New: signal-probe threshold** | — | score ≥ **0.30** `[PARAM]` *or* any SIGNAL-FLAG → eligible for an S-class micro-probe whose only job is to sharpen the signal reading | Creates a cheap middle rung between "continue" and "promote" that exists purely for signal resolution |
| Park band | 0.08 ≤ score < 0.20 | **0.05 ≤ score < 0.25** `[PARAM]` | Parked paths cost ~zero and their stored artefacts keep feeding the ORTHOGONAL detector; a wider park band keeps more signal surface alive |
| Kill threshold | score < 0.08 (post-G1) | score < **0.05** `[PARAM]` (post-G1); fidelity-failure kill unchanged (immediate, any score) | With park widened, kill is reserved for paths that are both unpromising *and* signal-silent for two consecutive cycles `[PARAM]` |
| Peak reserve | 15% of cycle budget | **30%** `[PARAM]` | The reserve is now the portfolio's main weapon: it funds FLAG micro-probes, CONFIRMED-peak investigations, and direction reviews |
| Gate evidence weights w | G0=2, G1=5, G2=12, G3=30 | Add **micro-probe w=1** `[PARAM]`; others unchanged | Lets many cheap signal readings accumulate into belief movement without any single one dominating |
| q-rubric | q=0.5 requires the expected deliverable | **A clean signal reading (either direction) with no artefact scores q = 0.5** `[PARAM]`; artefact + signal = 0.8; artefact + confirmed anomaly = 1.0 | Formalises "signal is a deliverable" in the scoring itself, so the belief updater stops punishing paths that did exactly what the portfolio asked |

## 3.2 Per-gate budget shares (old → new)

| Gate | Old share (implied by §3.3/§4) | New share `[PARAM]` | Note |
|---|---|---|---|
| G0 signal sweep (all 24 paths) | ~10% | **30%** | Breadth first: every path gets its cheap check before any path gets a deep one |
| Micro-probes (signal resolution) | — (did not exist) | **10%** | Drawn against paths, accounted separately so signal spend is visible |
| G1 first real attempt | ~50% | **25%** | Fewer, better-chosen G1s — entry now also requires either a G0 artefact *or* a G0 signal worth resolving |
| G2 sustained attempt | ~25% | **5%** | Only CONFIRMED-PEAKING paths and score ≥ 0.45 paths; expected to be near-dormant in early cycles |
| G3 proof-grade | ~15% | **0% standing allocation** | Deferred harder: G3 is funded *only* by transfer from peak reserve upon a CONFIRMED PEAKING signal whose investigation produces a complete informal argument. No signal, no G3 |
| Peak reserve | 15% | **30%** | See §3.1 |

Shares sum to 100%. The centre of gravity moves from G1/G2 (attempts) to G0 + reserve (detection + response).

## 3.3 What does *not* change

- The human fidelity gate: still mandatory, still twice (before G3 and before any external submission), still never automated. The §2.1 stack reduces its *volume*; it does not touch its *authority*.
- Pre-registered q-rubrics before any run; no unscored cycle updates beliefs.
- M6 unlock rule (host path must complete a full gate cycle first) and the L-class validation requirement per adopted self-modification (now L→M elapsed via §2.3, requirement itself unchanged).
- Bench promotion mapping (phase2-design §2.5) — but note a parked (not killed) main no longer blocks its reserve from receiving a G0 signal check if the reserve's own G0 is S-class `[PARAM]`.

---

# 4. Piecemeal Batch Plan — First Week Under the Usage Cap

## 4.1 The binding constraint

- Execution runs under a **weekly agent-usage budget** that resets weekly; agent-usage share, not cash, is the binding constraint. (The original run's personal plan details are omitted from this export.)
- This project's cap: **at most 10–20% of the total weekly allotment** `[PARAM: plan at 15%]`. Dollar costs for external compute stay as in §2.4 — cash is not the binding constraint; **agent-usage share is the primary budget**.
- Batch sizing is therefore denominated in **approximate share of the weekly allotment**. One batch ≈ one focused agent working session. Shares are planning approximations `[PARAM]` — the allotment meter is not visible to this design, so batches are deliberately sized small with slack; if any batch overruns its estimate, the *next* batch slips, never the cap.
- **Breadth-first rule (operator instruction):** quick checks run across the whole realm — all five problems get signal-generating checks before any problem gets a second, deeper one.

## 4.2 The batches (Week 1: Dec 8–14)

| Batch | Contents | Problems touched | ≈ Share `[PARAM]` | Signal it produces |
|---|---|---|---|---|
| **B1 — Setup + cheapest mining** | Pre-register q-rubrics and signal thresholds (§3.1 values) for all 24 paths; stand up state files (`beliefs.toml`, ledgers) in draft form. Run the two cheapest M5 sweeps: **K5-P3** rank-table anomaly scan (rank/border-rank gaps, lower-bound disagreements → target shortlist) and **K1-P1 seed** (assemble rank-vs-protocol-cost pairs for small Boolean matrices from published tables) | K5, K1 (+ all, via rubrics) | ~3% | First ORTHOGONAL candidates (rank anomalies); K1 frontier dataset exists |
| **B2 — Evaluator smoke tests** | Finite-harness G0 checks, smallest cases only: **K4-P1** evaluator vs exhaustive DP optimum on tiny metric spaces (does the harness reproduce known ratios?); **K3-P2** true sunflower thresholds at the smallest (r, k); **K2-P2** step-graphon density evaluator sanity check on a *proved* H (calibration before hunting on unproved H) | K4, K3, K2 | ~3% | Harness trust established or DAMPENING on the harness itself (a portfolio-level signal — better in B2 than at G1) |
| **B3 — Statement & gap probes** | **K3-P1 draft statement** of the quantitative remainder + run it through the Beyond Compilation dual-judge pre-filter (judges only; human calibration sample deferred — see §4.3); **K1-P2** LLM scoping of weakest open special cases, literature-filtered; **gap probes** for K2-P3 / K1-P4 / K4-P4 against formal-conjectures + PaperLib coverage (lookups only, no formalisation) | K3, K1, K2, K4 | ~3% | K3 statement gets a judge reading (flag or pass); three M2 paths get priced gap maps — the XL cliff becomes visible at S cost |
| **B4 — First signal compilation** | Run the signal detectors over everything B1–B3 produced: score updates (micro-probe weight), DAMPENING/PEAKING-FLAG/ORTHOGONAL scan across **all five problems**, first `beliefs.toml` generated from real (if small) evidence; draft the direction-review memo for any ORTHOGONAL flag | All five | ~3% | **The week's deliverable:** a portfolio signal map — every problem has at least one reading |
| **B5 — Contingent micro-probes** | *Only if* B1–B4 raised a SIGNAL-FLAG: one S-class micro-probe per flag (max 3 `[PARAM]`), aimed purely at sharpening the reading toward CONFIRMED or dismissed. *If no flag:* **K5-P1 smoke test** — evolutionary harness attempts to *reproduce one known* small tensor rank (calibration, not discovery) | Flag-dependent (default K5) | ~3% | Flags resolved or sharpened; or K5 search calibration (the precondition for trusting any future K5 PEAKING reading) |
| **Week total** | | | **≈15%** `[PARAM]` (within the 10–20% cap) | |

Sequencing logic: B1 buys information about *where anomalies live* for almost nothing; B2 makes sure the instruments aren't lying before any reading is trusted; B3 attacks the two scarcest-resource risks (statement fidelity, Mathlib gaps) at lookup prices; B4 converts the week's activity into belief movement; B5 exists so a peak found on Tuesday is probed the same week, not next cycle.

## 4.3 Explicitly deferred — NOT run this week

| Deferred item | Why / when it unlocks |
|---|---|
| All G1 full attempts (any path) | Week 2+, funded from the G1 share, entry per §3.2 (G0 artefact or resolvable signal required) |
| All Lean formalisation work (K1-P4, K2-P3, K3-P4, K4-P4 beyond B3's gap *lookups*) | The M2 legs are the human-hour cliff; they start only with gap maps in hand and reviewer time scheduled |
| Human fidelity review beyond judge pre-filtering (incl. the K3-P1 calibration sample and any sign-off) | Reviewer hours are scheduled deliberately, not consumed by a batch plan; B3 produces the *queue*, a human works it separately |
| M6 paths (all five) and any self-modification cycle | Unlock rule (host path needs a full gate cycle) cannot be met in Week 1 by construction |
| G2 and G3 in their entirety | G3 has a 0% standing allocation (§3.2); G2 requires CONFIRMED PEAKING or score ≥ 0.45, neither reachable on Week-1 evidence weights |
| Tensor search at scale (K5-P2 RL run; any K5 target beyond the B5 calibration) | GPU-class spend; waits for K5-P1 calibration + K5-P3 shortlist |
| Any Left to Solve interaction (lease, statement submission, PR) | Still read-only per phase2-design §7 item 7 — a separate operator decision, untouched by this addendum |
| Repo creation and Rust organizer build | Phase 3 items; Week 1 state lives in draft files only |
| Bench (R1–R5) path work | Reserves receive no cycles until a kill/promotion trigger fires (§3.3 exception: an S-class G0 signal check for a reserve is permitted if its main parks — none expected in Week 1) |

## 4.4 Week 2 sketch (for orientation only — not authorised by this addendum)

If Week 1 ends with the signal map in hand, Week 2's ~15% `[PARAM]` naturally goes to: the top 3–4 G1 entries the signals selected, the human fidelity queue from B3 (if reviewer time exists), and one M2 G0→G1 step on whichever of K2-P3/K1-P4 has the smallest verified gap. If Week 1 produced a CONFIRMED PEAKING, Week 2 is *that* — the reserve rule outranks this sketch.

---

# 5. Summary of Changes vs phase2-design.md

1. **Costs:** full cycle $3,500–$13,000 / 30–80 h → **≈$2,700–$10,000 / 18–47 h** `[PARAM]`, driven by judge-triaged, ProofPatch-durable fidelity review (−40–55% review hours); Mathlib-gap savings are tail-risk reduction (−10–25%, most speculative); re-validation speedup is real but buys latency, not dollars.
2. **Thresholds:** two-tier signals (FLAG at ε=10⁻² `[PARAM]`, CONFIRMED at 10⁻³); ORTHOGONAL at 20% `[PARAM]`; DAMPENING at 0.10 `[PARAM]`; signal-probe rung at score 0.30 `[PARAM]`; park band widened to 0.05–0.25 `[PARAM]`; kill at <0.05 `[PARAM]`; peak reserve 15% → **30%** `[PARAM]`; signal-only cycles score q=0.5 `[PARAM]`.
3. **Budget centre of gravity:** G0 sweep 10% → 30%, G1 ~50% → 25%, G2 ~25% → 5%, G3 → **0% standing** (peak-reserve-funded only).
4. **Execution:** five batches ≈3% of weekly allotment each (≈15% total `[PARAM]`, inside the 10–20% cap), breadth-first across all five problems, with an explicit deferred list (§4.3). Problem set unchanged; human fidelity gate's authority unchanged.

*End of addendum. Analysis and design only — nothing installed, built, leased, submitted, or run.*
