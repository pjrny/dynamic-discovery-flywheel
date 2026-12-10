# Lean watch — passive subscription list (outside the loop)

**Seed built:** 2026-12-09. **Data:** `state/lean-watch.jsonl` (one JSON
object per repo). **Status:** seed list, bounded discovery — not an
exhaustive census of Lean work on pool entries.

## Purpose

Some of the pool's 600 conjectures have live Lean formalisation activity
elsewhere: statement banks, per-problem proof repos, and — the case that
matters — *claimed solutions*. The flywheel does no Lean work itself
(hard stop: Lean is lookups only). What it needs is early warning: if a
repo on this list publishes or updates a claimed solution to a pool
conjecture, that claim must pass a **statement-fidelity check** before
anyone treats it as a resolution — because the modern failure mode is
not a hidden `sorry`, it is a statement that was quietly weakened until
Lean would compile it (see the worked example in an internal audit report
(not included in this export), Part 1: the P-vs-NP repo whose headline theorem *assumed* the
Cook–Levin direction and its collapse bridge as hypotheses over an
uninstantiated cover).

## How the watch works

- **Passive.** The operator subscribes to / watches the repos in
  `state/lean-watch.jsonl` on GitHub. The watch itself does nothing:
  no polling inside the loop, no Lean builds, no state changes.
- **Trigger.** A GitHub notification from a watched repo — a release,
  a claimed-solution commit, a statement change — is the trigger. It
  queues a statement-fidelity check as an item for the **next loop
  batch**, where it is handled like any other external-claim event
  (cf. the K2 / family-161 watch). Nothing is checked synchronously
  and nothing in the pool changes on the strength of a notification.
- **Statement diffs count.** For the statement banks (formal-conjectures,
  Mathlib), an edit to a statement or a supporting definition is also a
  trigger: it can silently move the target every downstream proof is
  aiming at.

## The fidelity checklist (from the Part 1 audit)

For any claimed solution surfaced by this watch, in order:

1. **Read the headline theorem's signature, not the README.** Are the
   load-bearing implications *theorems*, or *arguments of the headline
   theorem*? Hypothesis-loading — assuming the hard direction (the
   bridge, the completeness step, the certificate) — is the primary
   gaming pattern.
2. **Uninstantiated structures.** Are the objects the theorem quantifies
   over ever constructed for the actual problem? A cover / witness /
   spectrum structure whose fields *are* the entire content, never
   instantiated, voids the claim.
3. **Stipulated functions.** Is any cost, runtime, density, or bound a
   *defined* function proved to have the needed property, rather than
   *derived* from the machine / object it purports to measure?
4. **Domain pre-filtering.** Does the statement quantify over instances
   pre-filtered by the predicate in question (e.g. a cover over
   *already-satisfiable* formulas)?
5. **`sorry` / axiom scan.** `sorry`, `admit`, custom `axiom`
   declarations carrying content (the CollatzLayerA pattern: the whole
   proof resting on two declared axioms), `native_decide` outside
   finite-check scope. Absence of `sorry` proves nothing by itself —
   items 1–4 are where claims actually die.
6. **Statement vs standard.** Compare the formal statement against the
   canonical formulation (formal-conjectures / Mathlib statement, or
   the literature), including encoding choices (e.g. unary encodings
   that weaken a polynomial-time claim) and scope exclusions declared
   in scope notes (e.g. a corollary that lives outside the Lean
   statement).

Verdicts use the house scale: REAL / REAL BUT DIFFERENT /
UNVERIFIABLE / GAMED STATEMENT, with the single most damning or
exonerating piece of evidence named.

## Seed coverage notes

- **Anchors:** google-deepmind/formal-conjectures (statement bank;
  verified statements for K2, K3, GT-20 and many more), Mathlib
  (substrate + the canonical `RiemannHypothesis` for NT-01),
  openai/math (claimed solutions incl. the K2 counterexample and the
  tensor-spectrum family behind K5's programme).
- **Per-problem repos:** TenChallenges (Sid(r) ladder: K2, ERD-27/28/29),
  a proved-cases Sidorenko repo, Svyable/100 (K2, GT-01 comparators),
  silverdavi/lonely-runner (GT-20 finite frontier, with an explicitly
  hypothesis-carrying frontier stack), three Collatz repos for NT-39 —
  one honest partial-results baseline and two claimed resolutions in
  opposite directions, both flagged.
- **Alpöge cluster:** lsernau/grh-lean (condensed GRH proof; statement
  is Mathlib's own — the positive control for the checklist) and
  nasqret/riemann-rev (independent status dashboard) for NT-01.
  Alpöge's abc *statements* live on alpo.ge with a Hugging Face mirror
  (`nielsr/alpoge-lean-statements`) — not a GitHub repo, so they are
  recorded here rather than in the jsonl; NT-22's GitHub-side watch is
  b-mehta/ABC-Exceptions (exceptional-set bound, no abc claim).
- **Known gaps in this seed:** no dedicated Lean repo found for K1
  (log-rank), K4 (k-server — no formalisation anywhere, per pool note),
  or a tensor-rank proof repo for K5 (statement-level work only, via
  formal-conjectures / ChironTheCentaur). The Ellenberg–Gijswijt cap-set
  formalisation (FIN-18-adjacent) is Lean-3-era under the lean-forward
  project site; a canonical GitHub repo URL was not verified in this
  pass, so it is deliberately *not* in the jsonl — unverified leads do
  not enter the watchlist.
- **Maintenance:** additions follow the same rule as this seed — repo
  page verified to exist, pool mapping stated only where checked,
  `pool_ids` left empty with the reason in `covers` when the link is
  adjacency rather than coverage.
