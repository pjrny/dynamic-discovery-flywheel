# Typed dependency graph · candidate 0.1.0

This standalone prototype asks whether changing the order of ready work can shorten a synthetic schedule while preserving every input, prerequisite, checked result and unit of work. It implements a discrete-event simulation in a single Python process. All data are generated integers and artificial task durations.

Run from the directory containing `redesign/` with Python 3.11 or newer. The package uses only the standard library and prints to the terminal.

```sh
python -B -m redesign plan
python -B -m redesign test
python -B -m redesign demo
python -B -m redesign stress
```

[Registration](registration.json) · [Recorded synthetic evidence](evidence.json) · [Selection rules](protocol.py) · [Adversarial checks](test_redesign.py)

## First observation

Each arm evaluates exactly the same sum of six squares. Elapsed ticks measure the simulated schedule length. Work ticks sum the cost of both peer calculations on each node. Neither quantity measures hardware time, energy, model cost or solver-hours.

| Split | Scheduling change | Elapsed ticks, reference → proposal | Work ticks per arm | Decision |
|---|---|---:|---:|---|
| Five development graphs | Shortest task first | 67 → 70 | 204 | Retain regression |
| Same development graphs | Longest remaining path first | 67 → 58 | 204 | Selected |
| Four disjoint confirmation graphs | Selected policy only | 55 → 49 | 172 | Two faster, two tied |

The selected policy met the **synthetic** criterion. All intermediate values, final sums and work totals matched. The two development comparisons reuse the same baseline. These small constructed examples cannot establish a performance gain on real workloads. The unfavorable shortest-first comparison stays in the record.

## Execution and dissent

1. [The graph validator](graph.py) requires a premise gate and a known-answer control. It rejects malformed operands, forward references, cycles, duplicate edges, reused contributions and unreachable work. Each leaf squares a positive integer. Each reduction consumes only checked parent values.
2. A peer receives a fresh random challenge, one operation and required numeric operands. The peer receives no source identity, scheduling information or earlier peer answer. Two different process-local capabilities commit to answers with independent random blinds before either answer can be opened. Reusing a commitment under another capability fails. The checker preserves dissent, abstention and matching wrong answers as different holds.
3. [The simulator](simulation.py) assigns only eligible nodes to two lanes. It recomputes ready priorities when a lane becomes available or a result arrives. The reference takes the lowest ready node ID. The alternatives use the shortest ready task or the largest remaining weighted path to the root. Ties use node ID. Only the lane assignment and order can change. A failed branch prevents its descendants from running while eligible siblings can still finish.
4. Reserve both peer costs before a start. Any reservation that would exceed the cap of 128 work ticks stops new starts in that comparison. Already reserved returns settle once. Checked partials and remaining work stay distinct. An incomplete run yields no mathematical conclusion.

## Selection and verification

The registration freezes code bytes, input and cost digests, controls, policies, cap and decision rules. Preserve LF line endings in the three source files named there. The demo checks the registration before evaluating. It compares both alternatives on development examples, requires identical checked outputs and work, then chooses the largest strict reduction in total elapsed ticks. A tie follows the registered order. Failed checks block selection.

Only the selected candidate proceeds to confirmation. A digest binds that decision before confirmation is calculated. The comparison must improve total elapsed ticks with no individual slowdown. Development and confirmation use disjoint integer inputs. The fixtures are visible in this package. Further executions reproduce an exposed example and provide no new independent evidence. Any new proposal requires new fixtures and a new registration.

The 22 tests cover graph invariants, opaque peer packets, forged or reused capabilities, early and stale reveals, withdrawals, dissent, shared errors, controlled failure, incomplete budgets, selection and receipt consistency. The separate stress routine exercises 100 generated graphs under all three policies. All 300 schedules matched the direct arithmetic check and work formula on Python 3.12.16.

**Limits.** The two peer routines share a process and trust the controller. Their capabilities and commitments test protocol order. They do not establish independent institutions, secure execution against hostile code, or remote identity. This package has no model connection, live work dispatcher, benchmark access, automatic grading, policy update or publication path.
