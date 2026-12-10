---
name: ultimate-data-workflow
description: Build import, ETL and data-transform scripts - validation, checkpointed batches, idempotent loads, a dead-letter table for bad rows, and reconciliation. Use for CSV/JSON imports, catalog loads and aggregation jobs.
argument-hint: "[import-script | etl-pipeline | aggregation | --batch | --dlq | --stream]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Data pipeline workflow

## Depth

- **Quick** (default): small-batch default. One script, a checkpoint and a dead-letter table. No queue or streaming platform.
- **Full**: large sources, strict ordering, or multiple consumers. Add byte-bounded streaming, staging tables and reconciliation reports. Kafka or other streaming systems only when the user asks for them.

## Inputs and invariants

Record source format/schema/version, source identity, expected size, max record size, destination constraints, ordering needs, privacy and replay semantics. Keep the user's storage. Try a small sample and a baseline before a full import.

Read in bounded chunks. A row cap alone does not bound memory: limit record bytes and batch bytes, and let backpressure reach the source. Reject oversized input before loading it whole.

## Default design: script + checkpoint + dead-letter table

1. **Script**: read source in batches (e.g. 500-5,000 rows), validate, transform, load. One run has a run ID, source checksum/version and counts (read / loaded / rejected).
2. **Checkpoint**: store the last committed offset or key in a table (or file for local jobs). Commit the batch and the checkpoint in one transaction when they share a database. Resume only if the source checksum and transform version match; otherwise start a new reconciled run.
3. **Dead-letter table**: rejected rows go to a table with run ID, source offset, schema/transform version, safe payload reference, reason, attempt count and timestamps. Restrict access, redact secrets, set retention.
4. **Stop rule**: set a maximum rejected share/count. A broken schema must stop the run, not quarantine the whole file. Stop on auth or infrastructure failure instead of dead-lettering everything.
5. **Replay**: reprocess dead-letter rows through the same validation and idempotency rules and record their disposition.

## Transform and load

- Validate against a versioned schema. Normalize timestamps with a documented source timezone; keep raw values when needed. Define decimal scale and rounding; not every currency uses cents.
- Keep transforms deterministic, or version external enrichment output. Define a natural dedup key, source revision and conflict rule; a blind upsert can replay old state over new data.
- Postgres: COPY into a staging table then a validated merge for large loads; direct upsert for small batches. Guard with a source revision; don't bump business timestamps on identical replay.
- Handle the last partial batch, duplicate keys inside a batch, timeouts/deadlocks and schema drift. Bound retries.
- State ordering and at-least-once assumptions; no exactly-once across independent systems.

A reusable Node batch sink is in [batch-sink.md](resources/ultimate-data-workflow/batch-sink.md).

## Verify

Test on a disposable database or local stack with a small sample: empty source, last partial batch, oversized record, malformed row, DB outage, crash after commit before checkpoint, replay, out-of-order revisions. Check that a flush failure fails the pipeline instead of hanging. Never test with a full production import or live services. Report actual row reconciliation (read = loaded + rejected + pending), peak memory on representative input and remaining recovery limits.

## Stop

Ask before running against production data, truncating or swapping tables, or spending on bulk services. Done when counts reconcile, a replay gives no duplicate rows and the dead-letter table explains every rejection.

## Handoffs

[ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) for schema and indexes, [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md) for live-table backfills, [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for test design.
