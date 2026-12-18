# Discovery Flywheel · Finite measurement checks

This extension runs four bounded calculations on local development inputs. Each result includes its scope, input digest, implementation and verification pins, output digest and development status. It does not assign a scientific grade, edit a ledger, submit jobs or contact a provider.

## Start locally

Use Python 3.12 with the standard library. Keep the three extension folders beside each other. Open a terminal in `extensions/df-checks` and run the command below. Leave bytecode writing disabled. The verifier rejects extra files in this extension.

```text
python -I -B verify.py
```

The verifier runs the component tests, compares 100 generated examples with a separate exhaustive reference, rejects 300 rehashed changes to results, governance or admission, and checks the command interface. The synthetic inputs were visible during development. The checks measure implementation correctness on those examples. No human or model ranking follows.

## Use the two commands

The calculation command takes one JSON object on standard input. A PowerShell example follows.

```powershell
$request = '{"kind":"greedy","args":{"seed":[4,7,8],"cap":15,"terms":9}}'
$answer = $request | python -I -B measure.py propose
$answer
```

To check the response in a separate process, retain the input and append the receipt as a JSON object.

```powershell
$verifyRequest = '{"kind":"greedy","args":{"seed":[4,7,8],"cap":15,"terms":9},"receipt":' + $answer + '}'
$verifyRequest | python -I -B measure.py verify
```

An accepted response has status `verified_development_receipt`. A failed check exits with code 2 and emits a held status. Use the same Python patch release for both commands. Receipts contain the full output. Keep local data out of public reports. Treat input as application data, never as executable code.

| Kind | Example arguments | Evidence boundary |
|---|---|---|
| `greedy` | `{"seed":[4,7,8],"cap":15,"terms":9}` | Extend an increasing progression-free seed. Verify each admission and every skipped integer through the endpoint. A finite prefix gives no eventual-period guarantee. |
| `rectangle` | `{"a":7,"b":11,"k":8}` | Sort a·i²+b·j² for positive ordered indices. Include every tie at the requested rank and the first excluded key. Exact keys alone cannot establish a general spectral claim. |
| `orders` | `{"n":3,"edges":[[2,0],[0,1]]}` | Count all antichains including the empty one. Each pair contains an antichain mask and its downward closure. Bit i represents vertex i. Reversing order can preserve counts while changing the ideal. |
| `censor` | `{"trials":4,"cells":[[1,3,0,0,4],[2,3,1,2,1]]}` | Each cell gives the coordinate numerator and denominator, yes, no and unresolved counts. Report the observed rate and completion bounds as reduced fractions. An entirely unresolved cell has null observed rate. The bounds are not confidence intervals. |

Inputs use integers only. Coordinates must be positive strictly increasing rationals. The limits are 128 cells and 10,000 trials per cell, a greedy cap of 200,000 with 1,500 total terms, positive rectangle coefficients up to 100 and rank up to 2,048, and 12 vertices in a directed acyclic relation. The transport limits complete messages to 256 KiB and integer literals to 12 characters.

## Connect an agent

A coordinator keeps the original input and the trusted manifest. Pass the selected kind and typed arguments to a proposer. Return the receipt to a separate checker using the original input. Compare the returned context with the assigned work before admitting any operational record. Keep only approved fields in a shared view. Neither a digest nor a successful local check authenticates who supplied the input.

The proposal and verification command use separate functions from the same reviewed module. The local command runs in the caller's process. It does not implement an independent research arm or a sandbox. The check pins identify test definitions. Run the verification suite separately to establish their actual outcome. The operator owns the trust anchor for the manifest.

## Version boundaries

[Definitions](contracts.json) pin the development assumptions, measurements and coverage conditions. The existing framework and governance are reference points. Historical premises remain unknown. No taxonomy is retroactively reassigned. Every difference in statement, conditions, method, evaluator, coverage or controls requires a new context. Use the parent lab to inspect historical coverage and the interval extension to exercise cooperative scheduling.

## Edition 0.1.1

Verify the ZIP digest against a separately trusted copy before extracting and running code. This release pins the canonical manifest, including its governance, dependencies, code and contracts, inside the measurement command. The pin is calculated with just its own 64 digits replaced by zeros. A relabelled manifest or a rewritten calculator and matching file hash fails before dispatch. The check detects drift relative to a trusted runner. It cannot authenticate a replacement of the entire package. Preserve earlier development receipts in their own context.
