# Public Flywheel build history

A **build** is a particular implementation and set of options. A **run** is an execution with defined inputs, limits and evidence. A **registry** supplies definitions within its namespace. A software release can introduce several registries or leave them all alone. Keep these histories separate.

## Public implementation sequence

The first column identifies the introducing commit. The modules are additive. A release containing an earlier tool does not rewrite that tool's past runs.

| Commit | Build or layer | What was added |
|---|---|---|
| ea91f11 | Original DFv1 | [Original edition](../EXPORT-MANIFEST.md), 600 entries, 12 families, [Governance V2](governance-v2-enacted.md), completeness and margins |
| 6332a35 | Offline kit | [Public lab](../extensions/df-lab/VERSIONS.md), bounded review and scheduling tools |
| 5dc9c15 | Controller | [Local review](../modules/df-core/README.md) with original file commitments |
| a877ad1 | Package reader | [Portable packaging](../modules/df-packs/README.md) and cross-runtime verification |
| efcd86d | Coordinator | Sealed sessions and [encoding rules](../modules/df-session/ENCODING.md) |
| 0e6dedf | Policy adapters | [Variants](../modules/df-variants/README.md) for scheduling and conditional forks |
| f22b0d8 | Governance | [Decision tests](../modules/df-governance/PROMOTION.md) separate from original rules |
| 2e41916 | Domains | [Domain checks](../modules/df-domain/README.md) for input snapshots |
| 23f02e2 | Workspace | [Separate exports](../modules/df-workspace/README.md) for runners and builders |
| e0078ba | Kernel | [Receipts and replay](../modules/df-kernel/README.md) |
| 69199d3 | Gateway | [Role and budget controls](../modules/df-gateway/README.md) |
| 8194a53 | Overlays | [Intake, method and premise checks](../modules/df-overlays/README.md) |
| 30f5f52 | Workbook | [Historical reconstruction](../modules/df-workbook/README.md), 416 G0 rows and six additional G1 readings |
| This addition | Reconciliation | [Typed cell, return and context checks](../modules/df-reconcile/README.md) before review |

## Which registry?

| Object | Public identity | Purpose |
|---|---|---|
| Original family assignments | [Cluster map](cluster-map.md), fixed by the [original file pins](../modules/df-core/original.json) | Labels attached to the original cohort |
| Structural vocabulary | [structural/finite 1.0.0](../extensions/df-lab/taxonomy/registry.json), crosswalk 1.0.0 | Relations for development fixtures |
| Method descriptors | [df.method-skeletons/1, version 1.0.0](../modules/df-governance/registry/method-skeletons.json) | Inert method definitions |
| Native partition | [df.partition/1](../modules/df-workspace/registry/native-index.json) | Original input commitments |
| Projected workspace | [df.workspace-sources/1](../modules/df-workspace/registry/projection.json) | Permitted files by workspace |

Store the revision and content digest with each identity. Matching version numbers do not establish matching meanings. A same-name release from a different branch requires a directional mapping with explicit evidence and scope. Preserve original terms. Flag any disputed conversion rather than guessing an equivalent.

## What is shared

The [architecture map](architectures/README.md) distinguishes the original, feedback, Solo and portable work. Shared interfaces cover intake, context commitments, controls, [native exchange](ledger-exchange.md) and review. Algorithms, host permissions, registries, governance amendments, evidence classes and independent custody require their own records. A result can inform a later proposal without changing a frozen control. Never count a second copy of the same return as independent support.
