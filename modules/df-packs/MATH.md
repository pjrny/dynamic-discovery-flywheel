# Finite arithmetic controls

[The module](math-controls.mjs) checks a closed set of five synthetic fixture
pairs. Use Node 24 and run `node --test test-math.mjs` in this directory.
The [tests](test-math.mjs) have no dependencies outside the standard library.

~~~js
import { mathSpec, checkMath } from './math-controls.mjs';
const { controls } = mathSpec();
const receipt = checkMath('graphon', controls.graphon);
~~~

`positive: true` means the valid input passed. `negative: true` means the
planted failure was rejected. Both are required for `PASS`. Use plain JSON.
The checker requires structural equality with the entire original fixture
before running fixed arithmetic. Changing either side, adding a field,
substituting an equivalent answer or supplying an unknown name returns
`CONTROL_FAIL`. Each call to `mathSpec()` supplies a fresh copy.

| Control | Valid case | Planted failure | Scope |
| --- | --- | --- | --- |
| sieve | Primes in 1 through 16 | Includes 9 | Divisibility by 2 and 3 suffices only in the fixed interval used here. |
| enum | Eight four-bit words avoid adjacent ones | Claims nine | Visits all 16 words. |
| alg | 2/3 + 1/6 = 5/6 | Claims 4/6 | Integer cross products with positive denominators. |
| graphon | Equal-block cycle ratio 1.0016 | Ratio 1.00050625 | The synthetic screen requires at least 1.0014. |
| sdp | Symmetric matrix with diagonal 1 and 4 and off-diagonal 2 | Reducing 4 to 3 gives determinant −1 | Only the two-by-two positive semidefinite condition. No optimization or dual certificate. |

The graphon fixture evaluates all 16 assignments of four cycle vertices to
two equally weighted blocks. It compares cycle density divided by the fourth
power of edge density to 10014/10000 using integer products. Both examples
have a ratio above one. The screen uses a historical calibration level as a
fixed software test. It establishes no universal floor, anomaly or variance
criterion. It does not reconstruct the historical scan.

## Routing and assumptions

The twelve defaults describe a possible measurement class. ENUM, SIEVE, ALG
and DP use discrete checks. OPT can mix objectives and exact certificates.
GRAPHON, SIM, SDP, QEC and TDA default to statistics. DESK remains observation
only. OTHER also stays desk-only here because the family supplies no measurement
contract. Resolve ambiguous cases with a pinned evaluator-specific profile
before any use. A class never supplies an evaluator, completeness tag or score.

The proposed finite scope has two separate children for exact exclusion and
exact dual evidence. Parent links record lineage. No premise is inherited
automatically, and historical assumptions remain unresolved.

## Reference guards

`backprop.references` contains inert repository-relative document paths and
SHA-256 pins. A curator must verify the release, path containment, absence
of links and exact bytes before consulting a document. Hold missing or changed
references. This checker never resolves or executes paths.

- K4 covers typed transcription only. No search or automatic mutation is enabled.
- K3 witness review remains a mandatory fidelity hold, including after a passing control.
- RT-2 supplies a reconstruction calibration reference only.
- M7 rational grammar proposals require separate exact checks. No rewriting or proof execution is enabled.

These fixtures cannot certify a research evaluator or admit a result. Scope,
statement fidelity, independent replay and all applicable governance checks
remain separate.
