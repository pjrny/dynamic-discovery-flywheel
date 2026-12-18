# Stateless role gateway 1.0

A coordinator can validate a single-turn proposal, keep role inputs separate and bind each attempt to the approved configuration and run context. This is an optional interface for the [original Flywheel](../../docs/index.md). It leaves the research roster, scoring rules and ledgers unchanged. It has no startup hook, scheduler or embedded provider credentials.

## Reproduce offline

Use Node 24.19+ in the 24 series from the checkout root. The example and tests require no npm installation, HTTP listener, network connection, model or account.

~~~sh
cd modules/df-gateway
node example.mjs
node --test tests/gateway-roles.test.mjs
node --test tests/*.test.mjs
~~~

The example checks seven steps through six configured roles. It uses generated HTTP responses in memory, accepts only untrusted proposals, scores a finite anonymous example, reopens the journal and suppresses a duplicate. The paper and analytics examples both hold. It neither contacts an endpoint nor measures model quality. Keep the generated fixture authority out of deployments.

## Follow a request

| Stage | Interface | Boundary |
| --- | --- | --- |
| Configuration | [Policy](engine/provider-schema.mjs) and [example](config/providers.example.json) | Pin models, revisions, families, providers, budget, shadow and isolation requirements before starting. |
| Request | [Role templates](06_runtime_agent_prompts/blinder.md) and [strict packet parser](engine/role-runner.mjs) | A fresh two-message request contains one checked template and one data packet. No conversation memory, previous outcome, scratchpad, execution tool or model debate is added. |
| Review | [Blind gate](BLIND.md) | A audits a surface. B proposes a typed relation. Only a checked capability opens a separate C request. The coordinator ranks eligible proposals with exact fractions. |
| Spending | [Campaign store](BUDGET.md) | Reserve before I/O and checkpoint before sending. A single unresolved operation holds the active gateway. Preserve its receipt through recovery. |
| Trace | [Operational counters](TRACE.md) | Store sizes, times and fixed states. Do not collect raw model reasoning, prompts, headers or model responses. |
| Transport | [Host integration](HOST.md) | Requires an explicit authority, approved digest, fresh cache isolation and caller-supplied HTTP transport. The example has no live transport. |

## Role boundaries

- **Blinder** receives a cleared atomic claim. The curator keeps identifying metadata, revisions and source links outside this interface. The returned 48-bit slots are proposals. Verify collisions and construct the typed graph separately before A or B.
- **Solver** accepts a finite plan with separate positive and negative controls. The optional XML envelope accepts one control pledge, a manifest and a CDATA artifact. The adapter returns only the artifact digest. No proposed code is imported or run. Preserve the original separately in quarantine if authorized. Desk-only, formal proof builds and locked methods cannot enter this adapter.
- **A, B and C** use three different pinned templates. B and C share the matcher route but never a conversation. A must pass and B must have a checked witness before C can receive a proposed swap. Numeric scores, evidence and the binding map remain with the host.
- **Paper review** requires eight ordered phase records with evidence references or explicit missing states. Any gap forces a hold. Full source material remains with a subject-aware curator. This compact exchange cannot substitute for the underlying paper review.
- **Analytics** accepts the five closed directions of the [existing measurement protocol](../df-governance/PROMOTION.md). Preserve eligibility, clusters and exclusions upstream. A threshold miss or exposure problem holds the recommendation. No recommendation changes the scientific ledger.

All templates in this module are newly written compact contracts. Their [hashes](engine/prompt-pins.mjs) are checked before use. All outbound roles require fresh packet preparation. A checked reply remains `UNTRUSTED_PROPOSAL` with activation and admission disabled. Research, deployment and external distribution require separate authority.
