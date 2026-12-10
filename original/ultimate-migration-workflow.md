---
name: ultimate-migration-workflow
description: Execute zero-downtime database schema migrations (Expand-Contract), Postgres lock-safe DDL, checkpointed idempotent data backfills, API version cutovers, and major framework or SDK upgrades with rehearsed rollbacks and parity verification. Triggers on "migration", "schema change", "zero downtime", "backfill", "upgrade sdk", or "/ultimate-migration-workflow".
argument-hint: "[schema | backfill | api-cutover | sdk-upgrade]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never execute destructive production DDL or drop live data without explicit authorization.

# Migration workflow

Move schemas, data, APIs, and frameworks forward without downtime, table-lock outages, data loss, or unrecoverable half-states.

## Choose the depth

- **Additive / low-risk migration** (new table, nullable column, concurrent index): verify lock safety, run on staging, verify rollback SQL, and deploy.
- **High-risk / live-table migration** (column split/rename, type change, NOT NULL/FK on large table, multi-million-row backfill, major SDK/API cutover): execute the full 5-stage Expand-Contract sequence with parity checksums and rehearsed rollback.

## 1. Classify blast radius & lock invariants

Before writing migration SQL or upgrade code, record:
- **Target & scale**: exact table row counts, write QPS, active readers/writers, and all consuming services/mobile versions.
- **Data invariants**: row counts, uniqueness/FK constraints, RLS policies, and business invariants that must hold at every intermediate step.
- **Backward-compatibility window**: how long old app/mobile binaries or services will still read/write the old shape.

## 2. Postgres lock-safety rules (never block production traffic)

| Operation | Unsafe (Blocks Traffic) | Zero-Downtime Safe Pattern |
|---|---|---|
| **Add index** | `CREATE INDEX ...` (blocks writes) | `CREATE INDEX CONCURRENTLY ...` (outside transaction block) |
| **Add NOT NULL / CHECK** | `ALTER TABLE ... ADD CONSTRAINT ...` (full table scan under `ACCESS EXCLUSIVE`) | `ADD CONSTRAINT ... NOT VALID;` -> `VALIDATE CONSTRAINT ...;` (only `SHARE UPDATE EXCLUSIVE`) |
| **Add FK** | `ADD FOREIGN KEY ...` | `ADD FOREIGN KEY ... NOT VALID;` -> `VALIDATE CONSTRAINT ...;` (index FK column first!) |
| **Add column with default** | Pre-PG11 or volatile default (`random()`, `clock_timestamp()`) | Non-volatile default is instant in PG11+; volatile defaults must be nullable + batched backfill |
| **Drop / rename column** | `ALTER TABLE DROP/RENAME COLUMN` while old code reads it | Expand-Contract: stop reading/writing in code deploy first, drop in a later migration |

**Mandatory DDL guard**: Always set short timeouts at the top of production migrations so a queued `ACCESS EXCLUSIVE` lock never piles up all app queries behind it:
```sql
SET lock_timeout = '2s';
SET statement_timeout = '30s';
```

## 3. Expand-Contract state machine (5 stages)

1. **Expand**: Add new nullable columns, tables, or concurrent indexes. Old and new code both work.
2. **Dual-write**: Deploy app code (or lightweight trigger) writing to both old and new shapes; reads still use old shape.
3. **Checkpointed Backfill**: Run an idempotent, batched backfill (`1,000–10,000` rows/batch by primary-key range, `50–200ms` sleep between batches, persisted cursor/checkpoint so interruption resumes cleanly).
4. **Verify Parity & Switch Reads**: Reconcile row counts and sampled/hashed values (`old == new` with `0` mismatches). Switch reads behind a feature flag/deploy and monitor latency + error rates.
5. **Contract**: Only after all old consumers are retired and the rollback window passes, drop legacy columns/triggers in a separate migration.

## 4. API & framework/SDK migrations

- **API cutovers**: Version routes (`/v2/`) or additive fields; emit RFC 8594 `Deprecation` and `Sunset` headers on legacy endpoints; track legacy traffic to zero before removal.
- **Framework / SDK upgrades** (Next.js, Expo SDK, Postgres): Pin exact before/after versions, read official breaking-change guides via [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md), run official codemods on an isolated branch, and verify full build + tests.

## 5. Rehearsed rollback & verification

- Test the forward migration **and** the compensating rollback SQL on a staging clone with production-like data volume.
- Note tool limits honestly: `prisma migrate resolve --rolled-back` only edits migration history metadata — it does **not** undo applied SQL. Always author explicit compensating SQL when needed.
- Post-migration checks: `EXPLAIN (ANALYZE, BUFFERS)` on affected queries, RLS policy verification, lint/typecheck/integration tests, and parity reconciliation.

## Role and handoffs

**Migration engineer.** Own expand-contract sequencing, lock safety, backfill resilience, and rollback rehearsal. Route architectural plans to [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md), query/index tuning to [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md), and post-cutover verification to [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md).

## Representative acceptance case

Split a live Postgres column into a normalized table on a 5M-row table: apply lock-timeout-guarded Expand DDL with `CONCURRENTLY` indexes, run a resumable batched backfill, prove 0 row/checksum mismatches, cut over reads with zero downtime, and rehearse the compensating rollback SQL on staging.
