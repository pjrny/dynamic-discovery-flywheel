# A field guide to the Discovery Flywheel

[Trace public builds and registries](build-history.md) · [Reconcile archived runs](../modules/df-reconcile/README.md)

[Review all 600 original entries by family](../modules/df-workbook/README.md) · [Python record interfaces](architectures/python/README.md) · [Kimi and workbench boundaries](architectures/proposals/README.md)

**Start with one question.** Are you looking for the original claim, a record of what happened, or a way to check the result? Those live in different places.

| I want to… | Start here | What I can learn |
|---|---|---|
| Check a proposed problem batch, method or premise | [Intake and review tools](../modules/df-overlays/README.md) | Check a separate file against its original context, review ordered returns and identify failed controls |
| Validate a one-turn role proposal | [Role gateway](../modules/df-gateway/README.md) | Check anonymous inputs, permissions, cost limits and replay without calling a model |
| Verify a receipt after restart | [Execution kernel](../modules/df-kernel/README.md) | Test interpreter profiles, a pinned return and a durable checkpoint |
| Prepare separate workspaces | [Runner and builder](../modules/df-workspace/README.md) | Verify the historical exclusion boundary and check data-only proposals |
| Review domain inputs | [Domain packs](../modules/df-packs/README.md) | Reconstruct the original pool, check five fixed control pairs and inspect separate review questions |
| Understand the rules | [Mathematics and governance](knowledge/README.md) | How evidence changes a belief, which checks can stop a run and when a number stays unscored |
| Coordinate offline review | [Start an encrypted session](../modules/df-session/README.md) | Pass typed evidence through four distinct roles, then review proposed changes after closure |
| Transfer the original roster | [Make a verified domain pack](../modules/df-domain/README.md) | Reproduce the same seven files and check all 600 IDs in Node or Python |
| Try the offline review controller | [First run and examples](../modules/df-core/README.md) | Check the original roster, preview variants, validate a blind handoff and inspect a dependent scheduling change |
| Choose a design | [Architecture guide](architectures/README.md) | What each design can actually do and what evidence it can see |
| Find a problem | [600-case index](../reports/fw-2026-12-09-r2/cases.tsv) | Original family, tier, verdict and event count |
| Follow a result | [Evidence references](../reports/evidence-fw-2026-12-09-r2/README.md) | Which records link to saved output, scripts or reports only |
| Check a finite example | [Public packs](../packs/README.md) | Two bounded results with a local, read-only consistency check |
| Compare workflows | [Run guide](../results/README.md) | Retrospective routing, historical records, finite evidence and cloud reliability |
| Reuse a component | [Offline toolkit](../extensions/README.md) · [Portable software](../portable/README.md) | Versioned modules and optional, software-only role examples |
| Reconcile versions | [Compatibility guide](../compatibility/README.md) | How to keep a label, its definition and the context of a run together |

## Check an example in a minute

Use a clean checkout of this revision and Python 3.12. From the repository root, run these commands.

~~~text
python -I -B -S tools/check_public_evidence.py
python -I -B -S extensions/flywheel.py release .
~~~

The first command checks the pinned public evidence and both finite profiles. The second checks 14 offline modules and reconstructs five historical tables from 58 original inputs in a temporary directory. Both work without inference, a network connection or a scientific rerun. A mismatch should prompt inspection of the input revision.

For example, find entry **398** in the case index. Its original family is DESK and the original snapshot has no reading for it. The [later finite record](../ledger/research-44/finite.json) counts 218,348 alternating sign matrices of order seven. The original entry asks about broader refinements. Both records can stand together. There is no new grade.

## Where the numbers come from

- [DFv1 at fw-2026-12-09-r2](https://github.com/pjrny/dynamic-discovery-flywheel/tree/ea91f118396c79199bc4e954ff6f593dbc3d37f8) supplies the historical population. Its [export manifest](../EXPORT-MANIFEST.md) applies to that edition.
- [Offline kit 1.6](https://github.com/pjrny/dynamic-discovery-flywheel/tree/96fae5dd1014812d362928420f21b297179f78b4/extensions) supplies the optional modules and two overlapping report collections. Use them together as indexes of the same underlying records.
- [Research 44](https://github.com/pjrny/dynamic-discovery-flywheel/tree/8fbd0b66ef53a094fb26ce73c02451b3f74d64d7/ledger/research-44) supplies the three routing columns and two bounded examples. The [public run index](https://github.com/pjrny/dynamic-discovery-flywheel/tree/0bd52996c849999a817e7643c66f7f6d0b08dd9e/results) records earlier coverage separately.

Keep this checkout away from blind participants. It contains historical outcomes. Share a separately prepared, permitted packet for any future prospective study. See the [release notes](release-notes.md) for boundaries and integrity checks.

## Compare offline variants

[Five adapters](../modules/df-variants/README.md) cover fixed and adaptive scheduling, conditional forks, finite rewrite checks and an advisory canary.

## Compare policies and review evidence

[Offline governance](../modules/df-governance/README.md) connects frozen profiles, stopping decisions, method references and a review log.
