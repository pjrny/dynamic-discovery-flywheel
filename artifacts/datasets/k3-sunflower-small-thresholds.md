# K3-P2 — true sunflower thresholds, smallest cases (B2, 2026-12-08)

Computed by exhaustive enumeration over all families of 2-subsets of [n].

| r | k | universe | max sunflower-free family | example | Erdos-Rado bound |
|---|---|----------|---------------------------|---------|------------------|
| 3 | 2 | [5] | 5 | C5 (5-cycle) | 8 |
| 3 | 2 | [6] | 6 | two disjoint triangles | 8 |

Structural note (why n=6 already gives the global value for (3,2)): in a
3-sunflower-free family of edges, a 3-sunflower is exactly a star K1,3
(core = centre) or a 3-matching (empty core). So the family has maximum
degree <= 2 and matching number <= 2. Case analysis: at most two
edge-bearing components; the maxima are C5 (5) for one component and
triangle + triangle (6) for two. Hence f(3,2) = 6 exactly, against the
Erdos-Rado upper bound 2! * 2^2 = 8. Brute force on [6] confirms no
7-edge family exists on 6 vertices.

Reading: the dataset landed and the smallest case is now exact — but this
is the *trivial end* of the quantitative question (k=2 is not where the
base growth lives). No growth-law signal yet. B4 reading: FLAT.
