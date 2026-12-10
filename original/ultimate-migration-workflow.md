---
name: ultimate-migration-workflow
description: Plan and run schema migrations, data backfills, API cutovers and framework or SDK upgrades without downtime or data loss, using expand-contract steps, lock-safe Postgres DDL and a rehearsed rollback. Use for migrations and backfills.
argument-hint: "[schema | backfill | api-cutover | sdk-upgrade]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never execute destructive production DDL or drop live data without explicit authorization.

# Migration workflow

Move schemas, data, APIs, and frameworks forward without downtime, table-lock outages, data loss, or unrecoverable half-states.

## Depth

- **Quick** (default): additive, reversible change (new table, nullable column, concurrent index). Check lock safety, run on a local or staging copy, write the rollback SQL, deploy.
- **Full**: live-table change (column split/rename, type change, NOT NULL/FK on a large table, big backfill, major SDK/API cutover). Run the 5-stage expand-contract sequence with parity checks and a rehearsed rollback.

## 1. Classify blast radius

Record before writing SQL or upgrade code:
- Target and scale: row counts, write rate, readers/writers, consuming services and app versions.
- Invariants: uniqueness, FKs, RLS policies and business rules that must hold at every step.
- Compatibility window: how long old binaries or services still use the old shape.

## 2. Postgres lock-safety rules

| Operation | Unsafe | Safe pattern |
|---|---|---|
| Add index | `CREATE INDEX` (blocks writes) | `CREATE INDEX CONCURRENTLY` (cannot run inside a transaction) |
| Add NOT NULL / CHECK | plain `ADD CONSTRAINT` (full scan under `ACCESS EXCLUSIVE`) | `ADD CONSTRAINT ... NOT VALID;` then `VALIDATE CONSTRAINT` |
| Add FK | plain `ADD FOREIGN KEY` | `NOT VALID` then `VALIDATE CONSTRAINT`; index the FK column first |
| Add column with default | volatile default (`random()`, `clock_timestamp()`) | non-volatile default is instant on PG11+; otherwise nullable plus batched backfill |
| Drop / rename column | while old code still reads it | stop reading/writing in a code deploy first, drop in a later migration |

Set short timeouts at the top of production migrations so a queued `ACCESS EXCLUSIVE` lock does not stall all queries:
```sql
SET lock_timeout = '2s';
SET statement_timeout = '30s';
```

## 3. Supabase path

1. Make the change locally or in the dashboard, then generate the migration file with `supabase db diff -f <name>`. Read the generated SQL before committing it.
2. Rehearse on a local stack: `supabase start`, then `supabase db reset` (replays every migration and seed). Or rehearse on a Supabase branch. Never rehearse on production.
3. `CREATE INDEX CONCURRENTLY` cannot run inside a transaction, and each migration file runs in one. Put it alone in its own migration file with no other statements.
4. Apply to the remote project only with authorization (`supabase db push`, or the Supabase MCP `apply_migration`). Check RLS on new tables before pushing.

## 4. Expand-contract (5 stages)

1. **Expand**: add nullable columns, tables or concurrent indexes. Old and new code both work.
2. **Dual-write**: write both shapes (app code or a trigger); reads still use the old shape.
3. **Backfill**: idempotent batches (1,000-10,000 rows by primary-key range, 50-200 ms pause), with a persisted checkpoint so an interrupted run resumes.
4. **Verify and switch reads**: reconcile counts and sampled/hashed values (0 mismatches). Switch reads behind a flag or deploy and watch latency and errors.
5. **Contract**: after old consumers are gone and the rollback window has passed, drop legacy columns/triggers in a separate migration.

## 5. API and framework/SDK migrations

- API cutovers: version routes or add fields; send `Deprecation` and `Sunset` headers on legacy endpoints; track legacy traffic to zero before removal.
- Framework/SDK upgrades: pin before/after versions, read the official breaking-change guide ([ultimate-research-workflow](../ultimate-research-workflow/SKILL.md)), run official codemods on a separate branch, then build and run targeted tests.

## 6. Rollback

- Test the forward migration and the compensating rollback SQL on a copy with production-like volume.
- `prisma migrate resolve --rolled-back` only edits migration history; it does not undo applied SQL. Write explicit compensating SQL.
- After migrating: `EXPLAIN (ANALYZE, BUFFERS)` on affected queries (on a copy), RLS check, typecheck, targeted tests, parity reconciliation.

## Verify

Run the migration on a local stack or copy, then the rollback SQL, then the affected queries and targeted tests. Never run suites that hit live services.

## Stop

Ask before any production apply, push, `DROP`, data delete or paid branch/compute. Done when parity shows 0 mismatches, the rollback is rehearsed and the contract stage is scheduled or complete.

## Handoffs

[ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md) for architecture plans, [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) for query/index tuning, [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) for post-cutover review.
