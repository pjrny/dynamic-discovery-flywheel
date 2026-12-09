# Methods — adapter slots (per phase2-design §5.5)

| Slot | Tool / pattern | Status |
|---|---|---|
| M1 engine | ShinkaEvolve (Sakana) | Verified; not yet integrated |
| M1 pattern reference | AlphaEvolve | Verified but closed; pattern only |
| M2 exact gate | Lean kernel + Comparator (`lake comparator`, Lean v4.35.0+) + nanoda | Verified; certification anchor |
| M2 throughput | Leaner (batch re-validation), leanopt fork | Verified with caveats (addendum §1); throughput only, never the trust anchor |
| M2 fidelity pre-filter | Beyond Compilation dual-judge protocol (compile + two cross-family judges ≥9/10, ~90% human agreement, conservative) | Verified as a protocol; needs two model families to run for real |
| M2 review durability | ProofPatch receipt/fingerprint pattern | Concept adopted into state-file practice; binary is a research prototype. Recall caveat: probes catch only ~5–8% — durability, not detection |
| M3 | AlphaTensor-pattern RL | Pattern only; GPU-gated, deferred |
| M4 plumbing | demolab deep-research skill pattern | Verified in Phase 1 research |
| M5 | Direct table/dataset mining (Week 1: hand-rolled Python) | In use |
| M6 slot | Darwin Gödel Machine, HyperAgents | Verified; LOCKED until host path completes a full gate cycle; sandbox + own budget cap. Corpus-2's "Recursive Self-Optimization Runtime" is M6 under a new name — also LOCKED (see M7.md) |
| M7 rule synthesis | egg / Enumo / CCLemma pattern (equality saturation) | ACTIVE in rotating list (operator approval 2026-12-08); EVALUATOR-SIDE ONLY — see M7.md. NO Lean integration: the corpus's "locks under Lean 4 nodes" claim is rejected as fiction |
| SDP solver of record | Clarabel 0.11.1 (Apache-2.0), direct Python API, no CVXPY | INSTALLED 2026-12-09 (Governance V2 D1) in repo-local venv `.venv-sdp/`; smoke test `harness/clarabel_smoke.py` PASS. Bootstrap-shaped entries stay shadow-scoped (D5); fallback = exact shadows |
| SDP cross-check solver | SCS 3.3.2 (MIT) | INSTALLED 2026-12-09 (D2), same venv; independent second evaluator for d_H-style disagreement checks on SDP outcomes only — never the certification solver |
| Governance layer | Governance V2 (D1–D20): family assumptions + SPRT spot-checks, predictor–actor scoring, prune-value rewards, bias profiles | ENACTED 2026-12-09 — operating rules in `docs/governance-v2-enacted.md`; design rationale in `docs/governance-solver-design.md` |
| Coordination component | EBBI max-std allocation + Beta-quantile prune (γ = 2.5%, random-injection safeguard) | Adopted 2026-12-08 (corpus-2 audit); matched-budget a/b trial = batch NB-1 |
| Signal detector | d_H-style dual-evaluator disagreement | Adopted 2026-12-08; scored detector, precision measured controls-first in NB-2 |
| Spend ordering | Witness-first ladders (Bicycle Race pattern) | Adopted 2026-12-08; formalised in NB-3 |
| Process rule | GE-DSL transcription lesson (expose hidden parameters before evolving) | Adopted 2026-12-08; pilot = NB-4 (transcription only; MAP-Elites evolution NOT approved) |
| Feedback layer | GEPA (prompt evolution); EvoSkill / SkillClaw (skill evolution) | Verified; add when reuse becomes the bottleneck |
| Memory / reuse | EverMemOS / EverOS; MemSkill | Verified (naming: EverMemOS = paper, EverOS = product) |
| Soft-gate construction | Prime Intellect `verifiers` (rubrics) | Verified; a scorer, never an exact gate |
| NOT plannable | LeanTrail (no primary source found); HumanLean (research demo, no released tool); gemini-cli / gemini-skills (unverified) | Do not design dependencies on these |
