# K3-P5 — Where the constant blows up: obstruction map for the quantitative sunflower bound (G0, W3-B5)

**Method:** M3 leg, G0 desk form. Sub-target: re-run the tensor-price
argument with explicit constants and locate the blow-up. What a desk
pass can honestly deliver is the map of *where* the constant is lost
on each of the two live routes — the derivation itself is G1+ work.
Sources for the public record: Erdős Problems #20 (status page,
checked 2026-12-08); Bell–Chueluecha–Warnke, *Note on Sunflowers*
(2021); Rao, *Coding for Sunflowers* (2020). The price-route locus is
a structural reading of the formalism as documented in Phase 1
research, **not** a re-derivation of the manuscript — flagged as such.

## The quantitative state (verified)

Erdős–Rado: f(n,k) < c_k^n is the conjecture (Erdős Problem #20).
Record: **f(n,k) < (C·k·log n)^n** with the constant made explicit at
**C = 64** in Stoeckl's presentation of the Rao/BCW argument. The gap
to the conjecture is therefore exactly: one factor of log n in the
base, and a constant nobody believes is 64.

## Route 1 — spread/coding (ALWZ → Rao → BCW): blow-up localised to one lemma

The proof inducts on k via the **spread lemma**: an r-spread family
of size > r^k contains a sunflower. The record needs
r = Θ(k log n); the conjecture would follow from the same lemma at
r = O(k). Rao's own text flags this precisely: the spread lemma
"holds even when r = O(p)" is *possible* and would imply the
conjecture. So on this route the entire remaining difficulty —
constant and log factor alike — sits inside **one step: the
petal-extraction probability in the spread lemma's proof**, where a
random subset must contain one family set as a petal while avoiding
the others, and the union bound over the family's sets is what
forces the log n into r. Every other step of the argument is
constant-tight or nearly so (C = 64 is presentation slack, not
structural slack: it accumulates from the induction's case split,
not from a second lossy inequality).

## Route 2 — tensor price (the Nov 2026 qualitative claim): the constant is not large, it is absent

The price route (Phase 1: openai/math companion manuscripts claim
the qualitative conjecture via the Family-379 price formalism) has a
structurally different failure mode for *quantitative* purposes:

1. **Asymptotic definition.** A tensor price is a limsup-type
   quantity over tensor powers. An argument phrased in prices proves
   an asymptotic statement; extracting an explicit f(n,k) bound for
   fixed n requires an *effective rate* for the limsup, which the
   formalism does not carry. The blow-up locus is the
   limsup→finite-n conversion: not a big constant — no constant.
2. **Price comparison normalisation.** Where the argument compares
   the price of a disjoint-union (sunflower-free) tensor against the
   product of petal prices, the comparison is an inequality between
   asymptotic quantities; any finite-n shadow of it inherits the
   same non-effectivity, plus whatever slack the copying inequality
   carries — unquantified in the source formalism (structural
   reading, per the flag above).

## The map (deliverable)

| Route | Status | Blow-up locus | What an attack must do |
|---|---|---|---|
| Spread/coding | explicit, C = 64, one log n from the conjecture | the spread lemma's petal-extraction step (single inequality) | prove the spread lemma at r = O(k), or find the extraction argument that avoids the union bound |
| Tensor price | qualitative claim (Nov 2026, unrefereed) | the limsup→finite conversion; constant non-effective by construction | effectivise the price comparison — a new ingredient, not a computation |

The two loci are different in kind: Route 1's is a *quantitative
gap in one lemma of a refereed proof*; Route 2's is a *missing
effectivisation layer in an unrefereed formalism*. Any future K3
funding decision should not conflate them: Route 1 is where a
bounded attempt can bite; Route 2's quantitative remainder is a
research programme, not a gate-sized task.

**Scoring:** the path's named deliverable (explicit-constant
derivation *or obstruction map*) — obstruction map landed →
q = 0.5, w = 2 (G0). Reading: **FLAT** (no anomaly; the map sharpens
aim). First scored evidence on K3-P5; K3-P4 remains gated on the
human fidelity review, untouched by this pass.
