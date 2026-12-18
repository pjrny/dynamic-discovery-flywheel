# Blind audit, structural matching and trade proposals

From this module run `node --test tests/blind.test.mjs` with Node 24. The example in [blind-fixture.mjs](engine/blind-fixture.mjs) generates every input in memory. It exercises one candidate, with no model or research data.

```js
import { blindFixture } from './engine/blind-fixture.mjs'
import { blindPacket, checkProposal, scoreBridge } from './engine/blind.mjs'

const f = blindFixture()
const a = checkProposal('A', blindPacket('A', f.context), f.auditProposal)
const b = checkProposal('B', blindPacket('B', f.context), f.bridgeProposal)
const gate = scoreBridge(f.context, a, b, f.policy)
const trade = checkProposal('C', blindPacket('C', f.context, gate), f.cProposal)
```

All replies keep `UNTRUSTED_PROPOSAL`. No reply changes a premise, starts an experiment, awards a grade or writes a ledger.

## Trust boundary

The host prepares a fresh anonymous surface and freezes its scoring policy before collecting replies. The policy contains the canonical SHA-256 of that surface. The context contains the surface and the canonical SHA-256 of the policy. Both digests use the shared [canonical encoder](../df-session/canonical.mjs). Only the host sees the policy, its evidence, the numeric receipt returned by `scoreReceipt(gate)` and the mapping to the underlying work.

A digest checks consistency. The caller must authenticate the frozen policy, maintain unique handles within each study, retain request and reply provenance and establish the control's independence. A caller with authority to substitute both digests could substitute a different experiment. Avoid recycling handles across runs. Accept provider replies through the role runner's strict parser.

| Role | Packet | Deterministic limits |
| --- | --- | --- |
| A, adversarial audit | Anonymous topology, parameter slots, cycle entries, missing tests, unresolved premises and contradiction count | Cycles or contradictions require reingestion. Untested premises, missing tests and uncertain or collapsed rewrites prevent scoring. |
| B, structural match | Typed node handles and witnessed paths in the local neighborhood, with scalar distance | One suggestion or abstention. A missing link or a control suggestion remains advisory. Only a bridge between like subjects through a common tested prerequisite is eligible here. |
| C, trade proposal | One eligible pair with its map, state, defect, control and allowable swap handles | An empty trade list or one depth-one change to a single premise or one to two distinct parameters. |

The engine accepts at most 64 nodes, 128 edges and 20 proposed neighbors of one target. Each neighbor has at most one witness, keeping the count below the 32-witness ceiling. Competing paths to one pair cause a hold. Duplicate edges, repeated source entries, reused map or inverse handles and duplicate object or parameter handles are rejected. The handle format is a typed prefix and 12 lowercase hex digits. The host must check collisions against its full private mapping before export. A syntax check cannot detect two upstream concepts already merged into one token.

The controller verifies packet identity in memory. A copied packet, serialized gate or caller-supplied score cannot authorize C. Restarting requires recomputation against the frozen inputs. No prompt receives the score, hidden labels, control results from another arm or a previous role's prose.

## Exact calculation

The [host engine](engine/blind.mjs) implements two separate v2 specifications. Neither accepts a missing value or chooses a default profile. Nonnegative inputs are reduced `n/d` strings with a positive denominator and at most 18 digits per component. Products and sums use BigInt and retain exact denominators. For example the minimum alignment test is `5n ≥ 3d`. There is no population denominator, score averaging or four-place rounding.

Both profiles use target vector `u` and supplier vector `v`, indexed from zero in the order friction, vacuity, chain risk, maturity, rigor and two-key support. Each coordinate, distance `D`, loss `L` and alignment `M` lies in the unit interval. A tautology veto, failed composition or alignment below 3/5 terminates the gate before scoring. The equations below apply only after that gate.

| Pinned profile | Directed complementarity | Energy |
| --- | --- | --- |
| `report-v2` | Σᵢⱼ uᵢ Wᵢⱼ vⱼ | αL + βP + γu₁ − δD |
| `wave-v2` | (2u₀ + u₁/2 + 3u₂/2)(v₃ + v₄ + v₅) | 1 − E + 3L/2 + u₂ − 2MD |

The report formulation follows the v2 role playbook §2.4. The host supplies the full nonnegative six-by-six matrix, four positive weights and provenance cost `P`. These choices are explicit because the specification leaves the calibration open. The wave formulation follows the separate v2 orchestration example and requires explanatory delta `E` in the unit interval. Its arithmetic has a different distance term. Do not pool scores across profiles. The later concave objective is outside these profiles.

The generated report case yields complementarity `7/12` and energy `-124/105`. The alternative wave fixture yields `37/16` and `1/4`. These are arithmetic checks only.

## Supported evidence

The host verifies the forward map on a supplied finite diagram by checking that every source element reaches the same prerequisite value through either path. Both legs must distinguish at least two values. This prevents matching by cardinality alone. State 1 supports a directional map with strict partial loss. State 2 requires a theorem flag, a distinct named inverse and both finite round trips. R3a additionally requires zero loss. The gate rejects zero complementarity and requires a tested target control that does not also test the supplier.

This is a bounded structural check. It cannot establish the truth of a theorem, infer independence from labels, recover missing evidence, validate general adjunctions or derive a scientific score. A full semantic audit, loopy belief propagation and cross-scope ranking remain outside this module. The host retains responsibility for those claims.

## Ordering comparable proposals

Pass one to twenty issued tickets to `rankBridges` on the coordinator. It requires the same surface, target, audit, defect, control, target leg, demand vector and scoring policy. Repeated sources and incompatible scopes are held. Each group has the same exact energy and complementarity. Lower energy comes first, with higher complementarity breaking energy ties. Exact ties stay grouped. The host can present one eligible ticket to C at a time. Never send the ranking or other candidates to that role.
