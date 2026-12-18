# Open cloud runs

[Live counters](https://flywheel-overview.message-0ad.workers.dev/#loops) · [Closed days as CSV](https://flywheel-overview.message-0ad.workers.dev/api/daily.csv) · [Launch counts](launch.json) · [Errors and recovery](ERRORS.md) · [Reporting branch](https://github.com/pjrny/dynamic-discovery-flywheel/tree/reports/cloud-evaluation-43/reports/cloud)

## December 2026 evaluation • stopped

The [research handoff](../research-44/README.md) records the synthetic queue stop. **48 exercises closed, with 28 passes and 20 holds.** The other 13,920 planned exercises stayed inactive. The table below records the original ceilings. The daily publisher can record empty days after inference stops.

Every exercise used generated integer lists. Providers had different examples. The counters measure operational checks only and cannot rank providers or enter the scientific ledger. The three Solo predictions were a separate bounded pilot.

| Provider | Planned checks | Free-use guard |
|---|---:|---|
| Workers AI | 12,144 | Reserve before generation. Stop at the local daily threshold or any account refusal. |
| NVIDIA | 624 | Internal prototype evaluation, one request per selected window. Respect provider cooldowns. |
| Requesty | 1,200 | One pinned free endpoint, fresh price validation, rolling 24-hour and UTC caps. |

## Reading the records

The [publisher](../../tools/cloud_counts.py) checks closed UTC days and creates one immutable YYYY-MM-DD.json per date here and on the reporting branch. The [workflow](../../.github/workflows/verified-cloud-counts.yml) is scheduled at 01:23 UTC from 15 through 24 December 2026. The last runs cover missed days. A late run can repair a missing mirror without changing the other. Remove the schedule after reconciliation. Its year guard prevents future publication.

Each daily file contains three provider rows. Completed equals passed plus held. Refusals are rate or quota events and can precede later completion. Spend records the zero-dollar policy. The initial launch is included in the appropriate day. Never add it again. Empty closed days contain zeros. A missing file is unresolved until reconciled. No case text, model response, private source material or credentials appear in this ledger.
