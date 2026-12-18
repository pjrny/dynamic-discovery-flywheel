# Route evidence for review

This component makes private, post-run suggestions. One coordinator can use a single local reviewer across roles or supply a specialist for any role. The default reviewer is a deterministic Python process. No model, service, scheduler, grading or scientific ledger is attached. The toolkit launcher runs generated checks only.

## Try a local queue

Use CPython 3.12 from this folder. Pick a fresh, private directory outside the toolkit for the database. These commands use a sibling directory named work, already created by you. The pipe carries ASCII JSON.

```text
python -I -B -S test_review.py
python -I -B -S test_review.py example | python -I -B -S review.py create ../../../work/example.db
python -I -B -S review.py work ../../../work/example.db
python -I -B -S review.py status ../../../work/example.db
python -I -B -S review.py export ../../../work/example.db
```

The example has two generated tickets. Running work again adds zero events. Export prints private records, including reviewer lineage and requests. Keep the database, plans and all exports private. Do not put them in the toolkit, source control for distribution or a shared dashboard.

## Supply an evidence batch

Start from the output of `test_review.py example`. Write a single ASCII JSON object to create through standard input. The batch contains a snapshot digest, reviewer pins and up to 600 items. Use a fresh store per version. Every digest is 64 lowercase hexadecimal characters and nonzero. The snapshot should commit to the source material, exact revisions, and the private register of known and unknown pins. The coordinator records its own runtime, code, task vocabulary and prompts separately. These routing terms have no authority over scientific classifications.

Each item has a unique ticket digest, a prior team or null, and one to twelve notes. Combine related notes under their existing ticket before issuing work. Each note has exactly four fields.

| Field | Meaning |
| --- | --- |
| source | Digest of the unique source record with its locator |
| anchor | Digest of the supporting record, or null for missing evidence |
| group | Digest of a shared construction, or null if none is declared |
| topic | One of scope, analysis, verify, method, policy, assumptions, units or unknown |

The private source reviewer must actually check each reference and its applicable scope. A digest alone cannot establish validity. Unknown topics use the explicit unknown token and stop before referral. Other unrecognized input is rejected. The coordinator detects repeated anchors and shared groups within a batch. An unlinked result means only that the declared links had no match in this batch. No finding here establishes independence.

## How a reply changes the route

- **Cover** sees fresh handles and edges. A missing anchor prevents a proposal, even when a reviewer says complete.
- **Reuse** sees two abstract handles and an equality witness. It checks the encoded relationship. It cannot discover a missing source link. A conflicting response stops that ticket.
- **Triage** sees only one normalized topic at a time. Its actual proposed team goes forward. A qualified alternative, an existing different team or declared reuse triggers a second check. The second reviewer sees the topic without the first answer. A disagreement preserves both replies and withholds the referral. Reusing one reviewer gives a consistency check only.
- A successful result lists destinations beside any prior owner. The source owner, proposed reviewer and final adjudicator retain separate responsibilities. This module never decides the underlying claim or reassigns a live ticket.

The structural roles receive no labels or persistent handles. The two subject-facing roles receive a topic. Keep all frames local. Shape and timing can still reveal context, particularly for small groups. The mapping from evidence to opaque handles is trusted coordinator work.

## Connect a trusted local adapter

Import `review` from this verified directory. Set the four reviewer entries before creating the session. Use the same pinned local adapter for all four roles or override particular roles by name. Each custom pin must bind your adapter, model, prompt and settings. The caller is responsible for verifying those bytes. A claimed model pin alone cannot authenticate a respondent.

```python
with review.Session(path, plan) as queue:
    result = queue.work(local_adapter, overrides={"check": second_adapter},
                        pins=plan["reviewers"])
```

Each function receives bytes containing only request, role and data. Return at most 512 ASCII JSON bytes with exactly request and answer. Echo the request. See PROMPTS and OPTIONS in [review.py](review.py) for contracts. All roles can return hold or abstain. For a manual exchange use `queue.issue(ticket)` and `queue.receive(reply_bytes)`. Manual replies have no model attribution. Only use trusted local functions with their own time bounds. They are in-process code. The built-in [worker](worker.py) uses a fresh interpreter, minimal environment, empty temporary directory and five-second timeout. This is process separation without an operating-system sandbox.

## Resume safely

A request is committed before delivery. An interrupted request stays in flight. Resume with work to handle other tickets. Never reissue uncertain deliveries. A late manual reply must have the original request token. Identical returns are idempotent. A different answer for an already consumed request is rejected. Timeouts and errors stay visible as operational holds. Withdraw with `queue.withdraw(ticket)` or pass an object containing only ticket to the withdraw command. Withdrawal suppresses even a closed proposal while retaining history.

Use one coordinator. Two writers starting from the same head cannot commit different next events. Save the head digest separately and reopen with `review.Session(path, expected=head)` to detect rollback. The event chain detects accidental alteration. It is unsigned and assumes a trusted local operator and database. A changed implementation or runtime requires a separate plan and store. Keep earlier stores intact.
