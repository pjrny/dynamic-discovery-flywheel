# Check finite witnesses on one machine

This offline Python 3.12 module checks a proposed answer and the supplied input. It has no scoring, research queue or provider connection. Keep the files together in a new directory. The four checker implementations are pinned inside check.py.

Run the examples from the module directory.

~~~text
python -I -B -S check.py list
python -I -B -S check.py examples
~~~

The second command checks 34 generated examples, including false decisions on individual deletions. It does not run a search. To check one proposal, send a single UTF-8 object from [examples.jsonl](examples.jsonl) or a new compatible packet on standard input. For example in PowerShell, from this directory run

~~~powershell
Get-Content -LiteralPath examples.jsonl -First 1 | python -I -B -S check.py check
~~~

Status checked is scoped to this packet. Status held or an unavailable result is inconclusive. Compare the returned assignment with the digest registered by the requester before relying on the response. The digest checks content, cannot authenticate a sender and cannot establish independence.

## Packet

Include exactly schema, kernel, revision, payload, assignment and witness. Use schema finite-check/1. The list command prints the kernel names and required revision hashes. The assignment is the lowercase SHA-256 hex digest of [schema, kernel, revision, payload] encoded by Python json.dumps with sort_keys=True, separators=(',', ':'), ensure_ascii=True and allow_nan=False, encoded as ASCII. The limit is 262,144 bytes per JSON packet. Duplicated fields and nonfinite numbers are rejected.

| Kernel | Input and interpretation |
|---|---|
| spectrum | Domain symmetric, nonnegative or signed_adjacency. Supply a symmetric matrix with one to ten rows. The output includes ascending eigenvalues, a complete basis stored as one vector per row and the maximum absolute eigenvalue. Verification uses residuals, orthogonality and trace checks at the documented code tolerance. This is numerical evidence. |
| poset | A strict, transitively closed order on 3–6 labels numbered from zero. Supply n and directed pairs lt. The witness certifies dimension before and after each possible two-element deletion. |
| large_order | Same structure for 7–8 labels. The lower certificate uses incompatible orientations. A verified upper bound must meet the lower bound. The bounded proposer can abstain. |
| tensor | Supply a finite basis and one of cycle-v1, cycle-corner-v1 and cycle-overlap-v1. The witness gives all nonzero coefficients and the three rational flattening ranks. These synthetic definitions do not identify any named tensor. |

Inspect the examples for exact schemas. Each Python module also exposes solve(payload) and verify(payload,witness) for controlled development. Only the verifier is used by the command line. Generated controls demonstrate software behavior within these rules. A checked example cannot establish a result outside its domain, approve a method switch or open another computation.
