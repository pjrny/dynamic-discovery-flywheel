# Harness — the Rust organizer (SPEC ONLY, not built)

Per phase2-design §5.2: a single deterministic Rust binary with five
responsibilities and **no discovery logic of its own**:

| Component | Responsibility |
|---|---|
| Scheduler | Path queue; budget shares by decision score; lease discipline; M6 unlock rule; PEAKING freeze |
| Cost ledger | Actuals per function call vs cost classes; halts a path at cap, never silently overruns |
| Gate runner | Executes evaluators/verifiers; scores q against the pre-registered rubric; writes results.jsonl; the only component allowed to mark an artefact certified |
| Signal detector | Runs the §2.4/addendum-§3.1 detectors over new artefacts and ledger data; emits signals.jsonl events |
| Belief updater | Recomputes beliefs.toml from the logs; deterministic and replayable |

Design constraint: deliberately boring — no LLM inside the trust path. LLM
components are workers the organizer schedules, never the organizer itself.

Two-gate kernel design (§5.4): Anneal (google/anneal) for the organizer's
small deterministic core only (alpha; pointer-free scalar subset; unaudited —
do not claim coverage that does not exist); Lean kernel for proof artefacts;
the human statement-fidelity gate above both, mandatory and never automated.

Week 1 ran without the organizer: batches were executed by an agent writing
the same state files by hand. The log formats in `state/` and
`problems/*/paths/*/results.jsonl` are the contract the organizer must
replay when it is built.
