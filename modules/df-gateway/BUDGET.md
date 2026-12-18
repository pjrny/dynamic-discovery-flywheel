# Durable campaign limits

The [budget store](engine/budget.mjs) gives one trusted local coordinator a durable grant for each attempt. It stores only opaque digests, ceilings, timing and typed outcomes in a [kernel journal](../df-kernel/JOURNAL.md). It cannot send requests, verify a provider's bill, select a fallback or admit results.

Run the [synthetic checks](tests/budget.test.mjs) from this module with Node.js 24.

```sh
node --test tests/budget.test.mjs
```

## Bind a campaign

Use one private, durable `.sqlite` path per approved campaign. Keep the checkpoint anchor independently and pass it back as `expected` on resume. An earlier trusted prefix accepts a valid continuation. Without an anchor the store can check internal consistency and can initialize an empty file. Opening a fresh path would lose the existing limits.

```js
import { openBudget } from './engine/budget.mjs'
import { sha } from '../df-session/canonical.mjs'

export async function synthetic(path, expected = null) {
  const b = openBudget({
    path, expected, configDigest: sha('synthetic policy'), budgetMicroUsd: 0, maxRequests: 2,
  })
  try {
    const id = sha('synthetic attempt')
    const grant = b.reserve({
      id, routeDigest: sha('synthetic route'), requestDigest: sha('synthetic request'),
      maxMicroUsd: 0, shadow: true, nowMs: 10,
    })
    if (grant.dispatch) b.settle({ id, status: 'ok', costMicroUsd: 0, nowMs: 11 })
    return { grant, state: b.snapshot(), expected: await b.checkpoint() }
  } finally {
    await b.close()
  }
}
```

The binding covers the store format, validated configuration digest, budget and request cap. Verify the route, limits, clock and request against that configuration before reserving. The gateway's zero-spend policy requires verified zero prices, a zero budget and a zero reservation. Positive ceilings in the storage tests exercise accounting only.

## Grant once

* Use lowercase SHA-256 hex digests for `id`, `routeDigest`, `requestDigest` and `configDigest`. The attempt ID must remain stable through coordinator restarts. Use the same route digest for all requests sharing that route's cooldown. Never put secrets or raw inputs in this store.
* Use nonnegative safe integers for microUSD, request counts and milliseconds. Each attempt can produce two events, so twice the request cap must fit a safe integer. Supply nondecreasing `nowMs` values in commit order. Omit unused fields. Invalid arguments and conflicting repeats throw.
* Only a new committed reservation returns `{status: 'reserved', dispatch: true}`. An identical replay, including its original timestamp, returns `{status: 'duplicate', dispatch: false}`. A hold returns `{status: 'held', dispatch: false, reason}` with reason `requests`, `budget`, `cooldown`, `shadow` or `billing`. Holds consume nothing.
* An interruption between reservation and settlement keeps the entire ceiling and request slot committed. Inspect the original operation before supplying a verified settlement. Never resend an interrupted attempt. The caller owns idempotency of external effects. Await checkpoint and close operations before proceeding.

## Settle and stop

`settle({id, status, costMicroUsd, nowMs})` resolves the attempt against its original route and request. It returns `{status: 'settled'}` or `{status: 'duplicate'}` for an exact replay. Every committed reservation consumes a request slot even after timeout, throttle or failure. A later authorized attempt needs its own ID.

* Use `ok`, `error`, `schema_failure`, `timeout`, `rate_limited`, `safety` or `uncertain`. Report verified charges even on failures. Use `null` for any unknown bill. Use `uncertain` for an incomplete bill with a known partial charge. Either condition retains the unresolved reservation and blocks all new attempts. Any charge above the individual ceiling also blocks all new attempts. Pending work can still settle.
* For `rate_limited`, add a verified positive `retryAfterMs` duration. A new attempt may use the route at or after the latest reset. Omit the field when the reset is unknown to park the route indefinitely. A known zero bill leaves other approved routes eligible.
* The first rate decision follows 20 shadow settlements. Each rolling window of 20 shadow outcomes latches a shadow stop above 5% schema failures or above 3% timeouts. Two schema failures or one timeout suffice. A `safety` outcome stops the shadow branch immediately. These stops survive restart. There is no automatic reset.
* `snapshot()` separates outstanding attempts, known spend, reserved ceilings and remaining dispatchable funds. Circuit stops set available funds to zero. `spentMicroUsdExact` always preserves the decimal total. `spentMicroUsd` becomes null if an overrun takes the total outside safe integer range. The cooldown map shows unexpired reset times at the latest committed event and null for indefinite holds.
