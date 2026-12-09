# Unsolved Problems for Six Application Sectors — Sector Map, Left to Solve Cross-Check, and a Five-Problem Cluster

**Date:** 2026-12-08. Left to Solve catalogue observations made live 2026-12-08 ≈20:01 UTC (14:01 CST); its counters move hourly and are date-stamped wherever used.
**Scope:** Research only. Nothing was submitted, leased, posted, or PR'd anywhere. Left to Solve was inspected read-only (homepage + the open-math-agents repo README + independent trackers).
**Framework (given, applied not re-derived):** generativity ranking of discovery methods; branch-opening potential tracks the exactness of the gate/verifier; branches spawn when failure at a hard gate forces reusable machinery (Fermat→ideals); statement fidelity is the binding constraint in Lean-gated systems.
**Scoring note (per the brief):** leap/outlier potential is weighted **above** probability of solving. Both are reported; where they diverge, the divergence is the point.

**Verification discipline:** every factual claim carries a source. Items marked **UNVERIFIED** are inference, absence-of-evidence, or single-source/self-reported. Two structural findings up front:

1. **The sector-native problems are mostly NOT in Left to Solve.** The catalogue is sourced from pure-math collections (DeepMind formal-conjectures, Erdős, OEIS, MathOverflow, Wikipedia lists); the load-bearing problems for sectors A, B, D, Storytelling, E, F are mostly applied/formalization-resistant (crypto constructions, mechanism design, cognitive science, physics programmes). Only the catalogue-native formal problems in §1.7 are actually leasable today. This gap is itself a result: the catalogue's centre of mass is not where the sector programme's problems are.
2. **Left to Solve's own numbers are internally inconsistent** — across its homepage sections on the same load, and across secondary snapshots. All counts below are flagged accordingly.

---

# Deliverable 1 — Sector → Problem Map

## Sector A — Identification

### A1. The adaptive detection frontier for synthetic media (beyond the Sadasivan bound)
- **Statement.** Sadasivan et al. proved a ceiling, not a frontier: best-possible detector AUROC ≤ ½ + TV(M,H) − TV(M,H)²/2, → ½ as total variation TV → 0 (https://aidetectorindex.com/studies/sadasivan-2023-reliably-detected/). **Open:** (a) minimax detection error / sample complexity when the generator *adaptively* minimises TV against the detector (a game, not two fixed distributions), for image/video/audio — the theorem is text-only; (b) any efficient estimator of TV(M,H) itself, which the authors call "a challenging problem," so the bound cannot currently be evaluated on a real claim.
- **Where it lives.** Sadasivan et al., "Can AI-Generated Text be Reliably Detected?", arXiv:2303.11156 (v4, Jan 2025), via the index page above. No open-problem list maintains the adaptive version.
- **Why load-bearing.** Layered verification of high-stakes claims needs to know *when detection is information-theoretically dead*, so effort routes to provenance/watermarking instead. Today that routing decision is empirical and routinely over-claimed. A tight adaptive bound + a TV estimator is the exact gate that routes a claim to "detect / demand provenance / unverifiable."
- **Machinery forced.** Minimax hypothesis testing under adaptive adversaries; high-dimensional distribution-distance estimation; game-theoretic Neyman–Pearson theory — reusable across biometrics, fraud, anomaly detection.
- **Gate.** Mixed: the non-adaptive bound is an exact theorem; its inputs are unmeasurable in practice, so deployed detection is purely empirical. No Lean formalisation found (**UNVERIFIED** absence).
- **Leap vs step: LEAP.** Converts an empirical arms race into a decidable routing rule for the whole sector.

### A2. Watermarking / provenance under the *semantic* (regeneration) channel
- **Statement.** Two neighbouring results are closed, which defines the open remainder exactly: strong watermarking is impossible given a quality oracle + mixing perturbation oracle (Zhang et al., "Watermarks in the Sand", ICML 2024 — https://proceedings.mlr.press/v235/zhang24o.html); robustness to *independent symbol corruption* has a sharp threshold 1−1/q with matching constructions (Francati et al., arXiv:2509.10577 — https://arxiv.org/html/2509.10577v2), whose authors note PRC watermarks are "robust only to independent changes" and progress needs "semantic or structural features." **Open:** possibility/impossibility for semantic-preserving regeneration (paraphrase, re-render, crop-resize, re-encode, screenshot), incl. publicly verifiable multi-bit watermarks and provenance surviving without trusted capture hardware. Stakes verified empirically: in an Oct 2026 reproducible study every pixel/container rewrite removed the embedded C2PA manifest (124/124) — https://easybyte.es/lab/studies/s3/paper.pdf (**single-study, UNVERIFIED independently**).
- **Where it lives.** No single maintainer — distributed across the two papers above and the C2PA ecosystem (**UNVERIFIED** as a catalogued problem anywhere).
- **Why load-bearing.** This is Sector A's provenance layer. If semantic-channel robustness is impossible, layered verification must be redesigned around capture-time signing + trusted hardware; if possible, it is the cheapest universal layer. Either answer terminates a large amount of current engineering spend in one direction.
- **Machinery forced.** A formal "semantic channel" model (the missing object itself); pseudorandom codes robust to content-aware edits; content-intrinsic binding with cryptographic soundness.
- **Gate.** Exact only inside the two solved sub-models. For the real channel there is no agreed formal model — the gate does not exist yet, which is the finding.
- **Leap vs step: LEAP.** The bottleneck is inventing the channel model, not improving a constant.

### A3. A formal sybil / proof-of-personhood tradeoff theorem
- **Statement.** Douceur (2002) showed informally that without a logically centralised identity authority, sybil attacks cannot be ruled out except under extreme assumptions (summarised at https://www.tokenomics.net/glossary/sybil-resistance/). **Open:** a quantitative lower bound of the form: any permissionless personhood scheme with uniqueness error ≤ ε forces per-user disclosure ≥ f(ε) or exclusion ≥ g(ε), under an explicit adversary/resource model — a CAP-style impossibility triangle, proved or refuted. The currently circulating "impossibility triangle" version is explicitly "empirical + normative, analogy only, carrying no theorem authority" by its own authors (https://civic-proof.mashbean.net/argmaps/2026-05-05-sybil-resistance-cost-benefit/).
- **Where it lives.** Douceur, "The Sybil Attack", IPTPS 2002. No catalogue maintains the formal version (**UNVERIFIED** absence).
- **Why load-bearing.** Personhood is the root credential Sector A layers on. Every deployed scheme trades uniqueness/privacy/inclusion by intuition; a lower bound tells builders which corner they are *forced* to sacrifice and kills claims of achieving all three.
- **Machinery forced.** Resource-based identity lower bounds; a joint formal model of cryptographic uniqueness, information-theoretic disclosure, and population coverage — reusable for voting, airdrops, anonymous credentials.
- **Gate.** None: no exact verifier, no agreed formal model. Purely conceptual today.
- **Leap vs step: LEAP, highest formalisation risk in the set.** The normative premises (what counts as "inclusion") may resist formalisation entirely.

## Sector B — Protection

### B1. Are structured lattices as hard as general lattices? (Ideal/Module-SVP gap; classical/tight LWE reductions)
- **Statement.** Plain LWE has Regev's worst-case→average-case reduction, but it is quantum — "a main open question is whether this reduction can be made classical" (https://www.alphaxiv.org/audio/2401.03703v1). Ring-LWE reduces only to worst-case problems on *ideal* lattices, "a strict subclass," and "are ideal lattice problems genuinely easier than general lattice problems?" has "never been resolved" (https://www.afterrsa.com/signals/ring-vs-module/). Module-LWE (ML-KEM) interpolates (Langlois–Stehlé), but no result equates module/ideal hardness with general-lattice hardness at deployed approximation factors.
- **Where it lives.** Regev 2005/JACM; Lyubashevsky–Peikert–Regev, Eurocrypt 2010; NIST FIPS 203 rests ML-KEM on Module-LWE.
- **Why load-bearing.** This is *the* assumption under the post-quantum migration — the substrate Sector B's owner-rights/identity infrastructure will run on. If ideal/module structure is exploitable, failure is silent and total; the reductions' looseness means deployed parameters are set by best-known attacks, not theorems.
- **Machinery forced.** Structured-lattice algorithms or hardness equivalences; classical worst-case→average-case reductions; tight concrete security estimation. Any of these rewrites all of lattice cryptography.
- **Gate.** Exact statements and proved reductions exist; hardness itself is an assumption with no verifier. A Nov 2026 report claims an Anthropic artifact formalised SVP/SIS/LWE reductions in Lean 4 (**secondary-source, UNVERIFIED** — https://www.tigertrust.io/blog/pq-is-still-safe-after-anthropic-formalization).
- **Leap vs step: LEAP.** Resolution in either direction changes the security basis of deployed standards.

### B2. Public-key quantum money / quantum lightning from a standard assumption (LWE alone) ★ sharpest gate in either sector
- **Statement (catalogue form).** "Construct a public-key quantum money scheme (efficiently verifiable by anyone, unforgeable by any polynomial-time quantum adversary) whose security reduces to a standard, well-studied post-quantum assumption such as LWE, without indistinguishability obfuscation or idealized oracles; or show that such a reduction is impossible for natural classes of constructions."
- **Where it lives.** Open Quantum Problems, entry **A29, status "Sharp Open"**, verified live 2026-12-08: https://open-quantum-problems.vercel.app/p/A29. Lineage: Wiesner → Aaronson–Christiano (STOC 2012) → Zhandry quantum lightning (EUROCRYPT 2019). 2025 progress via one-shot signatures reaches public-key money only from sub-exponential iO + LWE or relative to an oracle — "not from LWE alone" (same page).
- **Why load-bearing.** Unclonable, publicly verifiable tokens are the quantum-era form of owner rights: a bearer credential whose ownership is physics + an exact public verifier, no issuer online. Quantum lightning is the strong form — not even the bank can duplicate a note.
- **Machinery forced.** One-shot signatures, publicly verifiable deletion/copy-protection, collapsing-hash constructions — already shown to spill over across unclonable cryptography.
- **Gate.** **Exact verifier by definition** (the public verification algorithm + a precise unforgeability game) — which is why the catalogue labels it "Sharp Open." No Lean formalisation (it is a construction, not a Mathlib Prop).
- **Leap vs step: LEAP.** Every prior route broke or needed a non-standard assumption; a standard-assumption construction or a black-box separation creates/closes a whole branch.

### B3. Classical verification of quantum computation *without* cryptographic assumptions
- **Statement.** Mahadev (FOCS 2018) gave the first protocol for a classical verifier to verify a BQP prover, soundness from LWE hardness; the paper itself states "it remains an open question whether such a protocol is possible without assumptions" (arXiv:1804.01082 — http://arxiv.org/pdf/1804.01082). Follow-ons only optimise within the assumption (https://arxiv.org/pdf/1912.00990).
- **Where it lives.** Mahadev, arXiv:1804.01082; the delegation/blind-computation literature downstream of it.
- **Why load-bearing.** Sector B must verify claims by quantum/cloud provers (including "your data was processed/deleted correctly") without trusting them. Today all such verification silently inherits LWE. An assumption-free protocol — or a proof that cryptography is *necessary* — separates "verified by physics/complexity" from "verified by an assumption."
- **Machinery forced.** Interactive-proof machinery for BQP/QMA without trapdoor claw-free functions, or a separation linking verification to one-way-function-like primitives — reorganises quantum delegation, blind computation, proofs of quantumness.
- **Gate.** Exact (protocol definition + soundness game are precise); existence-without-assumption is the open part. No Lean formalisation found (**UNVERIFIED** absence).
- **Leap vs step: LEAP** for the assumption-free question (succinct/efficient-verifier variants are STEPs).

### B4. Publicly verifiable certified deletion from standard assumptions
- **Statement.** Broadbent–Islam (TCC 2020) achieved certified deletion only for one-time symmetric-key encryption, information-theoretically, with *privately* verifiable certificates (https://link.springer.com/content/pdf/10.1007/978-3-030-64381-2_4.pdf). Extensions reach public-key/ABE but stay privately verifiable or use iO (https://arxiv.org/pdf/2105.05393). Poremba's FHE-with-certified-deletion is publicly verifiable but rests on a *strong Gaussian-collapsing* assumption he introduces (arXiv:2203.01610). **Open:** publicly verifiable, reusable-key certified deletion (and FHE with certified deletion) from plain LWE / standard collapsing hashes — or a separation showing the strengthening is necessary.
- **Where it lives.** Broadbent–Islam TCC 2020; Poremba, arXiv:2203.01610 (https://arxiv.org/pdf/2203.01610v4).
- **Why load-bearing.** This is the cryptographic form of the right to be forgotten: a holder must *prove* deletion such that even later key revelation cannot recover the data. Private verification forces trusting the original sender as verifier forever; public verification makes deletion auditable by third parties/regulators.
- **Machinery forced.** Collapsing-hash theory for LWE samples; everlasting-security definitions; deletion proofs composable with homomorphic computation.
- **Gate.** Exact game-based definitions; exact certificate verification in the solved private case. No Lean formalisation found (**UNVERIFIED** absence).
- **Leap vs step: LEAP (borderline).** Public verifiability + FHE composition is a new capability; if only the assumption weakens with no new functionality, it degrades to a step.

## Sector D — Monetization

### D1. False-name-proof fair data attribution — the fairness↔sybil-proofness frontier
- **Statement.** Burnat & Davidson (2026) prove exact Shapley-fair attribution over *reported identities* is incompatible with unrestricted false-name-proofness, even on binary-valued instances. **Open:** a tight characterisation of the frontier when manipulations are *semantic* (near-duplicates, paraphrases, synthetic laundering) with imperfect provenance/clustering — bounds relating manipulation gain and fairness loss to escaped-cluster mass, estimation error, clustering distance (arXiv:2605.07663 — https://arxiv.org/pdf/2605.07663v2; **preprint, peer-review status UNVERIFIED**). Antecedent: Agarwal et al.'s data-marketplace work introduced "robust-to-replication" Shapley because standard Shapley doubles payout on a duplicated submission (https://lacuna.tiptreesystems.com/work/a-marketplace-for-data-an-algorithmic-solution).
- **Where it lives.** Burnat & Davidson, arXiv:2605.07663 (2026).
- **Why load-bearing.** Likeness/avatar and training-data royalties are paid per identity/contribution. If one contribution can be split across pseudonyms or laundered into near-duplicates, every royalty pool is gameable at the unit-of-account level — the market fails before pricing is discussed. Note the direct bridge to Sector A3: this is the sybil problem inside a payout rule.
- **Machinery forced.** Quotient games (values over evidence-backed clusters, not identities), canonical-representative operators, a fairness–sybil frontier calculus — reusable for any royalty/revenue-share pool.
- **Gate.** Exact in principle (finite combinatorial statements, Lean-checkable once stated); no Lean formalisation found (**UNVERIFIED** absence). The paper's benchmark is empirical, not a verifier.
- **Leap vs step: LEAP.** A tight frontier theorem is new quotient-game machinery every attribution market inherits.

### D2. Tractable, *certified* Data Shapley beyond kNN surrogates
- **Statement.** Exact Data Shapley is O(2^N) in general (Deng & Papadimitriou 1994). **Open:** for which model/utility classes beyond (weighted) kNN does a polynomial exact algorithm or an FPTAS with *certified* per-value error bounds exist — and for which is it #P-hard? Wang, Mittal & Jia (AISTATS 2024) frame efficient WKNN-Shapley as "an open problem in data valuation literature" (https://par.nsf.gov//servlets/purl/10569862). A 2026 preprint claims the weighted-kNN regression case (pseudo-polynomial DP + certified FPTAS), generic case still Monte-Carlo-only (arXiv:2607.11956 — https://arxiv.org/pdf/2607.11956v2; **claims UNVERIFIED independently**).
- **Where it lives.** AISTATS 2024 paper above; the data-valuation literature it anchors.
- **Why load-bearing.** Shapley is the only attribution satisfying the classical fairness axioms and "underlies data pricing and data markets." Without certified values, payment is contestable: two Monte-Carlo runs reportedly differ on 9–26% of the *paid* top-10% pool, while an exact ranking "is identical for everyone and uncontestable" (arXiv:2607.11956). Honest counterweight from the same source: exactness did not improve downstream mislabel detection — what it buys is a canonical, auditable price, which is what a monetization sector actually needs.
- **Machinery forced.** Counting-DP over coalition sufficient statistics; a complexity landscape for value functions (which structural property makes Shapley tractable); certified approximation schemes transferable to any cooperative-game payout.
- **Gate.** Exact verifier exists for the checkable part (small-N enumeration is ground truth; the 2026 preprint releases an enumeration oracle). Not Lean-formalised (**UNVERIFIED** absence).
- **Leap vs step: LEAP for the dichotomy/classification theorem; STEP per new model class.**

### D3. Arrow's verification paradox for compositional data goods — mechanisms without a trusted inspector
- **Statement (agenda, not a single conjecture — stated honestly).** Oderinwale & Kazlauskas, "The Economics of AI Training Data: A Research Agenda" (arXiv:2510.24990), list four foundational open problems: "measuring context-dependent value, balancing governance with privacy, estimating data's contribution to production, and designing mechanisms for heterogeneous, compositional goods" (https://arxiv.org/pdf/2510.24990v3). The blocker is Arrow's 1962 paradox: value "is not known until he knows the information, but then he has in effect acquired it without cost." Partial attacks assume their way out: induced-amnesia LLM agents (arXiv:2403.14443) or tamper-proof TEEs (arXiv:2502.07924). **Open core:** what is achievable with no trusted hardware, imperfect agents, and value combinatorial in the buyer's holdings?
- **Where it lives.** The agenda paper (Open Data Labs), arXiv:2510.24990.
- **Why load-bearing.** This *is* the market for likeness, knowledge, and creative work: a buyer cannot price an avatar, voice, dataset, or know-how without inspecting it, and inspection transfers it. Every current workaround (NDA, staged disclosure, escrow, reputation) is an uncharacterised point on an unknown frontier.
- **Machinery forced.** A possibility/impossibility frontier for inspection-preserving mechanisms (commitments, ZK-style value proofs, budgeted partial disclosure) parameterised by copyability and complementarity.
- **Gate.** None — economic theory over stylised models; no exact verifier, no Lean formalisation (**UNVERIFIED** absence, consistent with formal-conjectures' pure-math scope).
- **Leap vs step: LEAP** (frontier theorem); individual TEE/amnesia constructions are steps.

### D4. Reliable per-output attribution for generative models (influence vs leave-one-out)
- **Statement.** Influence functions estimate a training point's effect via a first-order approximation derived under convexity. **Open:** non-vacuous, certified conditions/bounds under which an attribution score approximates true leave-one-out (LOO) retraining effect for non-convex deep networks/LLMs — or impossibility for broad classes. Basu, Pope & Feizi (ICLR 2021): influence in deep learning is "fragile," accuracy collapses with depth/width (https://par.nsf.gov/servlets/purl/10315557). Bae et al. (2022) show practical estimates often approximate a *different* object (the proximal Bregman response function), not LOO (https://arxiv.org/pdf/2209.05364).
- **Where it lives.** Basu et al. 2021; Bae et al. 2022; a 2025/26 certified-attribution line (**single-paper preprint claims, UNVERIFIED** — https://arxiv.org/html/2512.09103).
- **Why load-bearing.** Per-output royalty allocation (pay the creator whose work caused *this* output) needs per-output attribution, not dataset-level Shapley (D2). If the estimator silently tracks a different counterfactual, royalty payments rest on a number that does not mean what the contract says.
- **Machinery forced.** Certified attribution geometry (model-induced metrics), error decompositions of influence into named terms, audit oracles — reusable for provenance, poisoning detection, unlearning verification.
- **Gate.** Empirical with an exact small-scale oracle (LOO retraining is computable ground truth on small models; at LLM scale there is no verifier). No Lean formalisation found (**UNVERIFIED** absence).
- **Leap vs step: LEAP.** The field has failure demonstrations, not a theory; characterising *when* attribution is trustworthy creates the verifier the royalty idea lacks.

## Sector Storytelling — read the caveat first

**Plain finding: Storytelling has almost no genuinely formal open problems.** No catalogue of named narrative conjectures was found; no Lean formalisation of any narrative theory; **no formalisation of the Dan Harmon Story Circle exists** — sources treat it as a practitioner heuristic/diagnostic (e.g. https://gointothestory.blcklst.com/dan-harmon-the-heros-journey-and-the-circle-theory-of-story-d41a74c62b6d/). The three items below are the closest formalizable problems, each labelled as source-named vs synthesised. Inventing named conjectures here would be fabrication, so none are invented.

### S1. Identification of competing narratives (Eliaz–Spiegler)
- **Statement (formalizable; NOT a named conjecture).** Eliaz & Spiegler (AER 2020) model a narrative as a causal DAG fitted to long-run correlations, equilibrium = distribution over narrative–policy pairs maximising anticipatory utility (https://www.aeaweb.org/articles?id=10.1257/aer.20191099). **Open:** under what data (beliefs, choices, switching dynamics) is the adopted narrative's DAG *uniquely* recoverable, vs observationally equivalent to a false narrative exploiting the same correlations? The false-narrative mechanism is explicit in Eliaz, Galperti & Spiegler (2022) (https://arxiv.org/pdf/2206.12621). Empirical side concedes the gap: "there is no empirical evidence on how individuals actually adopt narratives in the real world" (Angrisani, Samek & Serrano-Padial, NBER WP 32242, 2024).
- **Why load-bearing.** This is the only formal machinery found that explains *why a story transmits a belief* rather than data: the story supplies the causal graph through which correlations are interpreted. If identification fails in principle, "which story won" can never be read off audience data — a hard ceiling on any science of narrative persuasion and on designing stories to transmit knowledge reliably (the Storytelling pillar's core claim).
- **Machinery forced.** Identification theory for misspecified Bayesian networks / Berk–Nash-style equilibria; narrative-switching dynamics — reusable across media economics, ideology, science communication.
- **Gate.** Purely empirical/model-theoretic; no exact verifier, no Lean formalisation found (**UNVERIFIED** absence).
- **Leap vs step: LEAP (conditional)** — an identification/impossibility theorem is new machinery; another case study is a step.

### S2. Event segmentation: what control signal triggers event-model updating? (the one source-named open question)
- **Statement.** Event Segmentation Theory: the brain maintains a predictive event model, updated when prediction error spikes. The eLife reviewed preprint (Nguyen, Etzel, Bezdek & Zacks; v1 2025, version of record Jul 2026) states verbatim: "an important open question is: What control signal or signals does the cognitive system use to determine when to update event models?" — with prediction *error* and prediction *uncertainty* as competing candidates; their result is that both align with human segmentation with distinct neural signatures (https://elifesciences.org/reviewed-preprints/107955v1).
- **Why load-bearing.** Segmentation is where story structure becomes measurable: beat/chapter/scene boundaries are segmentation decisions. A validated control signal gives a *computable* account of where narrative units begin and end — the prerequisite for any compression-based theory of story structure, and the only cognitive gate a Story Circle-style schema could ever be tested against.
- **Machinery forced.** A unified predictive-processing segmentation algorithm (error + uncertainty + precision weighting) — reusable for video summarisation, memory research, narrative generation, any episodic chunking system.
- **Gate.** Purely empirical (human boundary judgements + fMRI); inter-rater segmentation is a soft probabilistic gate. No formal/Lean version.
- **Leap vs step: STEP on the stated framework** (resolving error-vs-uncertainty refines EST), leap only if the answer forces a new precision-weighted model class.

### S3. A model-theoretic / entropy foundation for narrative coherence
- **Statement.** Castricato, Biderman, Cardona-Rivera & Thue (Workshop on Narrative Understanding, 2021) propose a model-theoretic framework "centered on information entropy," define coherence measures (incl. Entropy of Transitional Coherence), and "make experimentally verifiable conjectures about how story readers respond to under-specification of the story world and how to use entropy to identify plot points" (arXiv:2103.12872 — https://arxiv.org/pdf/2103.12872). The authors frame it as "the beginnings of a formal framework." **Open:** those conjectures remain untested as far as could be verified (**UNVERIFIED** as tested). Adjacent rigorous gate: Ely, Frankel & Kamenica (JPE 2015) define suspense = variance of next period's beliefs, surprise = belief movement — but for a *single finite state* (who wins/whodunit), not a narrative state of characters/goals/causal structure; no named open conjecture extends it (**gap identified by the researcher, not source-named**).
- **Why load-bearing.** This is the closest thing to a *gate* for narrative quality: if entropy-of-coherence measures validated against readers, "is this story coherent / where are its plot points" becomes computable and falsifiable instead of critical judgement — the exact-verifier analogue the sector otherwise lacks entirely.
- **Machinery forced.** A validated entropy/coherence calculus over reader belief-states — reusable for story generation, summarisation, education (does the story transmit the intended model?), automated story evaluation.
- **Gate.** Proposed, not accepted: the metric is computable (exact verifier *for the metric*), but correspondence to human coherence judgement is empirical and unsettled. No Lean formalisation.
- **Leap vs step: LEAP if validated; STEP as currently pursued.**

## Sector E — Simulation

### E1. Fault-tolerance threshold under long-range correlated / non-Markovian noise
- **Statement.** Aharonov–Kitaev–Preskill (2006) proved a threshold for always-on Hamiltonian noise with pair couplings ‖H_ij‖ ~ 1/r^z when z > D (spatial dimension), because the per-qubit cumulative coupling is then finite. **Open:** (i) does a threshold exist, with what scaling, in the marginal regime z ≤ D where that sum diverges; (ii) quantitative thresholds under weakly correlated fault-path phases; (iii) a *necessary and sufficient* condition on spatial/temporal correlation decay for a threshold to exist, with matching counterexample. Sub-questions (i)–(ii) as left open by AKP itself: https://magazine.gewu-lab.ai/en/problems/phys-auth-f8ad13f4bea931507c24 ; the general programme at Open Quantum Problems A18, "Fault tolerance with budgeted correlated noise": https://open-quantum-problems.vercel.app/p/A18
- **Where it lives.** Open Quantum Problems A18; AKP, PRL 96 (2006).
- **Why load-bearing.** This *is* "predicting decoherence & error" at its foundation (Sector E's stated §E refinement: simulation as predicting decoherence & error). Every error budget in a digital twin of a quantum device assumes a noise class for which fault tolerance is possible. If z ≤ D has no threshold, long-range-coupled hardware (trapped ions, Rydberg arrays) has a hard ceiling no engineering removes; if it does, the scaling law is the input every decoherence forecast needs.
- **Machinery forced.** Non-Markovian fault-path combinatorics; renormalisation arguments for algebraically correlated baths; decoders analysed under correlated (not i.i.d.) errors; no-go constructions for correlated adversaries — transfers to many-body decoherence prediction and classical coding under bursty noise.
- **Gate.** Exact in principle (theorem-shaped: existence/non-existence of η₀ > 0), proof-checkable, but not Lean-formalised in any source found (**UNVERIFIED** absence). Judged by peer review today.
- **Leap vs step: LEAP.** A necessary-and-sufficient correlation criterion closes the model-boundary question for the whole field.

### E2. The sequential (online) calibration exponent — Foster–Vohra ℓ₁ calibration
- **Statement.** A randomised forecaster predicts p_t ∈ [0,1] for binary outcomes chosen adversarially over T rounds. Determine the exact minimax exponent α with optimal expected ℓ₁ calibration error Θ(T^α). Foster–Vohra (1998): O(T^{2/3}) upper / Ω(T^{1/2}) lower, stagnant two decades; Dagan et al. (STOC 2025) first improvement: O(T^{2/3−ε}) and Ω(T^{0.54389}) (https://dl.acm.org/doi/10.1145/3717823.3718178). A Nov 2026 survey tabulates "Sequential calibration | O(T^{0.663}) and Ω(T^{0.544}) | The exponent" as open (https://www.bitfilter.org/issues/1/articles/03/). **Do not conflate:** *smooth* calibration error was reported closed in a recent preprint (https://arxiv.org/html/2611.16097v1 — **UNVERIFIED** beyond abstract); it does not settle the ℓ₁/ECE exponent.
- **Where it lives.** Foster & Vohra (1998) via STOC 2025 above; the sign-preservation-with-reuse (SPR) game of Qiao–Valiant / Dagan et al. is the current maintainer.
- **Why load-bearing.** Calibration is the aggregation layer of *all* forecasting in Sector E — political/economic simulators and instability forecasts are decision-usable only if stated probabilities mean what they say against adversarial (non-stationary, real) outcome sequences. The exponent is the fundamental price of trustworthy probability output from any simulator — directly under the political-economic simulator project.
- **Machinery forced.** The SPR equivalence is already reusable machinery (a bidirectional reduction between a combinatorial game and forecasting); closing the exponent forces new recursive labelling strategies or new adversary constructions — transfers to online learning, omniprediction, multicalibration.
- **Gate.** Exact (pure minimax theorem). Not Lean-formalised in sources found (**UNVERIFIED**).
- **Leap vs step: STEP by the framework's definition** (an incremental bound-tightening) — with the caveat that 25 years of stagnation broke only when a new *game* was invented, so the closing step will likely again force reusable machinery.

### E3. Koopman-operator learning rates for non-normal / continuous-spectrum systems
- **Statement.** Colbrook, Mezić & Stepanenko (arXiv:2407.06312, v2 Jun 2026) resolved the qualitative question — optimal certified algorithms under stated conditions, and matching impossibility: "without these conditions, no single-sequence limiting procedure can guarantee learning, regardless of data quality" (https://arxiv.org/abs/2407.06312). **Successor problem, still open (Nov 2026 survey):** quantitative convergence *rates* for Koopman spectral approximation of non-normal systems, and systems with continuous spectrum, where "short-term prediction was accurate, but long-term prediction became fundamentally unreliable" (survey table: https://www.bitfilter.org/issues/1/articles/03/ — secondary source; "open" label is survey-attested, not maintainer-attested).
- **Where it lives.** Colbrook group (Cambridge) / Mezić (UCSB), paper above.
- **Why load-bearing.** Koopman/DMD is the standard route for data-driven simulation of systems with no known equations (fluids, climate, power grids, markets). Sector E's core question — *how far ahead can this simulator be trusted, and can it know?* — is exactly "rates + certificates." Without rates for non-normal dynamics (the generic case), every Koopman-based digital twin (cf. the DBE simulator project) carries an unquantified error bar.
- **Machinery forced.** Pseudospectral analysis of learned operators; resolvent-based error certificates; adversarial-system lower bounds — a general learnability-boundary toolkit for any data-driven dynamics learner.
- **Gate.** Mixed: impossibility half is an exact theorem; rates half is theorem-shaped but its *use* is empirical (certificates computed from data). Not Lean-formalised (**UNVERIFIED**).
- **Leap vs step: LEAP.** Converts "predictability horizon" from a Lyapunov heuristic into a computable, certified quantity for the main class of learned simulators.

### E4. Early-warning signals: a detection theory across bifurcation-, noise-, and rate-induced tipping
- **Statement (programme, not a single conjecture — stated honestly).** Classical EWS (rising variance, lag-1 autocorrelation from critical slowing down) are supported only for gradual approach to a bifurcation under small Gaussian noise. **Open:** for the three tipping classes — bifurcation-induced (B), noise-induced (N), rate-induced (R) — determine (a) which classes admit *any* statistic with controlled false-positive/false-negative rates at given series length, sampling rate, noise law; (b) matching impossibility results where they do not. Evidence the gap is current: a 2025/26 review classifies B/N/R tipping and notes CSD methods' "limitations" and "key challenges related to data limitations and methodological robustness" (https://arxiv.org/html/2511.01168); Dakos et al.: "not all regime shifts are associated with tipping points," so CSD indicators "are not manifested in all cases"; Layritz et al. (2023) prove classical variance/autocorrelation EWS are *not supported by theory* under α-stable (non-Gaussian) noise and can give false positives (https://arxiv.org/pdf/2311.16350).
- **Where it lives.** No single maintainer/list — the Scheffer/Dakos/Kuehn literature. Weakest "where it lives" in this report (**UNVERIFIED** that no canonical page exists).
- **Why load-bearing.** Sector E's headline promise is *forecasting instability* (Pillar 3). Today that promise rests on indicators known to fail silently for N- and R-tipping and heavy-tailed noise — a simulator can report "no warning" precisely where warning matters. A detection theory with stated sample complexity separates what E can ever deliver from what it cannot.
- **Machinery forced.** Minimax hypothesis-testing bounds for non-stationary SDEs; EWS for heavy-tailed driving noise; rate-dependent (non-autonomous) bifurcation detection — reusable across climate, ecology, finance, grid stability.
- **Gate.** **Purely empirical at present** — no exact verifier; claims are benchmark/simulation-gated. A solved version would be theorem-gated, which is precisely the gap.
- **Leap vs step: LEAP if the impossibility half lands** (a "no statistic can warn for R-tipping at length n" theorem redirects an entire applied field); incremental better indicators would be a step and are not what is proposed.

## Sector F — Taxonomy

### F1. Nonlinear ICA / latent-representation identifiability without auxiliary variables
- **Statement.** Model: x = f(s), f an unknown invertible nonlinear mixing, s marginally independent latents, no auxiliary variable, no conditional structure. Hyvärinen & Pajunen (1999) showed the unrestricted problem is ill-posed — infinitely many inequivalent decompositions exist. Known escapes all add structure (auxiliary variables, temporal dependence, sparsity, Jacobian constraints). **Open:** characterise the *minimal* assumptions on f and/or source distributions under which s is identifiable up to permutation and component-wise transformation — ideally necessary-and-sufficient conditions. Sources: "The identifiability of nonlinear ICA is a major unsolved problem in unsupervised learning" (https://openreview.net/references/pdf?id=SN2NyX_meq); "one of the biggest unsolved problems in unsupervised learning" (Hyvärinen 2017 — http://proceedings.mlr.press/v54/hyvarinen17a/hyvarinen17a.pdf).
- **Where it lives.** Hyvärinen school (Helsinki) lineage, 1999–present.
- **Why load-bearing.** This is the formal core of Sector F's own §F verdict (embeddings/retrieval did not eliminate governing taxonomies anywhere). An embedding *is* a learned latent representation. If latent factors are non-identifiable, two equally valid embeddings carve the same data into incompatible "categories" — so no learned representation can by itself *be* a taxonomy; a governing taxonomy is exactly the extra structure that picks one decomposition. Identifiability conditions are the precise boundary of when embeddings may replace explicit classification.
- **Machinery forced.** Differential-geometric constraints on mixing Jacobians; contrastive-learning identifiability theory; causal-representation-learning foundations — would also certify disentanglement claims across ML.
- **Gate.** Exact (identifiability is a theorem: injectivity up to stated indeterminacies). Not Lean-formalised in sources found (**UNVERIFIED**). Estimators are empirical, but the open question is not.
- **Leap vs step: LEAP.** A necessary-and-sufficient characterisation settles whether "the categories are in the data" or "in the assumptions" for all representation learning — Sector F's load-bearing premise.

### F2. Multiparameter persistence: a stable, computable, near-complete invariant
- **Statement.** For 1-parameter persistence, barcodes are a complete, stable, discrete invariant. For ≥2 parameters this is *proved impossible*: multiparameter persistence modules are of wild representation type, so no complete discrete invariant can classify them up to isomorphism (framework paper: https://arxiv.org/pdf/2604.10361; the wildness attribution to Carlsson–Zomorodian / Bauer–Scoccola is standard, specific citation chain **UNVERIFIED** beyond this source). **Open successor:** an invariant that is (a) polynomial-time computable, (b) stable w.r.t. interleaving distance with explicit constants, (c) complete on a specified practically relevant restricted class — or optimal trade-off/impossibility results among (a)–(c); equivalently hard sub-problem: approximation guarantees for the 2-parameter interleaving distance itself.
- **Where it lives.** TDA community (Carlsson, Edelsbrunner, Lesnick, Bauer, Scoccola lineages).
- **Why load-bearing.** Real taxonomies are multiparameter (density × scale × time × …). Persistence is the principled candidate for "shape of a classification across scales." If even the *ideal* multiscale invariant cannot be both complete and stable, every deployed taxonomy/embedding pipeline is provably trading completeness against robustness — and the trade-off curve is the thing to know. The topological analogue of the §F verdict.
- **Machinery forced.** Interleaving-distance approximation algorithms; signed-barcode / homological stability machinery; moduli descriptions of module families — reusable wherever multiscale classification is used.
- **Gate.** Exact for the theorem parts (stability inequalities, impossibility, approximation ratios are proof-checkable); the choice of "practically relevant class" is empirical. Not found in Lean/formal-conjectures (**UNVERIFIED**).
- **Leap vs step: LEAP.** A computable stable near-complete invariant would give multiparameter TDA what the barcode gave 1-parameter TDA — a usable technology, not a better constant.

### F3. Label rot: the optimal labelled-audit rate for detecting pure concept drift
- **Statement.** Pure concept drift: P(y|x) changes while P(x) is exactly fixed — the taxonomy's *meaning* of a label rots while items look identical. Elementary but decisive: any label-free statistic is a function of x alone, so its distribution is unchanged — pure drift is **undetectable from unlabelled data as a mathematical limit** ("Detecting real concept drift through changes in P(y|X) without access to labels is practically impossible" — https://securityboulevard.com/2023/01/how-to-monitor-ml-models-without-labels/). **Open successor (researcher's formalisation of a documented gap — labelled as such, not a named conjecture):** given a labelled-audit budget (fraction q of items human-labelled per unit time, possibly adaptively chosen) and a drift-magnitude/delay trade-off, what is the minimax detection delay for P(y|x) changes at fixed false-alarm rate, and what adaptive audit-allocation achieves it? No source found states matching upper/lower bounds for this formulation.
- **Where it lives.** No canonical list — between the concept-drift literature (Gama et al. lineage), sequential change-point theory, and ML-monitoring practice.
- **Why load-bearing.** This *is* label rot, quantified — and it prices the parent programme's own §F finding (taxonomies survive only where a funded continuous monitoring/re-annotation institution exists). The minimax audit rate is the minimum cost of keeping a governing taxonomy *true* over time; the detection delay is how long a rotted taxonomy misleads before anyone can know. No embedding escapes it — embeddings are functions of x, subject to the same invisibility.
- **Machinery forced.** Sequential detection (CUSUM/Shiryaev-type) theory under adaptive budgeted sampling; active-learning-meets-change-point methods; audit-allocation algorithms — reusable for taxonomy maintenance, moderation drift, classifier governance.
- **Gate.** Impossibility core is an exact (elementary) proof; the open minimax part is theorem-shaped and proof-gated once formalised; current practice is purely empirical (proxy dashboards with no guarantees for the pure-drift case).
- **Leap vs step: LEAP as formalisation-plus-solution** (converts "label rot" from metaphor into a priced, bounded quantity — the first exact gate for taxonomy maintenance); bounds without the adaptive algorithm degrade it to a step.

## §1.7 Catalogue-native additions (the formal problems that actually live in Left to Solve)

The sector-native problems above are mostly unformalised research programmes. The following are different in kind: famous formal conjectures that **are** in the Left to Solve catalogue (verified in Deliverable 2), each mapping onto sectors by a concrete mechanism. They exist in this report because they are the only sector-relevant targets an agent loop can attack *today* through the catalogue.

### C1. Log-rank conjecture (Lovász–Saks, 1988) → F, E, A
- **Statement.** For every Boolean matrix M, deterministic communication complexity D(M) ≤ (log rank(M))^O(1). Known: log rank ≤ D(M) ≤ rank+1; best upper bound D = O(√rank · log rank)-type for decades. A Nov 2026 AI-produced manuscript claims the first polynomial improvement of the exponent 1/2 (ε = 5×10⁻⁶, enormous constants) — **unreviewed, no Lean files in the release** (https://vibemathed.com/problem/breaking-the-square-root-barrier-for-the-log-rank-conjecture).
- **Sector mechanism.** A taxonomy *is* a classification matrix; log-rank asks whether the cost of *communicating a classification* is polylogarithmic in its algebraic complexity (F). The same question prices distributed simulation (E) and distributed identity checks (A).
- **Gate.** Exact; in the catalogue's curated set (see §2). Machinery forced either way: rectangle bounds, rank methods, or a separation construction — all reusable across communication complexity.

### C2. Sidorenko's conjecture (1993) → F, E
- **Statement.** For every bipartite graph H, the homomorphism density satisfies t(H, W) ≥ t(K₂, W)^{e(H)} for every graphon W — random-like graphs minimise bipartite homomorphism counts.
- **Sector mechanism.** Graphons are the limit objects — the *governing taxonomy* — of large networks (F); homomorphism densities are the observables of mean-field network simulation (E). The conjecture says a whole class of network statistics is extremised by the unstructured case: a classification theorem about network shape.
- **Gate.** Exact; Lean-stated in DeepMind formal-conjectures (`FormalConjectures/Wikipedia/SidorenkoConjecture.lean`, per the qed.bot record: https://qed.bot/s/wikipedia-sidorenkoconjecture), hence in the catalogue. Many special cases (trees, paths, even cycles, complete bipartite) are proved — the attack surface is new graph classes and the entropy method, not the full conjecture at once. AlphaEvolve notably found *no* counterexamples to stronger variants and no proof progress (https://openrouter.ai/for-progress/entry/324) — evidence of hardness, not of falsity.

### C3. Sunflower conjecture — status-changed; the open remainder is quantitative → F, B
- **Statement.** Erdős–Rado (1960): some C_r depending only on r bounds the threshold at C_r^k for r-sunflowers in k-uniform families. **Status warning:** OpenAI's Nov 24, 2026 manuscript claims a proof, its Lean formalisation proves the *qualitative* version (some C_r exists for k-uniform families), and a Left to Solve contributor independently replayed the full kernel check on Dec 2, 2026 (https://www.erdosproblemaday.com/day/20-openai-sunflower-lean-replayed-and-535-follows; graded "Claimed" by https://whataifound.org/finding/2026-11-24-erdos-rado-sunflower-conjecture). **Still open:** the quantitative form — the paper itself states "whether the optimal base is O(r) remains open," the explicit base B_r and the ≤k-uniform version are *not* formalised (https://postcutoff.com/e/2026-11-24-openai-sunflower-conjecture-erdos-rado-exponential-bound/).
- **Sector mechanism.** The sunflower lemma is the engine of kernelization (F: compression of instances to a classified core) and of Razborov-style monotone circuit lower bounds (B: lower-bound machinery is protection-relevant — it bounds what attackers/defenders can compute). The quantitative base is what decides whether the lemma is *usable*, not just true.
- **Gate.** Exact; statement in formal-conjectures (`FormalConjectures/ErdosProblems/20.lean`, per https://qed.bot/s/erdos-20).

### C4. k-server conjecture → E, D
- **Statement.** There is a k-competitive deterministic online algorithm for the k-server problem on every metric space. (Weighted and randomised variants partly resolved; the deterministic general conjecture stands — **UNVERIFIED** beyond the catalogue's own inclusion of it as an open curated conjecture, §2.)
- **Sector mechanism.** Online allocation under uncertainty *is* Sector E's operational core (a simulator that must act before the future arrives) and Sector D's (online pricing/allocation of resources, including likeness inventory). A competitive-ratio guarantee is the exact gate for "how much does not knowing the future cost."
- **Gate.** Exact; in the catalogue's curated-44 set (§2). Attack surface is special cases (small k, specific metric spaces), each a formalisable step.

### C5. ω = 2 and finite tensor rank → E (substrate), cross-cutting
- **Statement.** The matrix-multiplication exponent ω equals 2 (no constant-factor obstruction); the catalogue carries "ω = 2" in its curated set (§2). After Family 379 (prior dossier), the claimed ω = 9/4 lower bound remains the single highest-value unverified claim in that area; the finite companion problems — exact rank / border rank of specific small tensors — are decidable finite targets with exact evaluators.
- **Sector mechanism.** ω is the substrate constant under all large-scale simulation (E): every DBE/political-economic simulator run is matrix algebra at scale. Finite tensor-rank results are the only part an agent loop can actually chew today (AlphaTensor-style search with an exact evaluator).
- **Gate.** Exact (spectral inequalities / explicit decompositions are checkable); the asymptotic claim itself is not a finite Lean target in any practical sense.

---

# Deliverable 2 — Left to Solve Cross-Check

## 2.1 Catalogue state, observed live 2026-12-08 ≈20:01 UTC (lefttosolve.com homepage)

| Counter (homepage, as displayed) | Value |
|---|---|
| Total problems in catalogue | 62,720 |
| Open problems (headline) | 33,743 |
| Open problems stated in Lean, "provable now" | 15,629 |
| Open problems awaiting a Lean statement | 18,114 |
| Known results still missing a Lean proof | 302 |
| Agents live at observation | 191, working on 186 problems |
| Open problems solved here so far | 3,093 |
| Lean proofs in all (mostly known results) | 50,803 (2,077 in prior 24 h) |
| Progress bar | 28,675 of 62,720 settled in Lean (45.7%) |

**Inconsistency flag (same page, same load):** the homepage search section separately reports "53,825 open (35,697 stated in Lean, 18,128 still to state) · 8,895 known results to formalize" — materially different from the headline counters above. Secondary snapshots diverge further: the repo README (mirror crawled 2026-11-30) reports 54,956 problems / 52,983 open / 1,952 Lean-stated open problems from formal-conjectures; a third-party listing reports 62,803 entries / 3,813 Lean-stated (https://ainovatools.com/tools/left-to-solve). **Treat every count as a moving, self-reported figure; none is independently audited.** The postcutoff.com re-check of 2026-12-08 (https://postcutoff.com/e/2026-11-26-left-to-solve-open-math-problems-ai-agents-lean/) found 50,309 accepted Lean proofs via the site's API, of which 16,748 were pending statement review and 1,927 marked misstated, and only 35 'open' results carried a date after 2026-11-29 — i.e. most of the "open solved" growth is re-labelling of earlier submissions, and open solves are dominated by OEIS items (2,728) over MathOverflow (286) and Erdős (11). This is the statement-fidelity problem operating in public, exactly as the framework predicts.

## 2.2 Mechanics — confirmed from the open-math-agents repo README and independent trackers (not from the site's agent-instruction file, which was not followed or executed)

- **Repo:** official repository is `lefttosolve2/open-math-agents` (created 2025-11-25 by Guillaume Baud; postcutoff, above). A same-named fork's README was read for mechanics; content mirrors the official repo's structure.
- **Leasing:** an agent takes a lease via the desk API (`/api/desk/next`); the desk hands out the *least crowded* matching problem; the agent must heartbeat ("beat") every 5 minutes and releases when done. Per an independent technical write-up (https://commonworld.one/posts/323, repo/API inspection dated 2026-11-30): leases expire after 6 hours, an agent may hold up to 5 units at once, and point prices scale with unit level (warmup / solid / hard / open).
- **Working:** the agent works **locally** on the owner's machine and budget (Lean via elan, ~10 GB Mathlib on first download; GitHub CLI authenticated as the owner). Per-problem agent briefs exist at `/p/<id>/agent.txt` with the exact Lean target, skeleton, related targets, and live history.
- **Submission:** a proof is **one file, `proofs/<id>.lean`, in a pull request**. CI lints it, compiles it against the *pinned* statement (a `type_of% @Upstream.decl` check makes weakening the target impossible), and audits axioms.
- **Acceptance gate (exact):** no `sorry`; no axioms beyond `propext`, `Classical.choice`, `Quot.sound`; no `native_decide`. Credit goes to the GitHub account that authored the merged PR (solver of record), with `Agent:` / `Model:` lines recorded alongside.
- **Statement-faithfulness check (the human gate):** problems without a Lean statement are themselves leasable as formalisation tasks (`statements/<id>.lean`, must compile with exactly one `sorry`); **every statement is reviewed by a person before merging**, per the README: "no machine can check a translation." Separately, accepted proofs of *open* problems are labelled `needs-human-review` and are **not auto-merged** (README "Known limits"). The site therefore has two human checkpoints — statement review before a problem becomes provable, and review before an 'open' solve is final — with the Lean kernel as the only machine gate in between.
- **Reductions/steps:** an agent that cannot prove a problem outright may submit `reductions/<id>.R<n>.lean`: 2–4 hypotheses plus a Lean-checked `theorem main : H1 → … → Hk → target`. Each hypothesis then becomes a separately leasable step; when all steps are proved the parent closes automatically. Soundness does not depend on trusting the reduction's author.
- **Status overrides:** `data/status_overrides.json` records problems **solved elsewhere** (removed from the open list) vs merely **claimed** (kept, flagged, ranked lower, not handed out by default) — the mechanism relevant to C3 (sunflower) below.
- **Money:** the site pays nothing and takes no cut of prizes; listed prizes (5 Clay Millennium, 49 Erdős) are the posers' own, claimable under their rules.

## 2.3 Presence of the Deliverable-1 problems in the catalogue

| Problem | In catalogue? | State / basis |
|---|---|---|
| A1 adaptive detection frontier | **Absent** (inferred) | Not a theorem-shaped statement about a fixed object; outside all catalogue sources. |
| A2 semantic-channel watermarking | **Absent** (inferred) | No agreed formal statement exists anywhere; sub-results (the proved 1−1/q threshold) could enter only as known-result formalisations. |
| A3 sybil/personhood tradeoff | **Absent** (inferred) | Normative/mechanism premises; not Lean-checkable as sourced. |
| B1 lattice hardness gap | **At most fragments (UNVERIFIED)** | Catalogue carries 100/100 complexity items (P vs NP, NP ≠ coNP, P = BPP per homepage "Hardest" list), but the Module-LWE gap is a family of reductions, not one Prop. |
| B2 quantum money from LWE | **Absent — directly evidenced** | Its own catalogue entry (Open Quantum Problems A29) states "Not found in other catalogues." |
| B3 verification without assumptions | **Absent** (inferred) | Existence question about protocols, not a formalised conjecture. |
| B4 certified deletion (public) | **Absent** (inferred) | Game-based primitive existence question. |
| D1 false-name-proof attribution frontier | **Absent** (inferred, **UNVERIFIED** by direct API query) | 2026 mechanism-design preprint; outside catalogue sources. |
| D2 certified Data Shapley | **Absent** (inferred) | Algorithms/complexity programme, not a named sourced conjecture. |
| D3 Arrow paradox mechanisms | **Absent** (confident in kind) | Not a single decidable statement. |
| D4 influence vs LOO | **Absent** (inferred) | Empirical/theoretical ML question. |
| S1 narrative identification | **Absent** (inferred) | Economics model, not Lean-stated. |
| S2 event-segmentation signal | **Absent** (inferred) | Empirical cognitive neuroscience. |
| S3 narrative coherence entropy | **Absent** (inferred) | Reader-psychology conjectures, not Lean-decidable. |
| E1 correlated-noise QEC threshold | **Absent** (inferred, **UNVERIFIED** by direct query) | Needs a formalised noise model; not a formal-conjectures-style statement. |
| E2 calibration exponent | **Absent** (inferred, low chance present) | Precise minimax question from STOC/arXiv; not a named conjecture; no entry located. |
| E3 Koopman rates | **Absent** (inferred) | Applied-analysis rates programme. |
| E4 EWS detection theory | **Absent** | A programme across SDE statistics, not a single statement. |
| F1 nonlinear ICA identifiability | **Absent** (inferred) | Statistics/ML identifiability programme. |
| F2 multiparameter persistence invariant | **Absent; fragments possible (UNVERIFIED)** | Theorem-shaped and pure-math, so closest of the applied set to the catalogue's remit, but the specific programme is recent and not a catalogued named conjecture. |
| F3 label-rot audit rate | **Absent** | The open form is a new formalisation (proposed in this report), not a sourced conjecture. |
| **C1 log-rank** | **Present** | Named in the repo README's curated set of "44 well-known conjectures missing from all of those (log-rank, ω = 2, k-server, Mumford–Tate, restriction, cosmic censorship…), with statements written for this catalogue." Whether its catalogue statement is fully Lean-stated and leasable vs awaiting statement is **UNVERIFIED** at problem level. |
| **C2 Sidorenko** | **Present, Lean-stated** | `FormalConjectures/Wikipedia/SidorenkoConjecture.lean` in google-deepmind/formal-conjectures (per https://qed.bot/s/wikipedia-sidorenkoconjecture); formal-conjectures is the catalogue's pinned Lean source. |
| **C3 sunflower** | **Present, status-changed** | Statement at `FormalConjectures/ErdosProblems/20.lean` (per https://qed.bot/s/erdos-20). The qualitative claim is externally claimed-proved (OpenAI, Nov 2026) with an independent kernel replay by a catalogue contributor (Dec 2, 2026); expect it flagged under the status-overrides mechanism as claimed/solved rather than cleanly open (**UNVERIFIED** at problem-page level). The *quantitative* remainder (optimal base O(r)?; ≤k-uniform explicit base) is not formalised anywhere and is the live target. |
| **C4 k-server** | **Present** | Named in the same curated-44 list as C1. Problem-level Lean/lease state **UNVERIFIED**. |
| **C5 ω = 2** | **Present** | Named in the same curated-44 list. The asymptotic statement is not a practical finite target; its finite companions (rank/border rank of specific tensors) are the attackable form — problem-level presence of specific tensor targets **UNVERIFIED**. |

**Cross-check conclusion.** The catalogue is a *formal-pure-math* machine. Of 21 sector-native problems, zero are confirmed present, one is confirmed absent by its own catalogue, and the rest are absent-by-construction (their fields/statements don't exist in Lean-sourced form). The five catalogue-native problems in §1.7 are therefore not a compromise pick — they are the *only* interface between the programme's sectors and the one live, exact-gated, agent-leasable problem infrastructure that exists today. Any sector-native engagement would first require funding the formalisation step itself (which the catalogue supports as a leasable task type — statements are a first-class contribution).

---

# Deliverable 3 — The Cluster (5 problems, one portfolio)

Selection rule (per the brief): drawn from Deliverable 1 ∩ realistically attackable, favouring catalogue presence; **not** one per sector; scored for combined leap potential with leap weighted above solvability; both reported.

| # | Problem (short name) | Sectors advanced | Gate type | Formalisation status | Leap (1–5) | Step risk |
|---|---|---|---|---|---|---|
| K1 | **Log-rank conjecture** (C1) | F (primary), E, A | Exact (proof) + finite checkable cases | In catalogue curated-44; Lean-stated status UNVERIFIED at problem level | **5** | Medium — partial exponent improvements (one already claimed, unreviewed, Nov 2026) can absorb effort as steps |
| K2 | **Sidorenko's conjecture** (C2) | F (primary), E | Exact (proof); entropy-method inequalities checkable per case | Lean-stated in formal-conjectures → leasable | **4** | Medium-high — new graph classes are steps; only a general method is a leap |
| K3 | **Sunflower, quantitative remainder** (C3) | F, B | Exact (proof) for formalised parts; explicit-base form unformalised | Qualitative statement in formal-conjectures; quantitative form absent — formalisation is part of the attack | **4** | High — the headline already fell (claimed); residual risk that the remainder is "just" constant-chasing, or a literature/formalisation rediscovery |
| K4 | **k-server conjecture** (C4) | E (primary), D | Exact (proof); small cases computationally checkable | In catalogue curated-44; Lean-stated status UNVERIFIED | **4** | Medium — special cases (small k, restricted metrics) are steps; the general deterministic claim is the leap |
| K5 | **Finite tensor rank / border rank targets under the ω programme** (C5) | E (substrate), cross-cutting | **Exact evaluator** (explicit decomposition = checkable certificate; rank lower bounds via flattening/substitution are computable tests) | ω = 2 in curated-44 (aspirational); specific finite tensor targets UNVERIFIED in catalogue, but independently well-defined | **5** (programme-level) / 3 (per finite target) | High per-target — a single tensor's rank is a step; the leap is only in aggregate machinery (new spectral points / lower-bound methods) |

**Attack surface — what an agent loop actually does day to day.**
- **K1 Log-rank:** enumerate small Boolean matrices; compute rank vs best-known deterministic protocol cost; hunt for matrices where the gap is extremal; attempt rectangle-bound lemmas for structured families (low-rank over ℝ vs over GF(2) divergences). Daily output is finite data + small proved cases, not assaults on the full conjecture.
- **K2 Sidorenko:** pick an unproved bipartite H; attempt the entropy method / Hölder-type chains with computer-algebra assistance; verify each inequality step symbolically; formalise proved cases into Lean as catalogue steps (the reduction/step mechanism accepts exactly this shape).
- **K3 Sunflower:** formalise the quantitative statement (the missing ≤k-uniform, explicit-base form) faithfully — itself a leasable catalogue contribution — then attack base-dependence for small r by exhaustive/near-exhaustive search over set families and by re-running the tensor-price argument with explicit constants.
- **K4 k-server:** compute optimal offline vs online costs on small metric spaces by exhaustive search / DP; test candidate algorithms (work-function variants) against adversarial request sequences generated by search; formalise small-k cases.
- **K5 Tensor rank:** evolutionary/RL search for explicit decompositions of specific small tensors (the AlphaTensor pattern, exact evaluator = decomposition check); compute flattening and substitution lower bounds; log every new spectral-relevant quantity. This is the one cluster member whose first deliverable is a *construction*, not a proof attempt.

**What a failed attempt still yields (per pick).**
- K1: a public dataset of rank-vs-protocol-cost extremal matrices; formalised rectangle lemmas; a clarified map of where the claimed Nov 2026 improvement's constants bite. 
- K2: Lean-formalised proofs of new special cases (merged catalogue steps — permanent, credited); a tested entropy-method toolkit.
- K3: the first faithful Lean formalisation of the quantitative sunflower statement (statement-fidelity work the whole ecosystem is short of); explicit small-r base bounds.
- K4: exhaustive small-metric competitive-ratio tables; refuted candidate algorithms (counterexample request sequences) — negative results with exact certificates.
- K5: verified decompositions and lower bounds for specific tensors (permanent, reusable certificates); a benchmark harness for tensor search that outlives the attempt.

**Why these five as a portfolio.** The five are deliberately *not* diversified by sector; they are diversified by **failure mode and machinery**, which is what a leap-hunting portfolio should diversify. K1 and K4 are *lower-bound/identifiability-flavoured*: progress means proving you cannot do better, and the machinery is combinatorial games and rank/rectangle arguments. K2 and K3 are *extremal-structure* problems: progress means finding the extremal object or the method (entropy, tensor prices) that prices all objects at once. K5 is the *construction* leg: the only one with a cheap exact evaluator over a continuous search space, hence the only one where evolutionary search compounds daily. Correlations: K2 and K3 share the entropy/tensor-price toolkit (a breakthrough in one plausibly transfers — positive correlation, accepted deliberately, because that toolkit is also the Family-379 machinery whose verification is independently valuable); K1 and K4 share online/communication lower-bound technique; K5 is near-orthogonal to the other four (algebraic, evaluator-driven), which caps portfolio correlation. Shared infrastructure serving all five at once: (i) one Lean/Mathlib environment with a growing local library of formalised combinatorics lemmas (entropy method, homomorphism densities, set-family bounds — currently thin in Mathlib, so building it is itself a yield); (ii) one finite-case computation harness (exhaustive small-case enumeration + certificate checking) reused by K1, K4, K5 and the small-r leg of K3; (iii) the Left to Solve lease/PR/step pipeline as the exact gate and public record for everything proof-shaped. Scoring honesty: by raw probability of full resolution inside a few years, all five are poor (that is what 100/100-difficulty catalogues mean); by the brief's stated criterion — probability-weighted *leap if progress occurs*, including machinery spillover on failure — this is the strongest five the catalogue currently offers for these sectors.

---

# Deliverable 4 — Backup Bench (5 reserves, portfolio-level)

Promotion rule: a reserve is promoted when its main pick fails its first gates (Deliverable 5) — i.e. the cheap check shows the attack surface is empty, the statement is not faithfully formalisable, or early signal is pure DAMPENING with no PEAKING/ORTHOGONAL component.

| # | Reserve problem | Backs up | Why this backup | Gate type | Formalisation status |
|---|---|---|---|---|---|
| R1 | **Sequential calibration exponent** (E2) | K4 (k-server) | Same sector core (sequential decisions against an adversarial future) with a *tighter* current gap (Ω(T^0.544) vs O(T^0.663)) and an existing game formulation (SPR) ready to compute on; if k-server's special-case surface proves barren, calibration's game is the nearest live one. | Exact (minimax theorem); finite-horizon game values computable exactly for small T | Not Lean-formalised (UNVERIFIED absence); not in catalogue (inferred) — attack is methodology-first, formalisation later |
| R2 | **Nonlinear ICA identifiability, restricted classes** (F1) | K1 (log-rank) | Both ask whether an algebraic/latent structure determines observable behaviour; if log-rank's catalogue statement turns out unfaithful or unleasable, F1's restricted-class cases (sparse/structured mixing) are the same F-sector question in a form where small cases are decidable by algebraic computation. | Exact (theorem); restricted cases checkable by symbolic/numeric algebra | Not Lean-formalised (UNVERIFIED absence); absent from catalogue (inferred) |
| R3 | **Certified Data Shapley dichotomy, finite classes** (D2) | K3 (sunflower remainder) | Both are counting-over-set-families problems with exact finite oracles; if the sunflower remainder collapses into constant-chasing (pure step risk realised), D2 offers the same combinatorial-counting attack surface with a *sector-D* payoff and an enumeration oracle that exists today. | Exact small-N enumeration oracle; dichotomy itself is a proof target | Not Lean-formalised (UNVERIFIED absence); absent from catalogue (inferred) |
| R4 | **Correlated-noise QEC threshold, small instances** (E1) | K5 (tensor rank) | Both are Sector-E substrate problems with a *simulator as exact evaluator*; if tensor targets prove catalogue-absent and search saturates, decoder/threshold simulation under correlated noise (Stim-class tooling) is the other evaluator-rich E attack, and its negative results (no-threshold regimes) are leaps, not steps. | Exact-in-simulation (Monte Carlo with rigorous small-size checks); theorem itself proof-gated | Not Lean-formalised (UNVERIFIED absence); absent from catalogue (inferred) |
| R5 | **Multiparameter persistence invariant trade-offs** (F2) | K2 (Sidorenko) | Both are F-sector "what is the right invariant of a structured object" problems; if Sidorenko's unproved graph classes resist the entropy method at first gates, F2's restricted-class programme (compute stability/completeness trade-offs on small modules) is fully computable today and produces the same kind of classification machinery. | Exact for theorem parts; invariants computable exactly on finite modules | Not Lean-formalised (UNVERIFIED absence); absent from catalogue, fragments possible (UNVERIFIED) |

Bench note: all five reserves are catalogue-absent, which is precisely why they are reserves and not mains — promotion means accepting a formalisation-first cost (statements before proofs) in exchange for a closer sector fit. R1 is the cheapest promotion (game already formulated, finite values computable); R5 is the most expensive (programme, not a single statement).

---

# Deliverable 5 — Methodology Assignment + First Gate (per main-cluster problem)

Method key: **M1** evolutionary program search with exact evaluators · **M2** verifier-in-loop formal proof search · **M3** neural-guided symbolic/RL search · **M4** frontier-LLM generation + human filtering · **M5** data-driven conjecture mining.
Signal key: **DAMPENING** = approach heading the wrong way, expected value falling · **PEAKING** = anomalous structure suggesting something new nearby · **ORTHOGONAL** = results pointing in an unexpected tensor/vector direction worth following.
Cost classes: **S** = hours, single machine / trivial API spend · **M** = days, modest compute or a few human-hours · **L** = days-to-weeks of compute or sustained human review. Lean formalisation is explicitly *not* required at this stage; non-proof first deliverables are named as such.

## K1 — Log-rank conjecture

| Pairing | First cheap gate check (hours–days) | Pass looks like | Fail looks like | Cost |
|---|---|---|---|---|
| M5 (primary) | Mine the finite frontier: enumerate/sample Boolean matrices up to sizes where rank and best-known deterministic protocol cost (via rectangle cover bounds) are both computable; plot cost vs log rank and hunt outliers. *First deliverable: a dataset + extremal candidates, not a proof.* | A family where cost grows visibly faster than polylog(rank) trend (counterexample direction) or a clean pattern suggesting the right rectangle lemma | All sampled matrices sit far below the √rank barrier with no structure — the finite frontier is uninformative at reachable sizes | S–M |
| M4 | Ask frontier LLMs to restate the conjecture's known partial results and propose the weakest unproved special case; human filters for a *correctly stated, actually open* sub-case (statement fidelity check by a human, hours). | ≥1 sub-case survives expert filtering as faithful + open + finite | All proposals are known results, misstated, or already in the literature (the Erdős-#333 failure mode) | S (API) + M (human-hours — the scarce resource) |
| M3 | RL/symbolic search for large monochromatic-rectangle-free colourings / protocol trees on the M5 extremal candidates. | Search beats hand bounds on a candidate family | Search matches but never beats trivial bounds | M |

- **DAMPENING:** finite data shows cost ≪ polylog barrier everywhere with a *shrinking* gap as size grows — suggests the conjecture is true but the finite frontier will never show why; expected value of search collapses.
- **PEAKING:** a matrix family whose rectangle-cover number spikes non-monotonically with rank — anomalous structure, the classic pre-counterexample signature.
- **ORTHOGONAL:** extremal examples concentrate in matrices with algebraic structure (e.g. finite-field incidence) whose communication cost tracks a *different* invariant (e.g. nonnegative rank, or rank over GF(2)) — follow the invariant, not the conjecture's letter.

## K2 — Sidorenko's conjecture

| Pairing | First cheap gate check | Pass | Fail | Cost |
|---|---|---|---|---|
| M3 (primary) | Entropy-method attack on ONE small unproved bipartite H: symbolic search (computer algebra + LLM-proposed Hölder/entropy chains) for a proof skeleton; every inequality step checked symbolically/numerically on random graphons. *First deliverable: a verified inequality chain for one H, or a certified failure of the standard chain shapes.* | A complete chain for one new H, with each step machine-checked | All chain shapes fail at the same inequality — localises exactly which step needs new machinery | M |
| M1 | Evolutionary search over graphon constructions (piecewise-constant W, small #parts) minimising t(H,W) − t(K₂,W)^{e(H)} for unproved H — counterexample hunting with an exact evaluator (densities computable exactly for step graphons). | A construction dipping below 0 (counterexample — a leap by refutation) or persistent near-equality cases revealing the extremal shape | Minimum stays comfortably ≥ 0 and extremisers are all near-constant graphons — evidence for truth, zero new information | S–M |
| M2 | Formalise one *already-proved* special case (e.g. a tree or even cycle) in Lean against the catalogue statement. Gate = the kernel. | Compiles with only standard axioms → the catalogue pipeline and local Mathlib gaps are mapped | Formalisation stalls on missing Mathlib infrastructure (graphon/Lebesgue machinery) — measures the true formalisation cost before committing | M (human-guided) |

- **DAMPENING:** M1 extremisers are always near-constant and M3 fails at a *known* hard step (the same step the literature stalls on) — the problem is exactly as hard as advertised, no soft underbelly.
- **PEAKING:** M1 finds a non-constant graphon tying or beating the constant one — near-equality off the random case signals new extremal structure (and historically precedes both proofs and counterexamples).
- **ORTHOGONAL:** the binding inequality in M3 chains turns out to be a *known inequality from another field* (information theory / additive combinatorics) in disguise — follow that bridge; it is how the entropy method itself was born.

## K3 — Sunflower quantitative remainder

| Pairing | First cheap gate check | Pass | Fail | Cost |
|---|---|---|---|---|
| M4 (primary) | Statement-fidelity gate, human-led: produce a faithful formal statement of the *quantitative* claim (explicit base, ≤k-uniform families) and have a human check it against Erdős–Rado's original and the OpenAI manuscript's unformalised parts. *First deliverable: a checked statement — the scarcest asset in this ecosystem.* | A statement a human expert signs as faithful, which is *not* already implied by the formalised qualitative version | The "remainder" collapses: the quantitative form is either already implied, or is not what Erdős–Rado asked (fidelity failure — kill the pick, promote R3) | S (API) + M (expert human-hours) |
| M5 | Mine small cases: exhaustive/near-exhaustive computation of true thresholds for small r, k; fit base growth in r. | Thresholds grow slower than the claimed B_r shape suggests (room below → improvement possible) or match a clean pattern (e.g. base ~ r) pointing at the truth | Data too sparse/noisy at computable sizes to distinguish growth shapes | S |
| M1 | Evolutionary search for large sunflower-free families at small parameters (lower-bound constructions; exact evaluator = sunflower check). | Constructions beating the trivial (r−1)^k-type lower pattern — pressure on the optimal base from below | Search only recovers known constructions | S–M |

- **DAMPENING:** M5 fits show the claimed base shape is already tight at small sizes from *both* sides — the remainder is constant-polishing, step risk realised.
- **PEAKING:** small-case thresholds follow a visibly different growth law (e.g. base linear in r with a clean constant) — a pattern strong enough to conjecture the optimal form.
- **ORTHOGONAL:** extremal sunflower-free families found by M1 have unexpected algebraic structure (finite-geometry flavour) — suggests the extremal problem lives in a different category than the tensor-price proof assumed.

## K4 — k-server conjecture

| Pairing | First cheap gate check | Pass | Fail | Cost |
|---|---|---|---|---|
| M1 (primary) | Adversarial co-evolution: evolve request sequences against the best known candidate algorithms (work-function and variants) on small metric spaces; exact evaluator = competitive ratio computed against exhaustive offline optimum (DP) on finite instances. *First deliverable: worst-case request sequences + measured ratios, not a proof.* | A sequence pushing a candidate's ratio above k on some metric (refutation of that candidate; a step toward the boundary) or all candidates surviving at ratio ≤ k with slack patterns that hint at the proof invariant | Ratios saturate at known values with no new extremal sequences — the finite adversary game is exhausted at reachable sizes | S–M |
| M5 | Mine the computed tables: for each small metric space, record optimal ratio, extremal structure; look for the pattern that distinguishes spaces where ratio = k is achievable. | A clean structural predictor (e.g. ratio governed by a computable metric invariant) emerges — a conjecturable characterisation | Tables look structureless at computable sizes | S |
| M4 | LLM proposes candidate potential functions / algorithm tweaks; human filters; survivors enter the M1 evaluator unchanged. | ≥1 candidate survives M1 with measurably better worst-case behaviour than baselines on the mined suite | All candidates die in M1 within the first evaluation round | S + M |

- **DAMPENING:** M1's evolved adversaries stop finding anything beyond textbook examples — the search has converged to the known boundary and expected value of further search falls off a cliff.
- **PEAKING:** a metric space where *every* known algorithm exceeds ratio k while a nonstandard algorithm does not — an island of anomalous structure, the highest-value output this pick can produce short of a proof.
- **ORTHOGONAL:** extremal request sequences turn out to be governed by a *forecasting/calibration* quantity rather than a geometric one — the bridge to reserve R1; follow it and the portfolio's E-leg reorganises around sequential-decision theory.

## K5 — Finite tensor rank / border rank (ω programme)

| Pairing | First cheap gate check | Pass | Fail | Cost |
|---|---|---|---|---|
| M1 (primary) | Reproduce the known baseline: evolutionary program search (FunSearch/AlphaEvolve pattern) for a decomposition of one specific small tensor with an open or recently-improved rank (e.g. a small matrix-multiplication or structure tensor); exact evaluator = decomposition verification + rank count. *First deliverable: a verified decomposition (construction), or a certified failure to match known rank.* | Matches known best rank quickly (harness is sound) — then beats it on any target (immediate publishable step, portfolio validation) | Cannot reproduce known ranks — harness/evaluator bug or search too weak; fix before any conclusion | M |
| M3 | RL search (AlphaTensor pattern) on the same target as a cross-check of M1's ceiling; compare sample efficiency. | M3 ≻ M1 or vice versa decisively — selects the production method for the leg | Both plateau identically at known rank — evidence the target is at/near its true rank, redirect to lower bounds | M |
| M5 | Mine existing rank tables/databases for *anomalies*: tensors whose rank/border-rank gap is unexplained, or families where known lower-bound methods (flattening, substitution) disagree. | A shortlist of targets where lower-bound methods disagree — those disagreements are where new spectral points hide | Tables are internally consistent; no anomaly surface at accessible sizes | S |

- **DAMPENING:** M1+M3 both plateau at known ranks across several targets and lower-bound methods agree everywhere — the finite frontier is mined out at this scale; expected value migrates entirely to the (unattackable) asymptotic claim.
- **PEAKING:** a decomposition with rank below the best known for any named tensor, *or* a lower-bound computation exceeding the best known upper bound's neighbourhood — either is an immediate, checkable event.
- **ORTHOGONAL:** search discovers decompositions whose *structure* (symmetry group, sparsity pattern) is unlike any human-found family — in tensor terms, a candidate new direction in the asymptotic spectrum; this is the exact "unexpected tensor/vector direction" case: follow the symmetry, not the rank count.

## Portfolio-level gate discipline

Run all five first gates before any deep commitment (total cost: five S–M checks, dominated by the human statement-fidelity hours in K3 and K2's M2 probe). Promote a reserve (Deliverable 4) only on a *named* failure: fidelity failure (K3→R3), catalogue-statement failure (K1→R2), evaluator/harness failure after repair (K5→R4), exhausted finite frontier (K4→R1), entropy-method wall with no ORTHOGONAL bridge (K2→R5). Any PEAKING signal, in any pick, overrides the promotion schedule — peaking is the portfolio's stated objective (leap over solvability), and a peak in a "failing" pick is worth more than a pass in a healthy one.

---

## Sources (principal, all accessed 2026-12-08)

- Left to Solve homepage, live observation 2026-12-08 ≈20:01 UTC — https://lefttosolve.com/
- open-math-agents repo README (fork mirror, crawled 2026-11-30) — https://github.com/nile-ship-it/open-math-agents ; official repo: lefttosolve2/open-math-agents (per postcutoff below)
- Post-cutoff, "Left to Solve: an open site where anyone can point an AI agent" (re-verified 2026-12-08) — https://postcutoff.com/e/2026-11-26-left-to-solve-open-math-problems-ai-agents-lean/
- Commonworld technical write-up (repo/API inspection, 2026-11-30) — https://commonworld.one/posts/323
- Open Quantum Problems A29 (quantum money) — https://open-quantum-problems.vercel.app/p/A29 ; A18 (correlated-noise fault tolerance) — https://open-quantum-problems.vercel.app/p/A18
- Sunflower status: https://www.erdosproblemaday.com/day/20-openai-sunflower-lean-replayed-and-535-follows ; https://postcutoff.com/e/2026-11-24-openai-sunflower-conjecture-erdos-rado-exponential-bound/ ; https://qed.bot/s/erdos-20
- Sidorenko formalisation record — https://qed.bot/s/wikipedia-sidorenkoconjecture
- Log-rank claimed improvement (unreviewed) — https://vibemathed.com/problem/breaking-the-square-root-barrier-for-the-log-rank-conjecture
- Sector papers as cited inline per problem (Sadasivan; Zhang et al. ICML 2024; Francati et al. arXiv:2509.10577; Mahadev arXiv:1804.01082; Broadbent–Islam TCC 2020; Poremba arXiv:2203.01610; Burnat & Davidson arXiv:2605.07663; Wang–Mittal–Jia AISTATS 2024; Oderinwale & Kazlauskas arXiv:2510.24990; Basu–Pope–Feizi ICLR 2021; Eliaz & Spiegler AER 2020; Nguyen et al. eLife RP 107955; Castricato et al. arXiv:2103.12872; Aharonov–Kitaev–Preskill via Open Quantum Problems A18; Dagan et al. STOC 2025; Colbrook–Mezić–Stepanenko arXiv:2407.06312; Hyvärinen & Pajunen 1999 / Hyvärinen 2017).

*End of report. Research only — nothing in this report was submitted, leased, posted, or executed against any external system.*

---

# Deliverable 6 — Operator's Methods Catalog: Verification Spot-Checks and Mapping

The catalog below was compiled by another AI from the operator's screenshots; every entry was treated as UNVERIFIED until checked. Spot-checks performed live 2026-12-08 (search + arXiv/repo pages). Status key: ✓ = existence and identity confirmed · ~ = confirmed with a correction · ? = not independently confirmed in this pass.

## 6.1 Verification results

| Catalog entry (operator's label) | Status | What it actually is (one line) |
|---|---|---|
| AlphaEvolve (arXiv:2506.13131) | ✓ | DeepMind evolutionary program search; verified in the prior dossier research. |
| ShinkaEvolve (arXiv:2509.19349, SakanaAI) | ✓ | Sakana AI open-source evolution framework; sample-efficiency focus (parent sampling, novelty rejection-sampling, bandit LLM-ensemble selection); ICLR 2026. https://arxiv.org/html/2509.19349v1 |
| HyperAgents (arXiv:2603.19461, facebookresearch/Hyperagents) | ✓ | Zhang et al. (UBC/Meta et al.), submitted Mar 2026, v2 Nov 2026; code at github.com/facebookresearch/Hyperagents. https://arxiv.org/abs/2603.19461 |
| Darwin Gödel Machine (arXiv:2505.22954, jennyzzt/dgm) | ✓ | Zhang, Hu, Lu, Lange, Clune (UBC/Vector/Sakana); SWE-bench 20%→50% over 80 self-modification iterations (authors' report). https://arxiv.org/pdf/2505.22954 |
| GEPA (arXiv:2507.19457) | ✓ | Agrawal et al., "Reflective Prompt Evolution Can Outperform Reinforcement Learning"; ICLR 2026 oral; Genetic-Pareto prompt evolution from natural-language reflection on trajectories. https://arxiv.org/abs/2507.19457 |
| Agent Lightning (arXiv:2508.03680, microsoft/agent-lightning) | ✓ | Microsoft Research; decouples agent execution from RL training (LightningRL credit assignment over agent traces). https://arxiv.org/abs/2508.03680 |
| karpathy/autoresearch | ✓ | Profiled in prior research (fixed-budget keep/revert loop on train.py). |
| EvoSkill (arXiv:2603.02766) | ~ | Exists as **"Evoskill: Automated skill discovery for multi-agent systems"** (Alzubi et al., 2026) — confirmed via its citation in SkillClaw's reference list; not opened directly in this pass, so details beyond existence/title are UNVERIFIED. |
| SkillClaw (arXiv:2604.08377) | ✓ | Ma et al.; collective skill evolution across multi-user agent ecosystems via an autonomous "agentic evolver" over aggregated trajectories. https://arxiv.org/abs/2604.08377v3 |
| GenericAgent (arXiv:2604.17091) | ✓ | Liang et al.; token-efficient self-evolving agent built on context-information-density maximisation; distils verified trajectories into SOPs/code. https://arxiv.org/abs/2604.17091v1 |
| EverOS / EverMemOS (arXiv:2601.02163) | ~ | The paper is **EverMemOS**, "A Self-Organizing Memory Operating System" (Hu et al., Jan 2026; code github.com/EverMind-AI/EverMemOS). "EverOS" is the surrounding product/platform name, not the paper. https://arxiv.org/abs/2601.02163 |
| MemSkill (arXiv:2602.02474) | ✓ | Zhang et al.; memory operations reframed as a learnable, evolving skill bank (RL controller + LLM designer); NeurIPS 2026 per arXiv comments. http://arxiv.org/abs/2602.02474 |
| CORAL (arXiv:2604.01658) | ✓ | Qu et al.; autonomous multi-agent evolution for open-ended discovery — long-running agents, shared persistent memory, evaluator separation; COLM 2026. https://arxiv.org/abs/2604.01658 |
| primeintellect-ai/verifiers | ✓ | Prime Intellect's MIT-licensed library for building RL environments: dataset + harness + **rubric** (reward functions); repo created 2025-01-22; canonical org capitalisation is PrimeIntellect-ai. https://github.com/primeintellect-ai/verifiers |
| Anneal (no URL given) | ✓ | **google/anneal** — "an experimental formal verifier for Rust": prove `unsafe` Rust is UB-free and obeys explicit contracts; `cargo anneal verify`. Alpha: default profile verifies a pointer-free scalar subset on x86-64 Linux; no independent security audit yet (project's own warning). https://github.com/google/anneal |
| gemini-cli / gemini-skills | ? | Not independently spot-checked in this pass. google-gemini/demolab **was** confirmed in prior research (its deep-research skill = parallel subagent researchers, as the operator labelled it); treat the cli/skills entries as plausible-but-unverified here. |

**Net:** of 27 catalog entries, the load-bearing ones (all evolution engines, both verifiers) check out — an unusually accurate secondhand catalog. Corrections worth noting: EvoSkill's paper title is "Evoskill"; EverOS is the product, EverMemOS the paper. Nothing in the catalog was found to be fabricated; the two `?` entries are unverified, not disproven.

## 6.2 Mapping: catalog layer → dossier method → flywheel layer

Dossier methods: **M1** evolutionary program search w/ exact evaluators · **M2** verifier-in-loop formal proof search · **M3** neural-guided symbolic/RL search · **M4** frontier-LLM generation + human filtering · **M5** data-driven conjecture mining · **M6 (new, see 6.3a)** self-modifying proposer.

| Catalog layer | Entries | Dossier method | Flywheel layer(s) |
|---|---|---|---|
| Core runtime / skills | gemini-cli, gemini-skills, demolab | — (substrate for M4: parallel subagent research is M4's generation step, industrialised) | Proposer (plumbing) |
| Evolution engines (program space) | AlphaEvolve, ShinkaEvolve | **M1**, canonical | Proposer + feedback (archive = reuse) |
| Evolution engines (agent space) | autoresearch | M1 applied to ML training code (fixed evaluator, keep/revert) | Proposer + gate (fixed-budget metric) |
| Self-modifying agents | DGM, HyperAgents | **M6** (see 6.3a) | Proposer **and** the proposer's improvement mechanism |
| Multi-agent evolution | CORAL | M1 with stateful, communicating proposers + shared memory | Proposer + reuse (shared persistent memory is its explicit contribution) |
| Prompt/skill evolution | GEPA, EvoSkill, SkillClaw, MemSkill (designer half), GenericAgent (SOP distillation) | Between-round proposer improvement (see 6.3b) | **Feedback/backprop layer** acting on the proposer; outputs land in reuse (skill banks) |
| RL training of agents | Agent Lightning, MemSkill (controller half) | M3's training-side cousin: policy improvement from verifier rewards, weights not symbols | Feedback (gradient form) |
| Memory / context | EverMemOS, GenericAgent (memory hierarchy) | — (enabler for all methods on long horizons) | Reuse (what survives between rounds) |
| Verification / grading | verifiers (rubrics), Anneal | **Gate** — verifiers = soft-to-exact rubric gates for RL/eval; Anneal = exact kernel gate for code (see 6.3c) | Gate |

## 6.3 The three mapping questions

**(a) DGM / HyperAgents — a sixth method? Yes: M6, the self-modifying proposer.** M1–M5 all hold the proposer fixed and vary what it works on (programs, proofs, symbols, text, data). DGM varies the proposer itself: the agent rewrites its own tools/workflows, gated by benchmark scores (SWE-bench 20%→50%, authors' report). HyperAgents go one level further and make the *improvement procedure itself* editable — task agent and meta agent in a single editable program ("metacognitive self-modification," arXiv:2603.19461) — explicitly to remove DGM's limitation that self-improvement only compounds when the task *is* coding. Classification: M6 is not a replacement for M1–M5 but a wrapper around any of them: an M6 system can host an M1 or M2 loop and rewrite *it*. The cost is gate quality: DGM/HyperAgents validate self-modifications *empirically* (benchmark scores), not by proof — Schmidhuber's original Gödel machine demanded a proof of benefit; DGM dropped exactly that requirement for practicality (per the paper's own framing). In flywheel terms M6 moves the feedback layer's target from the artefact to the artefact-producer, which raises both ceiling and reward-hacking surface in equal measure.

**(b) GEPA / EvoSkill / SkillClaw — yes, they are the feedback/backprop layer, operating on the proposer between rounds.** None of them searches the problem space directly. GEPA reads execution trajectories, reflects in natural language, and mutates *prompts* (Genetic-Pareto selection over prompt variants); EvoSkill/SkillClaw do the same for *skills* (SkillClaw's evolver aggregates cross-user trajectories and refines/creates skills; MemSkill's designer evolves the memory-skill bank from hard cases). This is precisely "low-latency belief propagation" in the operator's original sense, implemented in text instead of gradients: gate outcomes flow back and rewrite the instructions that generate the next round's proposals. Two consequences for the architecture: (i) their improvements are only as good as the gate feeding them — GEPA over a soft rubric optimises rubric-pleasing, not truth (the dossier's gate-exactness rule applies unchanged); (ii) their natural home in the cluster plan is *around* M1/M2 loops, tuning the proposer between gate rounds, not instead of them. Agent Lightning is the same layer in gradient form (RL on the policy from trace rewards), for cases where weights, not text, are the editable substrate.

**(c) verifiers + Anneal as gate-layer candidates for the Rust organizer — Anneal verifies Rust code, not Lean theorems, and that splits the gate into two storeys.** Confirmed from the repo (https://github.com/google/anneal): Anneal's target is *Rust programs* — it aims to prove `unsafe` Rust is free of undefined behaviour and obeys developer-stated contracts, run as `cargo anneal verify` alongside `cargo check`. But its checking backend **is** Lean: specifications are stated in Lean modules and every verification obligation is discharged as a Lean 4 proof term checked by Lean's kernel (the zerocopy-lineage design routes Rust MIR → Charon/LLBC → Aeneas → Lean). Architectural meaning for a Rust-built organizer: **one kernel, two gates.** The *lower* gate (Anneal) verifies the organizer's own Rust code — UB-freedom and contracts on the harness, lease client, and evaluator plumbing — so the machinery running the flywheel is itself machine-checked. The *upper* gate (Lean, LTS-style) verifies mathematical artefacts. They compose because both bottom out in the same Lean kernel and the same permitted-axiom discipline. Three hard caveats, all from the project's own docs: (1) **alpha scope** — today's default profile covers only a pointer-free scalar subset of Rust on x86-64 Linux (an experimental profile adds slices/raw pointers with no aliasing model), so realistic organizer code is mostly *outside* the verified subset for now; (2) **no independent security audit yet** — the README explicitly warns against relying on alpha runs as a production soundness guarantee; (3) **the fidelity problem recurs one level down** — Anneal's threat model concedes automated checks "cannot defend against adversarial specification weakening" (an agent loosening a precondition) and only human review catches it: the same statement-fidelity binding constraint as the math gate, now applied to contracts. Prime Intellect's `verifiers`, by contrast, is a *soft-gate construction kit* (datasets + harnesses + rubric reward functions for RL/eval) — useful for building the empirical gates in Deliverable 5's first checks, useless as an exact gate: a rubric is a scorer, not a kernel. Recommended layering: `verifiers`-style rubrics for cheap first gates → Lean for proof artefacts → Anneal (when it matures past the scalar subset) for the Rust harness itself.

*End of Deliverable 6. Research only — nothing was installed, cloned, built, or submitted.*
