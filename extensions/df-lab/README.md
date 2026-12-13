# Discovery Flywheel · offline lab

An extension to the original Flywheel for testing methods, roles and coordination. Python 3.11 or newer with SQLite. No installation, network, account or model is required. Run these commands from the folder containing this guide.

```sh
python -I -B run.py history
python -I -B run.py demo
python -I -B verify.py
```

The first command verifies the exact public history and prints its counts. The demonstration runs a synthetic advisory workflow, then a separate four-vertex graph calculation with two algorithms, records a private receipt in a disposable database, reopens it, rejects redispatch, and checks the result after closure. The expected matching is edges (0,2) and (1,3). The last command runs the regression suites. No command launches an experiment, requests model access or changes a research ledger. Disk paths, worker and method version pins must match the tested package.

## What to use

| Task | Start here |
|---|---|
| Read the public record | [Native snapshot](frameworks/native.json) and [historical data](benchmarks/archive.json) |
| Offer one local model or different advisory adapters | [Operator bridge](models/README.md) and [role instructions](agents/README.md) |
| Test a new method and preserve its failures | [Finite methods and comparison design](methods/README.md) and [regression controls](controls/README.md) |
| Build a private queue | [Durable receipts](ledger/README.md) and [offline policy](rules/policy.json) |
| Compare scheduling ideas without changing the main approach | [Independent design](redesign/README.md) |
| Inspect what can be compared | [Version and visibility rules](VERSIONS.md) and [finite profile](profiles/finite.json) |

The history contains 600 distinct original cases and 422 archived readings on 416 IDs. The other 184 have no reading in that ledger. Each entry retains its original identifier, cluster, verdict, source location and reading fields. Empty readings remain empty. A verdict and a reading are separate observations. Multiple gates on the same problem are correlated. No assumption set has been inferred from newer terminology. This snapshot is descriptive and previously visible. Never select it as a fresh confirmation set.

## Operating boundaries

The coordinator issues typed work, a solver proposes, another role checks, and a human reviewer decides any change in standing. A result digest alone cannot demonstrate a valid measurement. A fixed label, missing solver status, incomplete range or surrogate objective cannot justify a scientific negative. Keep exact inputs, typed evidence, alternative explanations and controls with the private review record.

Use independent mode for a blind comparison. Keep histories, answers, model sessions, prior metrics and other arms outside the worker. In an explicitly cooperative run a compatible checked receipt may inform pending work. Record the parent and charge both workers against one shared reservation. Such results depend on each other. Runtime hints can change scheduling only. Record measured movement, operational failures and advisory calibration separately. Do not change scoring, premises, or methods during evaluation.

Develop on synthetic or authorized development fixtures. Before a comparison, fix the statement, method, success criterion, controls, budget, multiplicity plan, exclusion reasons and fresh confirmation set. Report the entire trial family with negative results and missing observations. A changed premise creates a branch requiring its own review. The example learning loops stop after a bounded number of proposals. They cannot modify their own code, admit a result, activate a model or publish.

Keep all case-specific stores, secrets, reports and real requests outside the distribution. A local hash identifies content. It grants no authorship, authority or independent corroboration. The examples assume a trusted host and trusted code. They do not provide a general sandbox or tamper-proof storage. See the module guides for limitations.
