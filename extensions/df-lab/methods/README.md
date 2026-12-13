# Bounded finite methods

Version 1.0.0 · Python 3.10+ · Standard library only

Run `python -I -B methods/test_methods.py` from the directory containing this package. Tests generate small mathematical fixtures and opaque trial records in memory. They need no service, account, model, study data or network access.

## Try an exact check

```python
from methods import checked

example = {"vertices": 4, "edges": [[0, 1], [0, 2], [1, 3]]}
result = checked("matching", example)
assert result["value"] == [[0, 2], [1, 3]]
assert result["technical_match"] and result["q"] is None
```

`checked(name, request)` runs known-answer controls, calls the candidate and a differently constructed reference, then compares exact values and types. It raises `ValueError` on invalid input, control failure or disagreement. `solve` and `reference` expose the algorithms separately for testing. A successful check is a finite calculation. The algorithms share a parser, process and author, so they supply no independent replication or authority to score. The return value always has `admitted=False`.

| Method and request | Calculation and reference | Output |
|---|---|---|
| `matching` with `vertices` 0–10 and `edges` up to 15 distinct undirected pairs | A memoized recursion either skips the least vertex or pairs it with an available neighbour. The reference enumerates edge subsets by decreasing cardinality. | Lexicographically first maximum matching as sorted pairs. Vertices are zero-based. Self-loops, duplicate edges and out-of-range vertices fail. |
| `rectangle` with integer `width`, `height`, `k` each 1–32 | Merge increasing rows of the rectangular Dirichlet spectrum. The reference sorts the complete k by k index box. Any index outside it has at least k strictly smaller entries in its own row or column. | Sorted triples `[key, i, j]` through the kth key, including every tie. Positive indices start at one. The key is height² i² + width² j². Multiply by π²/(width² height²) for the eigenvalue. |
| `progression` with `seed` and integer `ceiling` 0–127 | Extend a strictly increasing list of 1–12 integers in [0, ceiling] lacking any three-term arithmetic progression. Mark only future excluded values. The reference checks possible midpoints directly. | The complete greedy extension up to the inclusive ceiling, starting immediately above the last seed element. This supports no infinite-tail claim. |

The fixture suite checks every simple graph on five labeled vertices, both orientations of rectangular grids, all ties at the cutoff, multiple sequence prefixes and strict input limits. Injected wrong answers must fail even when a valid answer could otherwise be empty.

## Preregister a contrast

`design.py` checks the shape and consistency of plans and terminal observations. A trusted coordinator must provide real provenance, precommit the plan outside this process, enforce budgets and isolation, keep a durable private journal, and withhold comparisons until both arms close. The module neither schedules work nor authenticates a caller. Hashes are commitments to content, not proof that it is genuine or secret.

1. Define the primary binary deliverable, measurement units, validity tests, one effect direction, practical benefit threshold, matched evaluator, control set and time ceiling before reading outcomes. Specify the failure taxonomy, independent sampling unit and family of hypotheses. Commit the exact definitions as content digests.
2. Create an ordered Python list of `[baseline, candidate]` pairs. Each context is a dictionary with exactly the keys in `methods.design.PINS` and `methods.design.PROFILES`. Each pin is a lowercase SHA-256 digest. Use `pin(value)` on explicit JSON data, without nonfinite numbers. Every case and dependency group must be unique within a batch. Use the same group for shared measurements, near-duplicates and descendants of one source. Select at most one representative of each such group. Keep the correspondence private.
3. Keep the two premise profiles `assumptions` and `axioms` separate. Each maps the digest of a named proposition to the digest of its explicitly stated value. An empty map means a reviewed empty set. Missing or unresolved information must block enrollment. A change to one premise uses the same proposition key and a different value. A scope change alters the finite domain. A method change selects another algorithm with the same question and verifier. An implementation change tests a new build against an unchanged method. Mixed changes fail.
4. Use `preregister(stage, pairs, excluded_groups=..., per_arm_ms=..., baseline_pin=...)`. The budget is a maximum per case and side, in elapsed milliseconds. Reserve total resources separately. The return value is a canonical JSON string. Freeze the exact string and its `pin(plan)` before execution. Pass the previously frozen commitment to `TrialLog(plan, expected_pin)`.
5. Each `record` call provides keyword arguments `case`, `side` (`baseline` or `candidate`), `context` (the matching context digest), `status`, `evidence` (a unique, private run or stop receipt digest), `value` (an output digest or `None`), `controls_passed` and measured `elapsed_ms`. Only `met` and `miss` are checked binary outcomes. Both require a result and passing controls. Other statuses are in `design.STATUSES`. Missing, interrupted, failed-control and over-budget records cannot support a comparison. Exact duplicate deliveries are idempotent. Conflicting retries and reused receipts fail.
6. Preserve the full `log.lines()` JSONL snapshot privately, including neutral and negative results, stop records and exceptions. Do not append the entire snapshot repeatedly. This helper is in-memory and records terminal observations only. Attempt history, partial results, actual resource accounting and durable restart belong to the external coordinator. Keep these data out of public artifacts and blind requests. Call `log.summary()` only after the arms close.

### Stages and statistical rules

- **Screen.** Register 10–40 distinct eligible cases in one batch per contrast. Group only compatible computations. The same method pair or single-premise switch must apply throughout. A scope or premise contrast is descriptive and cannot earn a same-context win. Keep all tested variants in the family record, including losses. Stop at the tighter resource or attempt limit. Never force a target number of variants.
- **Confirm.** Use 10–40 fresh groups with no overlap with development, screening, previous holdouts or known exposures. Supply the full exclusion inventory. The caller must prevent reusing groups across plans and drawing repeated conclusions from one holdout. Only matched method contrasts qualify. Do not tune thresholds or choose the endpoint after screening the confirmation set. This size limit is a protocol rule and supplies no guarantee of adequate power.
- **Regression.** Require exactly 100 unique cases and a trusted pre-existing ordered baseline digest, calculated as `pin([baseline for baseline, candidate in pairs])` when the original baseline is frozen. Change only the same build identifier across all pairs. Every control, output digest and status must agree within the fixed limits. A single missing result, failed control, overrun or changed value prevents a pass. Matching a previously recorded miss preserves that miss. No regression pass demonstrates improvement.

The primary paired endpoint counts transitions from miss to met as wins and the reverse as losses. Report both counts, total eligible groups, concordances, practical difference (wins minus losses divided by total) and the full operational losses. A missing or unusable pair suppresses the comparative result. For a complete confirmation, `paired_exact` computes the two-sided exact conditional binomial test on discordant independent groups under equal probabilities of the two directions. Zero discordances return `None`. Do not use this test if the grouping or null model is unsupported.

Register the full testing family and error rate in advance. Feed exact `Fraction` probabilities or `None` for every planned hypothesis to `holm_adjust`, preserving untestable slots in the denominator. The summary returns an unadjusted probability as an exact string or `None`. A small adjusted probability alone cannot establish benefit. Require the predefined effect size, no safety or control regression, separate review and a fresh replication. No method, premise, registry, rule or release changes automatically.

See `test_methods.py` for synthetic examples of all three stages and rejected mutations.
