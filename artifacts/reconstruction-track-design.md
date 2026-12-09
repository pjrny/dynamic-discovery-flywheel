# Reconstruction track (R-track) — design

**Idea (user, 2026-12-08).** Take a result that is already *solved* and
re-derive it by a deliberately different method, inside the same flywheel:
the gate is binary and free (the result is known true — a route either
reaches it or it doesn't), so 100% of the information produced is about
the *route*. If a route is structurally different, the lemmas invented
along it are new machinery, and new machinery is the programme's actual
prize — the historical pattern (dossier §12) is that branches spawn when
a forced detour invents a language other problems then speak. The
Sidorenko lesson cuts the other way too: our one ORTHOGONAL reading in
Weeks 1–4 was *found*, not made. The R-track is the attempt to make
orthogonal movement a designed event instead of an accident.

**Verdict up front: not a distraction — but it is a different instrument
from the pool, and it must be scored differently.** A pool entry produces
a reading about an open problem. An R-track attempt produces a *route*,
scored by its novelty and by what transfers. Treating it "just like any
other conjecture" would waste its one advantage (a free binary gate) and
hide its one real risk (memorisation theatre — an agent reciting the
classical proof in paraphrase). The design below is built around those
two facts.

## 1. Selection criteria (applied)

A candidate must satisfy all four:

1. **Foundational** — other results depend on it, so a new route's lemmas
   have somewhere to transfer *to*.
2. **Long / analytic classical proof** — enough internal structure that a
   structurally different route is conceivable; one-page proofs have no
   room to be different in an interesting way.
3. **Formalised statement available** — the target statement exists in
   Lean (Mathlib / formal-papers corpus), so the kernel can gate the
   endpoint and the dependency graph can be extracted mechanically.
4. **Route is measurable despite fame** — every candidate here is famous,
   so quarantine-by-ignorance is meaningless for the *statement* and
   weak for the *proof*. The design therefore does not pretend the agent
   hasn't "seen" the classical proof. It measures the route in a formal
   dependency graph (§3), where paraphrase doesn't help: reciting the
   classical argument produces the classical graph, and scores ~0.

## 2. Candidates (4)

### RT-1 — Prime Number Theorem
- **Classical routes (two, both baselines).** (a) Complex-analytic:
  ζ(s) nonvanishing on Re s = 1 + Tauberian theorem (Newman/Wiener–Ikehara
  form). (b) Elementary: Selberg's symmetry formula + sieve-style
  convolution estimates (Selberg–Erdős). PNT is formalised in Lean
  (PrimeNumberTheoremAnd project, merged toward Mathlib), so both the
  statement and at least one route's dependency graph are extractable.
- **Why this one.** Two genuinely different classical routes already
  exist, which calibrates the novelty metric: the graph distance between
  route (a) and route (b) is the scale for "structurally different."
  A third route (e.g. via the programme's own tensor-price/spectral
  language, or via probabilistic/entropy methods) is conceivable and
  would be unmistakable in the graph.
- **Transfer surface.** Chebyshev-type bounds, summatory-function
  lemmas, Tauberian variants → pool NT slice (NT-57, NT-58, ERD-17).

### RT-2 — Quadratic reciprocity
- **Classical routes (many — the richest baseline).** Gauss's lemma
  route; Eisenstein's lattice-point route; Zolotarev's permutation-sign
  route; Gauss-sums route. The theorem is in Mathlib.
- **Why this one.** It is the calibration candidate: with ≥4 known
  distinct routes, it tests whether the route-novelty metric separates
  genuinely different arguments (it must rank Zolotarev far from Gauss's
  lemma, and a paraphrase of Gauss's lemma at ~0). If the metric fails
  here, the track stops before it spends on RT-1/RT-4 — this candidate
  is the track's own control case, in the programme's control-first
  tradition.
- **Transfer surface.** Character-sum and permutation-parity lemmas →
  pool NT slice (NT-49, NT-50 statistics evaluators), ERD-18 zero-sum
  constants.

### RT-3 — Central Limit Theorem via Stein's method
- **Classical route.** Characteristic functions + Lévy continuity
  (the route formalised in Mathlib's probability library).
- **The aimed detour.** Stein's method (exchangeable pairs / zero-bias):
  a genuinely different, younger machinery that proves CLT-type results
  *with rates* and under dependence — things the classical route does
  not give. This is the candidate where the detour is most likely to
  produce lemmas the programme actually wants.
- **Transfer surface.** Stein-type concentration/coupling lemmas →
  R1 (calibration — distributional approximation is its substrate),
  D4 (certified attribution error bounds), F3 (sequential detection
  under distributional approximation), E3.
- **Quarantine note.** Stein's method is itself published machinery;
  the attempt is a *re-derivation of the formalised CLT statement*
  through it, with the route graph compared against the Lévy route's
  graph. Using a named modern method is allowed — the novelty measured
  is route-vs-classical-route, not route-vs-all-human-knowledge. (If a
  route turns out to be *nobody's* method, that is a PEAKING-class
  event and is handled by the standing rules.)

### RT-4 — Dirichlet's theorem on primes in arithmetic progressions
- **Classical route.** Dirichlet L-functions, nonvanishing of L(1, χ),
  orthogonality of characters (formalised in Mathlib).
- **The aimed detour.** Selberg's elementary proof (1949) exists but is
  far less canonical in formal corpora; alternatively a sieve-first
  route. Long, analytic, foundational for the whole NT slice.
- **Transfer surface.** Character-sum estimates, L-function-free
  counting lemmas → NT-58 (levels of distribution), NT-49/NT-50,
  ERD-17.

## 3. Protocol

- **Quarantine.** The attempting agent receives: the formalised
  statement, the definitions it depends on, and general library access
  *excluding* the target theorem and its known proof dependency cone
  (mechanically: the import/dependency closure of the existing
  formalisation is blocklisted in the attempt's environment). The agent
  may use any lemma *outside* that cone. Breach detection is automatic:
  if the attempt's dependency graph intersects the blocklisted cone
  beyond the statement's own definitions, the attempt is void.
- **Gate (binary).** The attempt's Lean development compiles against the
  pinned statement with the programme's standard axiom discipline (only
  propext / Classical.choice / Quot.sound; no `sorry`). Reached the
  known-true result, or it didn't. No partial credit at the gate —
  partial credit lives in the transfer log (§4).
- **Route-novelty metric (primary).** Let G_new be the attempt's lemma
  dependency graph (nodes = lemmas used/proved, edges = dependency) and
  G_classical the corresponding graph of the existing formalisation
  (per classical route, where several exist). Novelty =
  `1 − |shared lemma mass| / |G_new lemma mass|`, with lemma mass
  weighted by downstream fan-out in Mathlib (a shared triviality costs
  less than a shared load-bearing lemma). Report per classical route;
  the headline number is novelty vs the *closest* classical route.
  Calibration: RT-2's known routes must score mutually distant and a
  paraphrase control must score < 0.1, or the metric is rejected.
- **Compression differential (secondary).** Ratio of proof sizes
  (tactic-state steps / term size) new vs classical. A much shorter
  route is interesting even at moderate graph novelty; a much longer
  one is a warning that the "new" route is the old one with scaffolding.
- **Scoring inside the flywheel.** An R-track attempt is a scored cycle
  with its own rubric [PARAM, proposed]: q = 0 with no verified new
  lemma; q = 0.5 for verified new lemmas that don't yet reach the
  endpoint (the localised-obstruction analogue); q = 0.8 for reaching
  the endpoint at novelty < 0.3 (a real but conservative route);
  q = 1.0 reserved for reaching the endpoint at novelty ≥ 0.3. These
  feed a *separate* beliefs ledger — R-track scores never mix with pool
  path scores, because the events are not commensurable.

## 4. The transfer log — the track's primary prize

Every verified lemma proved inside an attempt that is **not** in the
classical cone is written to `artifacts/lemmas/` (the directory already
exists) with a transfer entry: statement, proof artefact, and a
*candidate target list* — pool/cluster/bench entries whose evaluators or
obstruction maps the lemma plausibly serves (compiled from the pool's
`note`/`sweep_mode` fields and the problems' obstruction artefacts).
At each cycle compilation, transfer entries are checked against live
obstruction maps (e.g. K2-P3's S5/S6 analytic-layer gap, K3-P5's
petal-extraction locus): a lemma that lands on a named obstruction is a
**transfer event**, logged in `state/signals.jsonl` as signal
`TRANSFER` — the R-track's analogue of a PEAKING reading, and the event
the whole track exists to produce. An attempt that fails its gate but
logs a transfer event is a success by the track's own accounting, and
the compilation must say so in those words.

## 5. Cost shape and kill criteria

- **Shape.** Long-form background: at most **one attempt per candidate
  per week**, each attempt one S-class batch (the attempt is a bounded
  session: route sketch → formalisation of the route's first new lemmas
  → gate check on whatever is reached). Rotation: two candidates active
  per week, alternating (RT-2 first — it is the metric's control case;
  then RT-3, RT-1, RT-4). Sub-cap [PARAM, proposed]: R-track spend ≤ 5
  percentage points of the weekly allotment, inside the programme's
  standing 10–20% cap — it never competes with pool sweeps for the
  same week's core budget.
- **Kill criteria (per candidate).** (i) Two consecutive attempts with
  zero verified new lemmas (dependency-graph growth = 0) → park the
  candidate for the cycle. (ii) A quarantine breach → attempt void;
  a second breach on the same candidate → candidate killed (the cone
  cannot be sealed for it). (iii) Novelty < 0.1 on a *completed* route
  → the candidate is reclassified as a calibration artefact (kept for
  the metric, removed from rotation). (iv) The RT-2 metric-calibration
  failure (known routes not separated, or paraphrase control ≥ 0.1)
  kills the *track*, not just the candidate, pending a metric redesign
  — the track does not run on an uncalibrated novelty metric, for the
  same reason no Weeks 1–4 evaluator ran uncalibrated.
- **What the R-track never does.** It does not touch the deferred list:
  no Left to Solve interaction (its statements are already-formalised
  theorems, worked locally), no G3-on-open-problems by the back door
  (an R-track lemma that happens to bear on an open problem goes
  through the transfer log and the normal promotion rules, not straight
  into a cluster path).
