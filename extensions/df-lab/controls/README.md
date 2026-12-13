# Finite regression controls 1.0.0

Run from the directory containing `controls/` with Python 3.11 or newer. Only the standard library is needed. Both commands use generated arithmetic examples and print their results without writing any files.

```sh
python -B -m controls test
python -B -m controls demo
```

**24 tests cover seven failure modes.** They exercise local finite definitions. They cannot validate a separate implementation, classify an external result or establish a general theorem.

| Control | Exact comparison | Failure caught |
|---|---|---|
| Permutation patterns | For triples in position order, 132 requires `a < c < b`. The 231 predicate requires `c < a < b`. A separate routine sorts each triple to assign relative ranks. | Among the 24 permutations of length four, each predicate is true 10 times. They disagree on 12 individual rows. The sequence (1, 2, 4, 3) contains 132 only. Compare row membership before totals. |
| L-corner versus square | A corner has a lower-left point and positive equal steps up and right. The square also needs the upper-right point. Check membership again by bounding-box occupancy. | On all 512 subsets of a 3 × 3 grid, 216 contain a corner and 118 contain a full square. Substituting the square predicate misses 98 subsets. |
| Solver status | Minimize the number of distinct weights chosen from {1, 3, 4, 6} to reach a target. Enumerate all possibilities and check the witness. | Timeout, error, unknown and unrun stay unresolved. A missing optimum stays missing. Infeasibility requires explicit status and exhaustive confirmation. Zero is a valid optimum for target zero. |
| Sequence direction | Compare strict adjacent increases or decreases with an all-pairs oracle. | The sequence (1, 4, 3, 8) ends above its start but reverses between positions 1 and 2, using zero-based indices. Ties break strict monotonicity. |
| Range coverage | For each inclusive interval verify its length, all position-specific squares and the exact disjoint union. | Missing endpoints, internal holes, overlaps, out-of-domain points and incorrect values block completeness. A gap returns its missing positions. Malformed input raises `ValueError`. |
| Movement | Recompute squared error against zero on fixed ordered coordinates. Smaller is better. | A static label without both vectors yields no observation. The claim “flat” conflicts with an objective change from 25 to 16. Tied objectives may conceal different vectors. |
| Proxy scope | Compare the full vertex set and canonical undirected edges, then enumerate the maximum independent set. | Dropping a triangle edge changes the optimum from 1 to 2. Dropping another edge preserves 2 while changing the question. Both substitutions fail the scope check. |

[Predicate oracles](predicates.py) · [Evidence checks](evidence.py) · [Adversarial tests](test_controls.py)

The broader tests compare both permutation predicates on every permutation of lengths 3–6, both directions on all 256 four-term sequences over four digits, all 256 subsets of eight positions, and all 64 simple graphs on four vertices against a separate minimum vertex-cover oracle. The demo assigns no grade and admits no result.
