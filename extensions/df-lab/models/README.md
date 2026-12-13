# One model, several advisory roles

Use a local operator or a trusted offline host with an existing model. No model files or external client are included. Run from the kit root. The host must start a fresh context per card, disable tools and cross-card memory and enforce its own timeout and resource limit. A callback inside the controller has Python process privileges. Never load a proposed program from a response.

```python
from models import consult

# provide your approved local adapter and digest
review = consult(local_answer, model_configuration_sha256)
```

The callback receives a single ASCII JSON byte string. Read its brief, rules and input. Return ASCII JSON bytes with exactly the matching request token and an answer object matching the declared output. For the first synthetic question the answer object has the boolean field `anchored`. Abstain by stopping. For a manual or line-oriented adapter use `python -B -m models MODEL_CONFIGURATION_SHA256` and supply one JSON reply per card on stdin. Use the actual lowercase 64-character digest of your approved model and runtime declaration.

The seven cards concern a synthetic source anchor, missing witness, coordinate eligibility, dependency audit, possible transfer, method prerequisites and prediction. R1 means required and R2 means tested. For the synthetic coordinate fixture, A1 permits V1 and A2 permits V3. The host can supply a separate trusted adapter and lineage for a role using `overrides={"blind_match": (other_answer, other_digest)}`. Projector, broker, checks, governance and admission remain outside the model interface. A deterministic worker checks each reply. A disagreement remains visible and the whole request is held. A malformed reply aborts. No result is graded or persisted by this tutorial. Original solver authorization, evidence and operator decisions belong outside it.

The [capability list](catalog.json) distinguishes the optional connections. All remote paths are disabled. A proposed free-only edge deployment needs explicit allowlisting, secret storage, zero-cost enforcement, rate and cumulative resource limits, a cutoff and separate authentication tests. No automatic fallback to another model. A manual model handoff is distinct from a discovery service. Do not copy a private research record into either.

`python -B -m unittest models.test_team` uses a deterministic stand-in to test routing and rejection. It does not evaluate model quality.
