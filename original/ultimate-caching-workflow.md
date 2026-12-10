---
name: ultimate-caching-workflow
description: "Add or fix caching for a measured latency or load problem: define freshness, add one cache layer, prevent stampedes, invalidate safely and measure. Use when a slow operation justifies caching."
argument-hint: "[cache-strategy | latency-issue | --stampede | --swr | --redis]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# Caching workflow

**Depth.** Quick (default): one operation, one cache layer, a TTL and an invalidation rule. Full: shared or multi-tenant data, or several layers, with stampede and outage handling.

**Measure first, then add one layer at a time.** Record the baseline latency and query rate, add the cheapest layer that fixes it (framework or process cache before a shared cache, shared cache before CDN), re-measure, and add another only if the target is still missed. Do not build L1+L2+L3 up front.

## Inputs and freshness contract

Start with the slow operation, representative key distribution, deployment topology, data sensitivity, baseline latency/query rate and acceptable staleness. Specify tenant/user partitioning, serialization/schema version, size cap, TTL or explicit lifecycle, negative-cache policy and cache failure behavior. Cache only if evidence justifies added consistency complexity. Keep existing provider and client.

## Choose the relevant layers

- Process-local LRU: bound bytes and entries; instances do not share invalidations. Ephemeral memory is an optimization, never durable state.
- Shared cache: account for region latency, eviction, connection limits and outage. Key by authorization scope and schema version; never place secrets in keys/logs.
- CDN: cache public representations with correct cache key and `Vary`; private/authenticated responses need explicit safe policy. Review cookies, cache poisoning and header behavior on the actual CDN.
- Framework cache: check installed version and current invalidation semantics. Do not copy an old `revalidateTag` signature into another framework/version.

Measure hits, misses, eviction, stale serves, backend amplification and p50/p95/p99 latency against the baseline. No universal hit-rate or latency guarantee applies.

## Owner-safe bounded stampede protection example

Executable JavaScript with an injected adapter. Adapter operations accept `{signal}` and MUST honor it with bounded network timeouts. Contract: `get(key, options)`, `set(key,value,{ttlSeconds,signal})`, `tryAcquire(key,token,{leaseMs,signal})`, `releaseIfOwner(key,token,{signal})`. Last two are atomic Redis SET NX PX and token compare/delete (Lua or supported conditional-delete), not GET then DEL. Tokens must be unique per acquisition. Use null as a miss; encode cached null explicitly if needed.

```javascript
import { randomUUID } from 'node:crypto';
import { setTimeout as delay } from 'node:timers/promises';

export async function fetchWithStampedeProtection({
  cache, key, fetcher, ttlSeconds = 300, leaseMs = 10000,
  waitMs = 15000, signal,
}) {
  if (!(ttlSeconds > 0 && leaseMs > 0 && waitMs > 0)) {
    throw new RangeError('Positive TTL, lease and wait budgets required');
  }
  const bounded = signal
    ? AbortSignal.any([signal, AbortSignal.timeout(waitMs)])
    : AbortSignal.timeout(waitMs);
  const lockKey = `lock:${key}`;
  while (true) {
    bounded.throwIfAborted();
    const cached = await cache.get(key, { signal: bounded });
    if (cached !== null) return cached;
    const token = randomUUID();
    if (await cache.tryAcquire(lockKey, token, { leaseMs, signal: bounded })) {
      try {
        const fresh = await fetcher({ signal: bounded });
        bounded.throwIfAborted();
        await cache.set(key, fresh, { ttlSeconds, signal: bounded });
        return fresh;
      } finally {
        // Cleanup gets a separate short budget after caller cancellation.
        // Failure leaves a lease to expire; it must not mask the main result.
        try {
          await cache.releaseIfOwner(lockKey, token, {
            signal: AbortSignal.timeout(500),
          });
        } catch { /* Report through adapter telemetry without leaking keys. */ }
      }
    }
    await delay(50 + Math.floor(Math.random() * 100), undefined, { signal: bounded });
  }
}
```

This sample bounds waits with cooperative adapters on a compatible Node runtime; it does not stop a fetcher that ignores cancellation. Lease expiry can allow duplicate computation, and a late writer can overwrite fresher data. Use it for recomputable data only where the freshness contract tolerates this. For stronger ordering, add atomic ownership/fencing checks at publication or version checks enforced by the destination; do not use the mutex as payment correctness. Lease renewal must compare owner and have a maximum lifetime.

Atomic conditional-release Lua adapter fragment (illustrative; bind through the installed client and verify server support):

```lua
if redis.call('get', KEYS[1]) == ARGV[1] then
  return redis.call('del', KEYS[1])
end
return 0
```

## Invalidation and recovery

Document the database commit/cache invalidation race. Synchronous eviction can fail after commit or be followed by a stale read's cache publication. Use versioned values, durable invalidation/outbox, bounded stale TTL or bypass according to the required consistency. Specify L1 propagation and retry/repair; do not claim a cross-system transaction.

Choose fail-open to backend, serve-stale within an explicit age bound, or fail-closed for sensitive data. Protect the origin from outage traffic with concurrency/rate limits and circuit behavior. Never turn cache unavailability into an unbounded retry.

## Acceptance evidence

Inject lease expiry: A's cleanup cannot remove B's newer lock. Exercise cancellation, hung adapter, backend rejection, cache outage, tenant partition, negative cache and stale publication. Record actual deadline behavior and freshness limits. Compare load tests on equivalent workload; report untested provider adapter/lease assumptions. Roll back by disabling the cache or moving namespace while monitoring backend capacity.

Source: [Redis lock ownership and expiry](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/).

## Verify and stop

Verify with targeted tests for the cache code (hit, miss, expiry, invalidation, tenant partition) and a before/after measurement on the same workload; never run suites that hit live services. Stop and ask before adding a new cache service, caching authenticated or sensitive data, or any push or deploy. Done when the target is met and the freshness contract and rollback are written down.

## Role and handoffs

**Caching and latency engineer.** Own freshness, contention, and stale writes. Use [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) and [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Pause refresher A past lease expiry, let B publish, then release A. Require an atomic owner check or monotonic fence at the write boundary. Assert B remains visible and tenant keys cannot cross.
