# Conditional and foundation adapters

Use Node 24. The two modules share a small integer evaluator in the paper module. Both are synchronous and deterministic. They accept plain data in memory. They have no file loader, dispatcher, network, ledger or proof assistant. Run `node --test test-forks.mjs` for synthetic controls.

```js
import * as paper from './paper-axiom-conditional.mjs'
import * as foundation from './family-foundation-backprop.mjs'

const input = paper.fixture()
input.consequence[2] = 9
const result = paper.run(input)
// result.consequence is false. The first counterexample is 4.
const candidate = foundation.demo().m7.candidate
// ['*', 'x', 2]
```

Each module exports `variant`, `run(input)`, `fixture(pins?)` and `demo(pins?)`. Inspect a fixture for the exact input shape. A demo always evaluates the synthetic fixture, even when supplied external pins. The paper module's `finite` helpers are internal to these adapters. Route external data through `run`.

## Bind a pack

Use `pins = {parent, source, method, controls}` with the independently verified SHA-256 digests of the parent assumption profile, research pack output, method revision and control set. For a subsequent branch, use the prior receipt's `assumption_profile_sha256` as the parent. Each child must provide its entire active assumption set. Resolve ancestry and verify the bytes in the host before calling `run`. These modules only validate pin format, accepting 64 lowercase hexadecimal characters and rejecting uniform placeholders.

The immutable child profile commits to the variant, schema, parent, source, depth, conditional flag and assumption data. The separate `input_sha256` commits to the full input including method, controls and scope. Hashes use UTF-8 compact JSON with recursively sorted ASCII object fields and preserved array order. Treat every branch as `ASSUMPTION-DIVERGENCE`. Never pool scores across profiles.

A malformed request or arithmetic overflow throws a TypeError. A `hold` records a reason. A `checked` result means the specified finite checks ran. Read the consequence or candidate separately. Receipts keep activation and admission false and q null.

## Integer data

A term is `"x"`, an integer literal, or a three-element array containing an operator and two terms. Operators are `+`, `-` and `*`. Literal and input magnitudes are at most one million. Every intermediate result must be a safe integer. Terms allow 31 nodes and depth six from a root at zero. Whole input limits include 4,096 values, depth 16 and 128 entries per array.

### Paper fork

Schema `df.paper-fork/1` binds one or two distinct predicates as conjectural premises. Each predicate or consequence is an array of a comparison (`=`, `<` or `<=`) and two terms. Each of 2–16 solved controls contains x, the expected Boolean vector for all premises, and the expected Boolean consequence. Include a jointly positive control, a negative for every premise and both consequence outcomes.

The adapter then checks every supplied domain point satisfying all premises. Use 1–128 distinct integers disjoint from controls. An empty intersection goes on hold. The receipt gives counts and the first counterexample in input order where applicable. The result concerns that exact finite set only. The fork carries `perturbation_depth: "conditional_paper"` and `E5_conjectural: true`.

### Foundation fork

Schema `df.foundation/1` describes a depth-one perturbation of `P_0`. A path follows child slots 1 and 2 to an integer, or ends at slot 0 for an operator. The old value must match exactly. The adapter changes one token on a copy and checks baseline then perturbed output on 2–16 solved controls. Each has a correct value and a distinct rejected value. A surviving perturbation faces 1–32 disjoint witnesses in supplied order. A failed check stops the branch and prevents synthesis.

The M7 step interns only the two trees' subterms, at most 62 nodes. Its grammar selects from `add-zero`, `sub-zero`, `mul-one`, `commute-add` and `commute-mul`. Identities merge classes and equal child classes propagate to their parents. Each successful merge reduces the number of classes. A shared root yields a deterministic representative, checked again at every supplied point. Equal observations alone cannot merge classes. An unresolved pair remains on hold. This is a bounded integer fragment for evaluator use. It offers no general proof search or automatic adoption.
