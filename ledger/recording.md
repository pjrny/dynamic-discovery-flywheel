# Recording an observation without changing a grade

[Native fields](../docs/ledger-exchange.md) · [Example companion receipt](research-44-verification.json) · [Compatibility](../compatibility/README.md)

The example is a read-only companion to a released report. Preserve the native nine columns and optional run_count. Never splice technical events directly into the gate ledger.

1. **Identify.** Bind source repository and commit, original run when known, case, stage, scope, metric, controls and the public artifact digest. Identify the evidence class independently of the method. Use null with a reason where event-time metadata is unavailable.
2. **Deduplicate.** Use a stable source run, case, stage, context and evidence key. Identical returns count once. Different data under one identity require a retained conflict. A later correction points to the earlier immutable event.
3. **Check authority.** Reject withdrawn work and failed controls. Separate pending, rejected, resource-limited and checked states. Keep a checked prefix on interruption. Never infer a negative result from an unattempted case.
4. **Record dependencies.** Keep cooperation, shared references, training exposure and independent evaluation distinct. Preserve both readings at disagreement. An unknown dependency record cannot establish independence.
5. **Review for publication.** Include only public evidence references, bounded conclusions and uncertainty. Keep sensitive metadata, private run identifiers and internal costs outside the public export. Follow the native exchange rule for run counts.
6. **Admit separately.** A receipt can be internally consistent while the underlying claim remains unresolved. Only the applicable governed review can change a method, register, score or scientific ledger.

The example receipt is bound to the public report, not to newly invented execution pins. Its original grade is null. The checker accepts exactly that historical scope and no live submissions.
