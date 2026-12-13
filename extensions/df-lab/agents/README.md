# Offline role demonstration

Run from the folder containing `agents/` using Python 3.11 or newer. The package uses the standard library. No setup script, model, account, dataset or provider is required.

```sh
python -B -m agents demo
python -B -m agents catalog
python -B -m agents test
```

The demo processes a synthetic request in 16 roles. The successful route emits 18 receipts, including three development proposals. It sums the integers from 1 through 10. A separate process checks 55 against the triangular-number identity and verifies controls at 1 and 4. The final state is `review` with `grade` null and zero admissions. `held` is a valid outcome. A malformed or unauthorized input exits with status 2.

## Give one local reviewer a task

The default `local-operator` adapter lets one local operator or model propose a directional test. The operator supplies only the proposed boolean. The CLI handles no model loading or inference. `demo` supplies a canned positive reply. Use `brief` and `operator` to supply your own reply.

1. Run `python -B -m agents brief`. Only the small typed graph, task, input and output contracts, and a version-bound challenge appear. R1 is a requirement and R2 is a check on its target.
2. Enter one ASCII JSON object on standard input to `python -B -m agents operator`. Copy the challenge from the brief. Set `transfer` to a JSON boolean. A false reply stops the job before the solver. A true reply still needs independent structural and control checks.

PowerShell example for the positive path, using the same interpreter as the demo.

```powershell
$card = python -B -m agents brief | ConvertFrom-Json
$answer = @{
    challenge = $card.challenge
    transfer = $true
}
$answer | ConvertTo-Json -Compress | python -B -m agents operator
```

For a deterministic alternative use `demo --adapter structural` or `demo --adapter abstain`. Add `--cooperative` to show a provisional width recommendation of 4 instead of 2. Use the same flag when issuing the brief and returning its answer. No queue or running task changes. A context mismatch rejects the reply. The challenge links a response to this fixture and its code version. It grants no authority or identity.

## What the roles do

| Phase | Tasks |
|---|---|
| Intake | Coordinator checks quota and overlap. Paper forensics checks the revision anchor. Discovery flags the missing witness. Taxonomy validates local axes. A projector reassigns graph handles. |
| Independent review | Audit checks for missing controls and cycles. Match proposes a transfer. The broker joins both results with the optional operator veto. Methods checks prerequisites. The predictor commits readiness. |
| Execution | Solver and verifier use separate processes and different calculations. Feedback can suggest a width only after a verified return in the applicable mode. Analytics counts outcomes. Governance can refer to review. |
| Development | The skill role proposes one numeric threshold at a time. The controller evaluates even-numbered examples, stops on the first non-improvement or depth cap, retains failures, and checks the final proposal on odd-numbered examples. These are deterministic toy controls. Active code, prompts and rules stay fixed. |

`catalog` lists each role’s brief, capability schema, versions and independent SHA-256 digests. The controller binds code bytes, runtime, adapter, sharing mode, registry, governance, assumptions, method and controls. Strict packet schemas reject extra fields, ambiguous keys, inappropriate types and unknown relation handles. An unknown axis returns `known=false` and blocks the method.

## Evidence chain in toy/2

Each session owns one case. The task bound defaults to 10 and is fixed before work. The local operator card is specific to that fixture. Each role uses its own named slot. A development proposal uses a numbered step. The private controller records the digest of every required parent receipt and checks the settled inputs, results and parent links on issue, execution and replay. Workers receive only the inputs they need.

- Discovery requires the recorded anchor check. Both blind reviewers consume the same projection. The broker uses their actual returns and the bound operator choice.
- Methods requires the recorded discovery lead, taxonomy eligibility and broker request. The predictor commits before solving. Advisory consultation can end here. Solver entry also requires a granted quota and a ready plan.
- The verifier must receive the exact bound, total and low/high checks from this session’s solver. The controller checks its boolean against the pinned controls and recomputed sum. A valid proof for another bound fails before verification.
- Feedback, counts and governance must agree with the recorded verification. A failed control cannot produce a positive referral. The controller retains prior holds and rejects changed returns.

## Limits and trust

- Each role gets one fresh isolated Python interpreter, a blank process environment, a fixed script, no shell, a single input frame of up to 4 KiB and a five-second timeout. The controller permits up to 20 starts per session. After imports, a Python audit hook denies file opens, sockets and child creation in the worker.
- The fixed, trusted worker contains no code evaluator or plug-in loader. The process boundary and audit hook are defense in depth. They are **insufficient for running untrusted code**. Use a trusted interpreter and an unmodified local package. No user-selected program or path is accepted.
- Issued capabilities stay inside a single writer. Identical requests replay the cached receipt, renamed duplicates fail and a withdrawal blocks the rest of that session. Unknown delivery prevents reissue. Actor separation enforces role conflicts inside the demonstration. It cannot prove independent human or model identities.
- Sessions are in memory. Each CLI invocation starts a separate synthetic demonstration. There is no persistent queue, benchmark input, scientific authority, cross-process identity service or remote transport.

## Checks

The 28 tests cover the successful and held paths, packet leakage, worker isolation, unissued grants, duplicate keys and assignments, malformed graphs, unknown axes, version and policy drift, withdrawal before and during work, actor conflicts, broken controls, unrelated proofs, fabricated prerequisites, cache drift, mode mismatch, failure to settle, start caps and bounded recursive proposals. Tested on Python 3.12.16. The examples produce no files when run with `-B`.
