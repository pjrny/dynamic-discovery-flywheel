# Meter records for a closed comparison

The four-unit meter is a synthetic receipt check. It supplements the registered plan, independent verifier log and arm commitments. It has no dispatch, timing, retry, grading or authorization operation. The external coordinator must authenticate the producer, collect the complete records and supply their digest independently of both arms.

## What the meter binds

Use `meter.verify(plan, trust, manifests, evidence, trusted_root)` after the plan and arm manifests pass their own checks, before revealing any answers. The trusted release binds the SHA-256 digest of the canonical evidence document. The meter compares that digest first. A log and a hash created together by an untrusted participant cannot prove timing, custody or completeness.

The evidence object has schema `four-unit-meter/1`, the registered plan digest in `registration` and two ordered lists under `arms.reference` and `arms.candidate`. Each of the 600 slots per arm carries its case, context, terminal state and attempts. A slot without any attempts must be an allowed administrative hold and have an empty attempt list.

Each attempted record binds a request digest to the registration, run, case, context, zero-based attempt number and predecessor checkpoint. A unique fence and terminal token identify the attempt. The manifest field `delivery` is the terminal receipt token even if no answer arrived. The separate meter field `actual_result` is the checked artifact digest or null. Neither unknown delivery nor confirmed non-delivery can supply an artifact or permit a retry. Worker termination and successful answer delivery are distinct facts.

The controls digest must match the plan. Checked and recoverable attempts in this fixture require passed controls, a failed control requires false, and the remaining stop types carry null. This profile excludes attempts with uncertain worker termination or missing exact meter data. Keep those records outside this comparison rather than filling missing time with zero.

## Prefix and retry rule

The registered synthetic endpoint consists of ordinals 0 through 3. Each attempt records a half-open interval from `begin` to `end`. It must start at the previous endpoint. Only a checked attempt may reach 4. A recoverable timeout or throttle may advance a verified prefix, including an empty one. Its checkpoint binds the previous checkpoint, request, terminal token, fence, controls, range, status and nullable artifact. A held slot has no final answer.

Use `meter.remaining_scope(case, context, prior_delivery, prior_fence, completed)` with the preceding endpoint as `completed`. This commits the exact remaining ordinal list. The next attempt must reference the same previous terminal and fence, have explicit clearance and observe the registered cooldown. Its declared wait must equal the elapsed gap between the previous stop and the next start. The meter cannot validate the contents of a claimed unit or enforce a cap at runtime. A separate verifier and trusted scheduler remain necessary.

## Time and cost

All counters are nonnegative integer milliseconds except `external_micros`, which must be zero. Each fixture attempt represents a separately metered process with a single solver lane. Stop minus start must equal positive elapsed time. Solver time cannot exceed this interval. CPU time may exceed elapsed time for a multithreaded process. The fixture requires exact measurements. Shared processes, uncertain meter values, reservation charges and cooldown allowances would need distinct accounting fields in a different contract.

The per-case elapsed limit applies across attempts within each arm. Arm totals and the joint ceiling apply to elapsed, solver and CPU time separately. Summing attempt durations measures accumulated effort. It does not give the elapsed span of overlapping processes.

## Synthetic verification

Run `python -I -B meter_tests.py` inside the extracted comparison module. The script prints a JSON list of 29 checks, comprising the interrupted fixture and 28 rejection cases. The interrupted fixture contains 1,199 attempts, six advances that stop at partial prefixes and three retries. Three prefixes have no subsequent completion. The meter counts 1,189 checked **arm slots** before pairing or reference availability checks. These are generated examples. No observed workload or scientific output is included.
