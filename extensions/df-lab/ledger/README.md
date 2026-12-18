# Local receipt journal

Use one coordinator-owned SQLite file for a whole compute window, including all arms that share its limits. Only the coordinator can read that file. Workers receive minimal typed tasks through the separate agent layer. Keep storage on a private local volume outside this kit and outside any git checkout or sync folder. The caller supplies a path and creates its parent. No database is bundled.

From the kit root, with Python 3.11 or newer, run the synthetic controls or the disposable restart demonstration.

```sh
python -B -m ledger test
python -B -m ledger demo
```

## Coordinator example

The following routine records one synthetic return. It requires a caller-supplied absolute path to a fresh local SQLite file. Example limits illustrate the interface and confer no authority to launch work.

```python
from ledger import Ledger, pin

def example(absolute_db_path):
    limits = dict(wall_cap_ms=480000, cpu_cap_ms=960000,
                  case_wall_cap_ms=200000, case_cpu_cap_ms=400000,
                  max_attempts=3, cooldown_ms=5000)
    request = pin(["synthetic", "first-attempt"])
    with Ledger(absolute_db_path, **limits) as db:
        token = db.reserve(case=pin("synthetic case"), stage="solver",
                           context=pin("synthetic fixed scope"),
                           mode="sealed", request=request,
                           wall_ms=180000, cpu_ms=360000)
        answer = dict(status="checked", evidence=pin("unique evidence"),
                      result=pin(55), controls_passed=True, wall_ms=12, cpu_ms=21)
        receipt = db.finish(token, **answer)
    with Ledger(absolute_db_path, **limits) as db:
        assert db.lookup(request)["receipt"] == receipt
        assert db.finish(token, **answer) == receipt
        closure = db.close_window()
        db.verify(closure)
        assert db.result_pin(receipt, closure=closure) == pin(55)
        return db.summary()
```

## Bind a run

- Use lowercase SHA-256 pins over canonical JSON. `pin` accepts JSON arrays, string-keyed maps, finite numbers, booleans and null. It hashes compact, sorted-key UTF-8 JSON. Store meaningful private IDs, statements, raw evidence and the mapping to their pins separately.
- Commit the context before launch. Include the exact statement, scope, family, framework, architecture, governance, rubric, taxonomy, registry, method, evaluator, controls, assumptions and axioms, measurement and coverage, data, runtime, agent rules and prompt versions. Unresolved historical premises cannot authorize a new match. In the finite methods kit, use the already validated context digest and a distinct opaque arm pin for each side.
- The work key is the case, stage, context, sharing mode and arm. Stage is a lowercase code of at most 32 characters. Arm defaults to a deterministic pin for that mode. Assign a new request pin for each permitted attempt and persist it before calling `reserve`. Only a newly returned token grants one launch. Repeated claims fail with `LedgerError`. Do not regenerate identifiers to bypass a collision or ceiling.
- After restart, reopen the same file with the same limits. `lookup(request)` returns `None` for an unknown request or a token, status and receipt. A reserved token remains charged against free capacity. Reconcile the actual worker and its delivery first. If delivery remains uncertain after the worker has stopped, call `interrupt(token)`. Use `withdraw(token)` for cancelled work after stopping the worker. Both consume the full reservation, omit unobserved measurements and reject late answers.
- `finish` binds a unique evidence pin to one token. An identical redelivery returns the same receipt, even after restart or closure. A changed answer or reused evidence is rejected. The caller must verify controls and measured elapsed times. A checked digest cannot prove the underlying result is true.

## Return contract

| Status | Result | Controls passed | Further attempt |
| --- | --- | --- | --- |
| `checked` | SHA-256 pin | True | No |
| `control_failed` | None | False | No |
| `held`, `error`, `disagreement` | None | None | No |
| `timeout`, `model_throttle`, `ssd_throttle` | None | None | Same scope and limits after cooldown, within the attempt cap |

All returns require integer wall milliseconds greater than zero and nonnegative integer CPU milliseconds. A retry requires a new request and evidence, an unchanged dependency and a fresh readiness check by the coordinator. Timeouts and throttles are operational observations. A failed control receives no scientific interpretation. The coordinator must suspend other work using a failed instrument before proceeding.

The journal uses immediate transactions, an append-only event table and a hash chain. Its shared and optional per-case ceilings include every outstanding reservation and all settled charges across arms and stages. Interrupted or withdrawn claims remain in the charged totals. Observed wall time divided by 3,600,000 yields summed solver-hours. CPU time is a separate measure. Only zero external spend is accepted. An actual overrun is recorded at its measured cost, blocks subsequent reservations and suppresses the result. Enforce runtime stops outside the journal. Check `lookup(request)["status"]` after settlement before trusting a checked outcome.

`summary()` reports the shared window. `summary(case=...)` shows that case’s budget counters and retains window-wide status counts. Check both for capacity. Reopening a file cannot change its ceilings. The owner must separately authorize a fresh window. Never substitute a new file for the current window to get around a cap.

## Sharing boundary

- The first successful reservation binds its context digest to one sharing mode throughout the database. The binding survives withdrawal, interruption and restart. A change of visibility requires a separate context that explicitly commits to that change. An older journal containing inconsistent modes for one context fails verification. Preserve it for review.
- A sealed claim rejects dependencies. A cooperative claim may reference a checked cooperative receipt through `depends_on` only for an identical case, stage and context on a different arm. Such work has a recorded dependency and cannot constitute independent corroboration. No raw answer or scheduling hint moves through the journal.
- `close_window()` locks out new claims once no attempts are in flight. Only the final closure pin enables `result_pin(receipt, closure=...)` for checked returns. No call assigns a grade, updates a method or admits a scientific result.
- `verify(expected_head)` replays the chain. Preserve its head independently for rollback detection. The file contains private hashes in plain text. SQL triggers protect against ordinary mutation. Anyone with filesystem control could replace a database. The caller owns access controls, context validation, attempt identity, clock integrity, stop enforcement and independent review. Never expose this file, summary or lookup API to blind workers.
