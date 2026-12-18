# Keep checked work across interruptions

With CPython 3.12 run `python -I -B -S extensions/flywheel.py recovery` from the kit root. The command tests the journal on generated records in a temporary directory. It has no model, research queue or deployment connection. To exercise a trusted standalone copy, run `python -I -B -S test_resume.py` inside this module.

## What the journal does

A controller reserves a job, records its terminal receipt, then acknowledges the receipt. The next claim can start only at the first unfinished unit and must match the precommitted remainder and boundary state. A worker may never turn missing evidence into a negative result. Keep separately authenticated output bytes and generator states because their hashes cannot reconstruct them.

- An unknown delivery holds its reservation and cannot be sent again. An expired unsettled reservation blocks further claims. A late verified receipt may resolve an unknown delivery.
- Timeout is specific to the case. A model or storage throttle pauses every new claim in the affected journal until cooldown and an outside health check. For a device shared by multiple journals the caller must also enforce one device-wide gate.
- The meter reserves elapsed, CPU and worker milliseconds. An overrun blocks new work and retains its charge. A failed control cannot advance the accepted boundary. At most three attempts are allowed in this plan format. A stricter enclosing policy still applies.
- A withdrawal prevents future claims. Work already running must still be accounted for. A late result after withdrawal stays outside the accepted prefix.

## Integrating a trusted controller

Keep every plan, database, intent and response outside the toolkit. The plan commits the window, release, checker, limits and ordered streams. A stream needs its own case handle, context, control digest, unique unit digests and one more state boundary than units. Inspect the generated example in `samples.py`. It demonstrates event shapes only.

1. The controller verifies current authority, attempt balance, input eligibility, absence of duplicates across runs, storage health and available shared budget. It supplies its own independent plan digest and trusted clock. Use one writer per plan in a private directory with local SQLite locking.
2. Call `Book.intent(expected_head, event)`. Save that exact intent, its digest and the prior head in protected storage before `Book.change(expected_head, event)`. Save the successor there before the next event. An interrupted writer can use `Book.resolve(intent, expected_digest)` to recognize only the old head or the intended successor. A reserved ticket alone cannot prove whether a worker received it.
3. The caller verifies the terminal worker identity, actual resource usage, controls, ordered outputs, current authorization, boundary states and raw artifact hashes before submitting any receipt. A trusted verifier must independently reproduce each check. Neither the hash of a reply nor a caller-supplied success flag proves correctness. Time is monotone in milliseconds. The minimum charged duration is one millisecond.
4. Acknowledge only an exact staged receipt. Redelivering the same receipt does not add an event. A conflicting duplicate, a missing state or an untrusted head must go to reconciliation. Keep the original evidence intact.

This module cannot authenticate the host, issue a budget, stop a process, guarantee hardware durability, approve a retry or admit a scientific result. The enclosing controller is responsible for those decisions. New plan IDs must never be used to bypass an exhausted allowance.
