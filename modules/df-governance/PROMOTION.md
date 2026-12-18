# Five-direction decision check

[The gate](engine/promotion-gate.mjs) computes advisory evidence at a closed
development boundary. At least four directions must pass, and all release,
control, exposure, independent support and reviewer checks must pass. Eligibility
means a separate decision can be considered. Activation is always false. The
gate has no writer, worker, network access, ranking or unsealing operation.

Run `node --test test-promotion.mjs` from this directory on Node 24. All
[tests](test-promotion.mjs) generate their own data. The development path is
exercised only with generated substitutions.

## Trusted host boundary

- `fixture()` returns a complete example. `evaluate(input)` accepts only
  `plan.synthetic === true`.
- `evaluateDevelopment(input, expectedPlanHash, expectedSampleHash)` requires
  `plan.synthetic === false` and `sample.release === "approved-development"`.
  Supply only an externally authenticated, already released development
  snapshot. Verify authority and current withdrawal status **before** passing
  any data to the module. Do not pass sealed records. In this schema `sealed`
  in exposure fields describes arm isolation during collection.
- `fingerprint(object)` computes SHA-256 over compact, sorted-key JSON for this
  fixed schema. Use plain, bounded, duplicate-free JSON inputs. Independently
  anchor `planHash` before collection. Bind the sample to that digest and
  preserve its separate `sampleHash` at authorized release. Never derive
  expected hashes from a submitted envelope.
- Freeze ordered cases, original and candidate version pins, forecasts,
  comparison dimensions, reviewer identities and checker before observing
  results. Validate that the two versions differ only by the intended treatment.
  The schema version pins the thresholds, draw counts and deterministic streams.
  Use fresh independent holdouts. Preserve all planned pairs in order.
- The host must verify chronology, actual certificate contents, data lineage,
  control execution, detector precision, reviewer independence and the external
  check. Digest equality verifies binding. It cannot establish those facts.
  Three distinct preregistered reviewers must have completed their reviews.
  The proposer and checker stay separate. All five exposure channels require
  explicit controlled status. A missing or adverse disclosure blocks the gate.

## Supported measurement profile

This profile supports 30–600 pairs, at least 30 independent clusters, one
hardware and measurement context, and exactly one preregistered binary forecast
pair per cluster. Group co-shadows and other dependencies before collection.
An unresolved cluster assignment, unavailable measurement or unsupported
evidence class must remain held. Never replace a missing reading with zero.

1. **Quality.** Use paired grades on the lattice 0, 0.25, 0.5, 0.8, 1.
   Each cluster contributes its average shift. Resample whole clusters 10,000
   times for a percentile 95% interval. For the signed-rank statistic, average
   ranks over uniform within-cluster representatives, weighting each member
   by the reciprocal cluster size. Exclude zeros and use midranks for ties.
   Apply 10,000 joint cluster sign flips with a two-sided plus-one p-value.
   Require positive mean, positive interval lower endpoint and p below 0.05.
   This is a conditional resampling implementation of the cluster-weighted
   signed-rank idea. It assumes independent clusters and joint sign symmetry.
   It has no external validation against a reference asymptotic implementation.
2. **Completeness or topology.** Require a verified sampled-to-bound or
   sampled-to-sieve upgrade without certificate downgrades, or a one-step
   topology elevation without topology declines. Level two requires a pinned
   inverse or adjoint. Certificate validation occurs upstream.
3. **Signal or margin.** Count new verified nontrivial signals with passed
   variance checks, or a reduction of at least 250 thousandths of an order on a
   matched statistic. Exact evaluators use null on both sides. Any precision
   loss or confirmed false flag vetoes the entire evaluation.
4. **Bridge or reuse.** Accept a verified new edge between distinct domain
   pins with a commuting structural check and similarity at least 6,000 basis
   points. Alternatively, count declared reuse of an earlier matched kernel
   in a different family at grade 0.25 or above. The host verifies provenance,
   the actual edge test and the direction of reuse.
5. **Calibration and independent verification.** Forecasts use basis points.
   Compare Brier skill against held-out empirical climatology with loss at
   least 0.015. For identical forecast bins, subtract the sum of unbiased
   within-bin sample variances divided by the number of clusters from raw
   reliability. Singleton bins disable this reliability route. Require improved
   skill or reduced corrected reliability and no increase in Brier loss L under
   the penalty L + 2 max(0, L − L₀) ≤ L₀. This profile requires a separately
   pinned external check for the entire gate. Prune-value accounting and
   alternative objectives are unsupported.

No archive, live experiment, independent scientific result or operational
approval is implied by the generated example.
