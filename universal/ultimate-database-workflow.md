---
name: ultimate-database-workflow
description: Design schemas, tune slow queries, choose indexes, plan transactions and migrations, and check row-level security for SQL databases (Postgres first). Use for schema work, EXPLAIN analysis, pagination, locks and pooling.
argument-hint: "[table-schema | slow-query | --explain | --index | --migration]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Database workflow

## Depth

- **Quick** (default): one table, query or index. Inspect the current schema, make the change, check the plan, run targeted tests.
- **Full**: live data, tenant isolation, large tables, locks or recovery. Add cardinality baselines, a rehearsed migration and recovery path.

## Inputs and preflight

Identify engine/version, runtime role, migration tool, cardinality and skew, critical queries, concurrency, latency baseline, downtime allowance, backup/RPO/RTO and pooler. Keep the chosen database.

Before schema work on Supabase:
1. Run the Supabase MCP `list_tables` (verbose) to see the current schema.
2. Run `get_advisors` for `security` and for `performance`; record the findings that touch your tables.
3. If the MCP is unavailable, use the Supabase CLI (`supabase db diff`, `supabase db lint`) or read the migration files.

## RLS check (exposed tables)

- Every table in an exposed schema (e.g. `public`) has RLS enabled.
- Each table has policies for the intended roles only. A denied operation needs no policy; do not grant all CRUD to tick a box.
- Test with the actual runtime roles (`anon`, `authenticated`, service role): SELECT/INSERT/UPDATE/DELETE, `WITH CHECK`, tenant reassignment, views and `SECURITY DEFINER` functions. Service/owner roles bypass RLS.
- Tenant identity comes from verified auth or protected claims, never from request payload.
- Advisors help but do not prove isolation.

## Schema and query decisions

- Enforce local invariants with NOT NULL/UNIQUE/CHECK/FKs. Decide delete/cascade and retention on purpose.
- Money: decimal or integer minor units with explicit scale and rounding. Use timezone-aware instants.
- Select only needed columns. A sequential scan can be right for small tables or broad selections; don't add an index just because a table is large.
- Compare plans against real workload: selectivity, buffers, write cost, index size. Composite index order matters. Use partial, covering, GIN/GiST/BRIN only for matching operators.
- Keyset pagination needs a unique tie-breaker, matching index and null policy. OFFSET is fine for small admin lists.

```sql
SELECT id, title, created_at FROM events
WHERE tenant_id = $1 AND (created_at, id) < ($2, $3)
ORDER BY created_at DESC, id DESC LIMIT 50;
```

## Plans and blockers

Default to `EXPLAIN (FORMAT JSON)`. `EXPLAIN ANALYZE` runs the statement, including writes; use it on disposable data or a read-only transaction with timeouts, never on production writes. Record version, redacted parameters, stats freshness and the actual result. Fix estimate mismatches (statistics) before forcing plans.

Real blockers come from `pg_blocking_pids`:
```sql
SELECT blocked.pid AS blocked_pid, blocker.pid AS blocking_pid,
       blocked.wait_event_type, blocked.wait_event, blocker.state
FROM pg_stat_activity AS blocked
CROSS JOIN LATERAL unnest(pg_blocking_pids(blocked.pid)) AS p(blocking_pid)
JOIN pg_stat_activity AS blocker ON blocker.pid = p.blocking_pid;
```
Cancelling sessions needs authorization; a diagnostic is not permission.

## Migrations and recovery

Apply reviewed migrations with the production command; never run reset-capable dev tooling on production. Detect drift. Prefer expand-contract with bounded, resumable backfills and lock/statement timeouts (see [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md)). `CREATE INDEX CONCURRENTLY` cannot run in a transaction. Record the recovery path (code rollback, forward fix, backup/PITR) and avoid rollbacks that drop new writes.

## Pooling

Derive pool settings from provider limits, driver version and concurrency. Transaction pooling can break session state and some prepared statements. Don't hardcode a port or `connection_limit=1`.

## Verify

Schema/query diff, plan before/after, constraint and cross-tenant negative tests, advisor re-run. Report unavailable infrastructure checks as unverified.

## Stop

Ask before production writes, session kills, `DROP`, data deletes or spend. Done when plans and RLS tests pass and the recovery path is recorded.

## Handoffs

[ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md) for live-table changes, [ultimate-api-workflow](../ultimate-api-workflow/SKILL.md) for contracts, [ultimate-deployment-workflow](../ultimate-deployment-workflow/SKILL.md) for release.
