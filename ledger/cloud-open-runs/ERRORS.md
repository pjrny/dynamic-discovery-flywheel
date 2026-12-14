# Public error and recovery log

Use the held and refusals columns in each [daily record](./README.md) and the [live overview](https://flywheel-overview.message-0ad.workers.dev/#loops). The public projection omits provider payloads and individual case identities. A closed hold counts once. The refusal column counts events, so one unresolved job can have multiple refusals.

| Signal | Treatment |
|---|---|
| Wrong answer, malformed output or missing finish | Hold the job and continue to a different pending exercise. |
| Uncertain delivery or interrupted durable reservation | Close the job on hold. Do not submit it again. Repeated uncertainty pauses the lane until the next UTC day. |
| Explicit rate or quota rejection | Defer the uncompleted job. Honor the longer of the local delay and the provider's retry guidance. After eight explicit refusals close it on hold. |
| Unexpected model, price, provider or credential state | Pause that lane. Never select a paid fallback. |
| Unavailable or contradictory published totals | Keep verified records. Reject unknown fields, nonzero spend, repeated dates, partial provider sets and conflicting existing files. |

No error category changes scientific evidence. An operational failure says nothing about a mathematical claim.
