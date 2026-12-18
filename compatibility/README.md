# Versions and compatibility

[Field guide](../docs/index.md) · [Native exchange](../docs/ledger-exchange.md) · [Pack contract](../packs/README.md)

A release binding joins independent versioned records. Governance specifies what evidence is eligible. A registry defines what a token means. A compatibility decision states which records a particular implementation was tested with. None silently upgrades the others.

## Public sources

| Record | Scope | Permitted inference |
|---|---|---|
| [DFv1 edition](../EXPORT-MANIFEST.md) and [enacted governance](../docs/governance-v2-enacted.md) | Historical snapshot | Read the native ledgers against their event-time rules where known |
| [Cluster assignments](../pool/clusters.jsonl) | Snapshot of evaluator families | Route by the recorded family. A new finite check leaves the prior label intact |
| [Structural registry](../extensions/df-lab/taxonomy/registry.json) | structural/finite 1.0.0, generated fixtures only | Typed structural relations. No automatic scientific mapping |
| [Fixture compatibility table](../extensions/df-lab/frameworks/compatibility.json) | Pinned development inputs | Only the named implementation and controls in their stated scope |
| [Public evidence pack](../packs/finite-44/manifest.json) | Retrospective report verification | Check recorded arithmetic and references. No grade, promotion or scientific compatibility claim |

## Before comparing two events

1. Resolve each namespace, version and content digest. Require separate pins for framework, architecture, governance, rubric, taxonomy, registry, mapping, assumptions, method, evaluator, controls, data and runtime. If a required historical pin is absent, keep it null. A new binding for an old report describes the reader, not the original execution.
2. Compare problem, exact statement, stage, scope, measurement, controls, exposure and budget. A matching family or version string cannot override a governance or digest difference.
3. Classify the particular combination as tested, incompatible or unverified and record the evidence. A different axiom profile can support a separately labeled sensitivity study. It cannot silently join a same-premise comparison.
4. Exchange the [native nine fields](../docs/ledger-exchange.md) unchanged, with optional run_count. Keep scope, versions and dependencies in a separate receipt. A referenced report alone cannot satisfy the runnable-script requirement. Keep internal accounting separate.

## Directional mapping contract

A mapping records source and target namespace, version, axis, token, definitions, direction, evidence reference, reviewer rationale and optional calibrated confidence. Use a separate crosswalk revision. Leave confidence null without calibration.

| Relation of source to target | Meaning |
|---|---|
| exact | Same definition, units and population in the declared scope |
| broader | Every target instance satisfies the source definition, but the reverse fails |
| narrower | Every source instance satisfies the target definition, but the reverse fails |
| overlap | Some shared instances and exceptions in both directions |
| conflict | Definitions or required conditions contradict one another |
| unknown | No reviewed determination, insufficient context or missing premise |

Only explicit reviewed equivalence in scope can support a lossless translation. Preserve both raw values and all unresolved labels. A branch extension should pin its parent digest and add new terms locally until a reviewed revision exists. Historical KILL is read as RETIRED under [section 5](../docs/governance-v2-enacted.md) while preserving the original spelling. An absent reading has no such mapping to FLAT.

The [public profile](../packs/finite-44/context.json) and [negative tests](../tests/test_public_evidence.py) illustrate how a changed policy, missing premise or conflicting namespace blocks a match.
