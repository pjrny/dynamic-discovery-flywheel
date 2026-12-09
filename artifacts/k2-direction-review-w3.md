# K2 direction review — the family-161 Sidorenko counterexample claim (W3-B1)

**Batch:** W3-B1 (Week 3, top of queue per the operations log). **Nature of this
review:** internal and preparatory ONLY. It reviews *our aim*, not the
claim's validity. The claim's truth is being settled by external entities
(specialist referees, the community); we wait on them. Nothing in this
document re-aims, re-scores, or re-scopes any K2 path. K2's existing
paths continue at their current aim.

## (a) Status of the claim, and what would settle it

**The claim.** openai/math family 161 (manuscript dated 2026-09-23,
released 2026-10-06): for H = incidence graph of 22 triples on 13 points
(35 vertices, 66 edges, sides 13 and 22), there exists a finite simple
graph G with t(H,G) < t(K₂,G)^66. The same manuscript claims the pattern
also disproves the Skokan–Thoma forcing conjecture at one density; that
second claim has **no Lean statement** and is not covered by any check.

**Mechanical status (strong, and not the bottleneck).** Three
independent third-party Comparator re-runs accept the Lean proof of the
main statement: MathVet, "comparator-sandboxed-pass" (2026-10-08);
Toledo cert-machine, "CERTIFIED" with the independent nanoda kernel
(2026-10-10); McBurnett, "accepted" (2026-10-11, 349 s kernel check).
Statement fidelity of the *main* claim: MathVet assesses the encoded
statement as expressing a faithful Sidorenko counterexample
(homomorphism counts include non-injective maps; edgeDensity = 2e/n² =
t(K₂,G)); Toledo's "NARROWER — DECLARED" label concerns the
forcing-conjecture sentence, not the counterexample statement.

**What is NOT settled.**
1. **No specialist review of the paper exists** (checked 2026-12-08:
   explainers and the Prove2Me mission page both record community review
   as pending; "no specialist review of the paper has been published").
2. **The host graph is not explicit.** The paper proves G exists (host
   built from matrices over a large prime; its size is not stated).
   There is therefore no finite object a third party can simply
   recompute — independent verification means refereeing the existence
   argument, which is human work.
3. **No clean independent Lean rebuild / transitive axiom audit** has
   been recorded (the JSP catalogue's review note flags both as not yet
   performed in its update).

**Settling evidence — what we are waiting on, in order of decisiveness:**
(i) a specialist referee report (or equivalent public expert scrutiny)
on the paper's host-existence construction; (ii) an independent Lean
rebuild with a transitive axiom audit of `OAI.SidorenkoCounterexample.main`;
(iii) continued absence of a fidelity objection to the main statement
(the forcing-claim fidelity gap does not bear on Sidorenko). Until (i)
or (ii) lands, the claim's status for our purposes is: **mechanically
re-checked, statement-faithful on the main claim, community-unreviewed.**

## (b) The two branches

**Branch S — the claim stands.** Sidorenko's conjecture is false in
general. Sid(r) (the conjecture restricted to bipartite H with both
sides ≤ r) is then: true for r ≤ 4 (classical), refuted for r ≥ 22
(this H has sides 13 and 22), open for 5 ≤ r ≤ 21. K2's live question
becomes the **Sid(r) threshold**. K_{5,5}\C_{10} (sides 5, 5; 15 edges)
is the smallest single open pattern and the Sid(5) boundary case. Our
existing K2 assets re-point without waste: P1 already targets
K_{5,5}\C_{10}; P2's evaluator is exactly the instrument counterexample
hunting at small r needs; P3's tree case stays true and becomes a
positive-class building block; P4's failure atlas becomes a boundary
map. A pre-drafted re-aimed path set for this branch is in §(c) —
**draft only, not instantiated, not scored.**

**Branch F — the claim falls.** (E.g. a fidelity gap in the main
statement surfaces, or the host-existence argument breaks under
refereeing.) The original K2 aim is restored unchanged: P1–P4 continue
as scoped, K_{5,5}\C_{10} returns to "smallest open pattern of an open
conjecture", and the episode is filed into P4's failure atlas as a
statement-fidelity cautionary case. Cost of having prepared: this one
document. No path was re-scoped in anticipation, so nothing needs
unwinding.

**Either way:** the tree case (P3's target) is unaffected, and P1's
target H is the pivotal object in both branches. That is why P1's
authorised micro-probe (W3-B4) proceeds at the current aim regardless of
branch.

## (c) Pre-drafted re-aimed K2 path set — Branch S ONLY (DRAFT)

*Not instantiated in `problems/K2-sidorenko/paths/`, not scored, no
beliefs attached. Exists so that a future operator decision to re-aim is a
copy-edit, not a design session.*

- **K2-P1′ (M3) — Sid(5) flagship.** Entropy/Hölder chain attack on
  K_{5,5}\C_{10}, unchanged from P1's current sub-target; in Branch S it
  is re-labelled from "smallest open pattern" to "threshold boundary
  case", and its obstruction map (W2-B3) carries over verbatim.
- **K2-P2′ (M1) — small-r counterexample hunting.** Evolutionary search
  over finite hosts and step graphons for violations at sides
  r = 5, 6, 7, 8 (patterns beyond K_{5,5}\C_{10}), reusing P2's exact
  evaluator; a single verified violation at any r < 22 moves the
  threshold and is a PEAKING-class artefact by construction.
- **K2-P3′ (M2) — boundary formalisation (deferred class).** Transport
  of the r = 22 refutation and the classical r ≤ 4 positive results
  into the registry's homCount encoding, so the threshold statement
  itself becomes a catalogue object. Lookup-class only until funded;
  no Lean written under current rules.
- **K2-P4′ (M5) — Sid(r) boundary atlas.** Extend the failure atlas
  into a classification of known Sidorenko classes by side size and
  proof method, aimed at guessing where in 5 ≤ r ≤ 21 the transition
  lives (e.g. whether it tracks a structural parameter like H's
  bipartition imbalance — the refuting H is lopsided, 13 vs 22).
- **K2-P5′ (M6) — locked.** Unchanged rule: M6 stays locked until a
  host path completes a full gate cycle; a branch change does not
  unlock it.

## Decision interface

The re-aim decision needs exactly one external trigger (settling
evidence (i) or (ii) above) plus a operator decision. Until both exist,
this review is the whole of our response to the event: prepared, not
acted on.

**Scoring:** none — this is a direction-review artefact, not a scored
cycle of any path (same treatment as the event itself in W2: logged
unscored, no belief update, no freeze).
