# Choosing a Flywheel architecture

[Independent Python rebuild](python/README.md) · [Kimi overlay and Gemini workbench proposals](proposals/README.md) · [Spreadsheet review](../../modules/df-workbook/README.md)

[Field guide](../index.md) · [Compatibility](../../compatibility/README.md) · [Run evidence](../../results/README.md)

Start by deciding who may see an outcome. A shared queue is useful for cooperation. An independent comparison needs separate queues and a later, read-only join.

| Design | Inputs and outputs | Available here | Remaining boundary |
|---|---|---|---|
| Original DFv1 | Pool plus exact controls → gate records and derived beliefs | [Original commitments](../governance-v2-enacted.md), [family map](../cluster-map.md) and [harness](../../harness/README.md) | Preserve event-time rules and unknowns. Evaluator coverage varies. |
| Joint | Checked events → constrained scheduling hints | [Relay fixtures](../../extensions/df-relay/README.md) and retrospective nine-neighbour routing in [research 44](../../ledger/research-44/README.md) | The fixtures demonstrate software behavior. They cannot measure scientific improvement. |
| Solo | A separate policy orders independent work and submits results for checking | [Scheduling prototype](../../extensions/df-lab/redesign/README.md), retrospective weighted-centroid routing and bounded comparisons | The separate three-prediction pilot missed all three. A blind model trial would require new independent receipts. |
| Portable | Typed tasks → structured responses checked by the coordinator | [Software package](../../portable/README.md) and retrospective multinomial naïve Bayes routing | The routing comparison loaded no language model. Model eligibility and local device state are separate. |
| Modular application | Immutable inputs → role adapters → transactional record and derived reports | Interface pattern below | Alternative implementations need compatibility fixtures before exchanging scores. |
| Cloud evaluation | Approved inputs → limited provider adapter → checked counts → read-only reports | [Public reliability ledger](../../ledger/cloud-open-runs/README.md) and [error vocabulary](../../ledger/cloud-open-runs/ERRORS.md) | Historical synthetic evaluation. No provider credentials, activated scheduler or private report service in this guide. |

## Common role boundaries

| Role | May read | May return |
|---|---|---|
| Subject reviewer | Authorized source text, version, citation and unresolved question | Scoped evidence with explicit limits |
| Blind router | Opaque handles and the minimum permitted structure | Route or abstention |
| Proposer | Assigned statement, approved assumptions and remaining budget | Candidate plus method and resource receipt |
| Verifier | Frozen inputs, candidate and independent controls | Check result, mismatch or hold |
| Adjudicator and ledger writer | Governed review record and prior event keys | Append-only disposition with evidence reference |
| Reporting process | Released fields only | Aggregate counts and permitted links |

A single installation can implement multiple roles. Separate contexts and outputs, preserve one writer, and never treat repeated responses from the same source as independent corroboration. An application-level boundary cannot guarantee isolation from a hostile process.

### Independent comparison

Freeze the roster, method, evaluator, budget, assumptions, metric and unlock condition. Assign unrelated opaque handles. Exclude earlier outcomes, scores, hidden identifiers and links to reports. Compare only after all required commitments and permitted unlock. A missing or withdrawn arm stays visible. The [sparse enrollment examples](../../extensions/df-sparse/README.md) illustrate the accounting.

### Cooperative execution

Use a checked event only for a matching case, stage, profile, method, measurement and coverage. Keep the source receipt and a dependency edge. A permitted hint can change order or chunk width while preserving the exact target and scoring. On disagreement retain both readings. Block duplicate, withdrawn, malformed or stale hints. Unrelated jobs can continue within their own limits.

Count each reservation once, including in-flight work. Stop new dispatch at a shared hard cap, retain the checked prefix and mark the run incomplete. A retry consumes effort even when it produces no new evidence. A throttle, failed control and mathematical negative require separate statuses. See [recovery examples](../../extensions/df-recovery/README.md).

### Other integration patterns

A spreadsheet can accept reviewed status rows, a graph client can review a redacted dependency structure, and a separate workbench can propose changes to a versioned registry. Treat these as design options. Support requires a defined schema, authority, visibility, source provenance, conflict handling and a passing fixture for each interface. No agreement across third-party products or implementations is assumed.
