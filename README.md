# Discovery Flywheel

[**Start here**](docs/index.md) · [Compare designs](docs/architectures/README.md) · [Browse runs](results/README.md) · [Check two examples](packs/README.md) · [Offline tools](extensions/README.md)

**600 original cases · 416 IDs with native readings · 2 later bounded examples.** The [execution index](reports/evidence-fw-2026-12-09-r2/README.md) distinguishes saved output from reports and unexecuted rows. The three software adapters routed the same 600 cases. Their scores describe historical classification. No independent AI ranking or new scientific grade follows.

For a read-only check with Python 3.12, run this from the repository root.

~~~text
python -I -B -S tools/check_public_evidence.py
~~~

[Open cloud runs and daily reliability counts](ledger/cloud-open-runs/README.md) | [Ledger guide](ledger/README.md)

A governed, evaluator-first framework for running AI agents against open
mathematical problems — built so that the system's *governance* is the
product: exact evaluators before claims, controls before scoring, calibrated
gates, honest negative results, and hard stops that no reading of the results
can override.

The framework runs a continuous loop over a pool of open problems. Agents
propose and compute; **exact evaluators** (not model judgement) decide what a
result is worth; every claim is graded, logged, and reproducible from a
committed script. To date the loop has produced **no discovery claims** — and
this repository says so plainly, because a discovery pipeline that cannot
report "nothing yet, and here is the calibrated evidence" is not trustworthy
when it eventually reports something.

## Architecture

```
pool (600 problems) → evaluator-family clusters → gate ladder (G0→G3)
   → signals (FLAT / DAMPENING / PEAKING / ORTHOGONAL)
   → Bayesian belief state (shared posterior) → governance layer
   → next batch (never a restart)
```

- **Pool** (`pool/pool.jsonl`) — 600 open problems with triage tiers
  (A: sweep-ready, B: evaluator-buildable cheaply, C: desk-watch), difficulty
  classes, and sector tags. Two harvest batches of 300, deduplicated, with
  per-area provenance kept in `pool/expansion/`.
- **Clusters** (`pool/clusters.jsonl`, `docs/cluster-map.md`) — the pool
  grouped by *evaluator family* (SIEVE, ENUM, OPT, ALG, SIM, SDP, DESK, …),
  so one verified evaluator serves a whole family and a family's pattern is
  itself evidence.
- **Gates** — G0 quick exact checks → G1 first real attempt → G2 sustained
  attempt → G3 proof-grade. Controls must pass before any reading is scored;
  every number in every artefact comes from a full run of a committed script.
- **Signals & beliefs** — per-path Bayesian posteriors coupled to a
  problem-level fertility posterior; signal classes FLAT, DAMPENING,
  PEAKING FLAG (10⁻²), PEAKING CONFIRMED (10⁻³), ORTHOGONAL. A confirmed peak
  freezes the run and escalates to a human.
- **Governance** (`docs/governance-v2-enacted.md`) — family-pattern
  assumptions with SPRT spot-checks, predictor–actor calibration scoring,
  prune-value rewards for well-evidenced negative verdicts (RETIRED, never
  deleted; a sibling success resurrects a retired entry), gate "personalities"
  whose calibration is tracked, and exactly six hard top-level parameters.

## Methods

| Slot | Method | Status |
|---|---|---|
| M1 | Evolutionary program search with exact evaluators | In use |
| M2 | Verifier-in-loop formal proof search (Lean kernel as anchor) | Gate layer; lookups only under current hard stops |
| M3 | Neural-guided symbolic / RL search | Pattern adopted; GPU-deferred |
| M4 | Frontier-LLM generation + human filtering | In use |
| M5 | Data-driven conjecture mining | In use |
| M6 | Self-modifying proposer | **Locked** — requires a completed host gate cycle, a sandbox, and explicit operator approval |
| M7 | E-graph rule synthesis (evaluator-side only) | Active |

Adopted components: EBBI bandit allocation/pruning, dual-evaluator
disagreement detection, witness-first spend ordering, Clarabel (SDP) with SCS
as an independent cross-check. Full cards: `methods/README.md`, `methods/M7.md`.

## The problem cluster and the bench

Five deep-work problems (each with five attack paths in `problems/`):
**K1** log-rank conjecture · **K2** Sidorenko's conjecture ·
**K3** quantitative sunflower bounds · **K4** k-server conjecture ·
**K5** finite tensor-rank targets. A five-problem bench (calibration,
nonlinear ICA, certified Shapley, small-instance QEC, multiparameter
persistence) sits in `bench/` as reserves and instrumentation.

## Results so far (honest summary)

All runs to date: **$0 external spend**, small piecemeal batches.

- **Weeks 1–4** (`artifacts/program-summary-w1-w4.md`) — evaluators built and
  calibrated against proved/classical controls for all five cluster problems;
  exact values computed where the gate allowed (e.g. sunflower thresholds
  f(3,2)=6, f(4,2)=10, f(3,3)=12 on [8], 14 on [9]). No internal non-FLAT
  readings; controls repeatedly caught the system's own errors before scoring.
- **Expanded Cycle 1** (`artifacts/signal-map-expanded-cycle1.md`) — 67 pool
  entries scored (q: 41 × 0.5, 26 × 0.25); internal non-FLAT rate 0/67.
- **Quick Sweep of 600** (`artifacts/quick-sweep-600-report.md`) — all 600
  entries carry a verdict: **CONTINUE 125 · PARK 191 · RETIRE 33 · DESK 174**,
  416/600 scored at G0, 60 bandit second looks — **zero non-FLAT readings,
  zero PEAKING flags**. The yield was a triaged map, calibrated evaluators,
  and two statement-fidelity corrections in the pool itself.
- One external event is tracked, not claimed: an external claimed
  counterexample to Sidorenko's conjecture (K2), monitored under a
  pre-registered trigger; the framework does not re-aim on unverified
  external claims.

**The framework's claim is the governance, not discoveries.** If a future
cycle produces a PEAKING CONFIRMED reading, the ledgers in `state/` are where
it will appear first, with the control evidence attached.

## Hard stops (and why they exist)

- **No G3 / proof-grade work on open conjectures** under standing rules —
  escalation requires a promote-band score held through a full G2 cycle, a
  PEAKING CONFIRMED trigger, a human statement-fidelity review, and explicit
  operator approval. Eligibility never authorises action.
- **No M6** (self-modifying proposer) — the failure mode it guards against is
  a system quietly rewriting its own search to please its own metrics.
- **Human statement-fidelity review is never automated** — the binding
  constraint in every run so far was not proof search but whether the
  formal statement actually says what the problem says.
- **Controls before scoring; full-run artefacts only** — a number that did
  not come from a full run of a committed script does not enter the record.
- **A loop-review trigger** — four consecutive cycles with no non-FLAT
  readings, no verdict changes, and no improvement in the learning metrics
  pause the loop for a human decision. FLAT is a result; *uninformative* is
  a stop condition.

## Running a cycle

1. Triage new problems into `pool/pool.jsonl` (schema in `pool/README.md`)
   and assign evaluator families (`pool/clusters.jsonl`).
2. For each family: build or reuse the exact evaluator, run its **control
   set** (known/proved cases) — a family whose evaluator fails controls is
   blocked, not scored.
3. Run G0 checks at a fixed small budget per entry; let the bandit layer
   allocate second looks; grade with q ∈ {0, 0.25, 0.5, 0.8, 1.0}.
4. Update beliefs with `harness/belief_updater.py` / `harness/pool_updater.py`;
   append results, signals, and costs to the ledgers in `state/`.
5. Apply governance: assumption spot-checks, calibration scoring, verdicts
   (CONTINUE / PARK / RETIRE with reasons). Commit after each batch.

Design documents for every layer are in `docs/`; the research audits that
shaped the method list are in `docs/research/` with provenance intact.

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Design documents: phase designs, cost addendum, expansion plan, meta-metric spec, NB batch design, governance design + enacted rules, cluster map |
| `docs/research/` | The sector-problem study and the method-corpus audit that produced the method list |
| `methods/` | Method cards and adapter slots (M1–M5, M7; M6 locked) |
| `pool/` | The 600-problem pool, clusters, provenance, per-cluster sweep results |
| `problems/`, `bench/` | The five cluster problems (statement, paths, results) and the bench |
| `harness/` | Belief/pool updaters, NB batch runners, SDP smoke test |
| `artifacts/` | Run artefacts: signal maps, programme summaries, sweep reports, evaluator scripts and datasets |
| `state/` | The published ledgers: results, signals, costs, beliefs, gate standings |
| `EXPORT-MANIFEST.md` | What this public edition includes/excludes vs the private working repo, and the scrub rules for future exports |

## Cite / fork

Fork freely under the MIT License (see `LICENSE`). If you use the framework
or the pool in published work, please cite this repository and the relevant
design document (e.g. "Discovery Flywheel: a governed evaluator-first
discovery loop, public edition 2026-12"). Snapshot exports from the private
working repository follow the allowlist in `EXPORT-MANIFEST.md`; results
land here as periodic snapshots, not a live mirror.

## License

MIT — see `LICENSE`.
