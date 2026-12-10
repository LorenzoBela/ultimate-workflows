---
name: ultimate-migration-workflow
description: Execute zero-downtime database schema migrations, checkpointed data backfills, API version cutovers, and major framework or SDK upgrades with rehearsed rollbacks and data-integrity verification. Triggers on "migration", "schema change", "zero downtime", "backfill", "upgrade sdk", or "/ultimate-migration-workflow".
argument-hint: "[schema | backfill | api-cutover | sdk-upgrade]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization and never run destructive production DDL without explicit approval.

# Migration workflow

Move schemas, data, APIs, and frameworks forward without downtime, data loss, or unrecoverable half-states.

## 1. Classify risk & lock invariants

Record before touching anything:
- **Target**: DB schema, data backfill, API contract, or framework/SDK version.
- **Blast radius**: table row counts, active readers/writers, lock duration risk, and backward-compatibility window.
- **Data invariants**: row counts, checksums, uniqueness/FK constraints, and RLS/auth rules that must hold before, during, and after.

## 2. Zero-downtime DB schema evolution (Expand-Contract)

Never drop/rename live columns or hold long `ACCESS EXCLUSIVE` locks on hot tables:
1. **Expand**: Add nullable columns, new tables, or `CREATE INDEX CONCURRENTLY` (backward-compatible with currently deployed code).
2. **Dual-write & Backfill**: Deploy code that writes both old and new shapes; run an idempotent, batched, checkpointed backfill script (throttled to protect DB IOPS/locks).
3. **Verify parity**: Reconcile row counts and sampled/hashed values between old and new columns until mismatch = 0.
4. **Switch reads**: Flip reads behind a controlled gate/deploy and monitor error rates and query plans.
5. **Contract**: Only after all old consumers are gone and the rollback window passes, drop legacy columns/triggers in a separate migration.

## 3. Framework, runtime & API migrations

- Pin exact before/after versions and read official migration guides/breaking changes via [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md).
- Run official codemods in an isolated branch, fix type/build errors incrementally, and preserve API backward compatibility (versioned routes or deprecation headers) until all clients migrate.

## 4. Rehearsed rollback & verification

- Test the full migration + rollback/compensating SQL on a staging clone with production-like volume.
- Note tool limits honestly (e.g., `prisma migrate resolve --rolled-back` updates history metadata; it does not undo applied SQL).
- Verify post-migration: lint, typecheck, integration tests, `EXPLAIN (ANALYZE, BUFFERS)` on affected queries, and data-parity checks.

## Role and handoffs

**Migration engineer.** Own expand-contract sequencing, backfill safety, and rollback rehearsal. Route large architectural plans to [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md), DB tuning to [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md), and post-cutover checks to [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md).

## Representative acceptance case

Split a live Postgres column into a normalized table: expand schema without blocking writes, run a resumable batched backfill, prove zero row-count/checksum drift, switch reads cleanly, and document the exact compensating rollback SQL.
