# Evidence checks for small finite records

Use Python 3.11 or later with its standard library. Extract both Python files to the same directory. Run this command there.

```sh
python -I -B test_checks.py
```

The test prints counts for 12 positive controls, 59 expected rejections and three paired comparisons. No input files, model, network service, solver, library install or account is required. A check raises ValueError if a required condition fails. Treat malformed input and exceptions as holds.

These functions are small components for a trusted verifier. The caller supplies the precommitted specification independently of the proposed result. A caller accepting a new limit from a returning agent cannot detect scope drift. The functions provide no authenticity or timing guarantees.

| Function | Checks | Limit |
|---|---|---|
| endpoint | An ordered subset of positive even values respects a declared open or closed upper endpoint | No absence or first occurrence claim |
| good_reduction | Short Weierstrass discriminant at a prime greater than three | Apply before accumulating either counts or moments |
| offsets | A derived integer tuple omits a residue class for every prime at most its size | Existence of a tuple cannot establish minimality |
| prefix_error | Ordered pair sums with diagonal, including the zero prefix index, on a fixed integer grid | Returns the exact peak error and the grid length for normalization |
| sign_pair | Converts a signed count difference and rational displayed density to counts and the reverse convention | Uses exact fractions and ties-to-even rounding |
| first_positions | Positions, reported support and the unique compatible sum for an initial symbol of one | Assumes all symbols are listed and exact decimal rounding. Does not verify the sequence |
| finite_word | Supplied binary string avoids two equal separated blocks of the form u v u, with nonempty substitutions and gap | Up to 64 symbols. Gives a feasible example only |
| connected | Traversal of an undirected simple graph with increasing vertex pairs | No cycle, optimality or census guarantee |
| cyclic_maps | Count maps to a cyclic group using canonical invariant factors and free rank | The caller establishes those invariants separately |
| equicorrelation | Spectrum extrema and determinant for unit diagonal and equal real off-diagonal entries | Matrix control only. Arbitrary complex phases require separate evidence |
| axis | Distinguishes a fixed-size growth slice from a common-time saturated size slice | A regime label requires separate evidence |
| split | Evaluation sample IDs are absent from every recorded training epoch | The caller binds the complete epoch count and immutable evaluation set. ID checks cannot detect duplicate content or shared sources |

### Two ways to make a false comparison

A small three-point matrix can have a zero minimum eigenvalue while its entrywise magnitude has a positive minimum. A numerical threshold on the second object does not certify the first. Likewise, disjoint training and evaluation sets in the final epoch can hide earlier exposure. Keep the statistic, representation, sample identities and complete history with the private coordinator.

Only synthetic controls are included. The module cannot start a job, inspect project histories, assign grades or update a ledger.
