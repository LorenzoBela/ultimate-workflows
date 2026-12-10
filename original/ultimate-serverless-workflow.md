---
name: ultimate-serverless-workflow
description: Build and deploy serverless backends and edge/cloud functions - environment checks, RLS or security rules, retries, durable steps, migrations and rollback. Use for functions, hosted databases and event handlers.
argument-hint: "[supabase-deploy | prisma-migrate | --edge | --pgbouncer | firebase-rules]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Serverless backend workflow

## Depth

- **Quick** (default): one function or policy change. Preflight, change, run locally, targeted test.
- **Full**: new event flow, multi-step jobs, tenant data or migrations. Add durable-step design, retry/DLQ rules and recovery rehearsal.

## Preflight

Identify provider, project, environment, runtime, execution limits, auth, schema tool and owner. Discover which MCP or CLI tools exist; don't assume tool names. Keep the user's provider; Supabase is the common case here and Firebase is optional, not assumed. Confirm the target before any mutation and never print keys or connection strings.

Separate local emulator, staging and production. Reading config does not prove deployment.

## Supabase CLI fallback (MCP down)

When the Supabase MCP is unavailable, use the CLI against the confirmed project:
- `supabase functions serve` to run functions locally.
- `supabase functions deploy <name>` to deploy (production needs authorization).
- `supabase secrets set` for secrets (names only in logs).
- `supabase start` / `supabase db reset` for a local stack; `supabase db diff` / `supabase db push` for migrations.
- `supabase link --project-ref <ref>` first; check the linked ref matches the intended project.

## Data and migrations

Use the provider's supported driver/pooler. Ports, URL flags and prepared-statement support vary; verify transaction vs session limits. Develop migrations locally; apply reviewed ones with the production deploy path; never run reset-capable tooling on production. Use expand-contract and timeouts (see [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md)). Down SQL is not automatically lossless; plan forward fix or restore.

## Authorization and policies

For client-exposed Postgres use least-privilege grants and RLS. Firebase needs its own rules and emulator tests; don't paste SQL there.

Tenant identity comes from verified auth or protected claims. Test all CRUD, tenant reassignment, views, functions, service-role bypass and expired credentials. Advisors are not proof.

```sql
ALTER TABLE tenant_records ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_scope ON tenant_records
FOR ALL TO authenticated
USING (tenant_id = ((auth.jwt() -> 'app_metadata' ->> 'tenant_id')::uuid))
WITH CHECK (tenant_id = ((auth.jwt() -> 'app_metadata' ->> 'tenant_id')::uuid));
```
Illustrative: verify the claim is server-maintained. Claims can be stale until token refresh; sensitive actions may need a live membership check.

## Functions, events and durable steps

Keep state outside ephemeral memory. Bound body size, concurrency, external calls and runtime to provider limits. Verify event signatures (raw body if required) and deduplicate by event ID. Expect retries, duplicates and out-of-order delivery.

For multi-step or delayed work use a durable queue/workflow engine. Define step IDs, retryable vs terminal failures, attempt budget, timeout, DLQ/alerts and compensation. Persist before acknowledging.

## Deploy and recover

Verify secret names exist without exposing values. Keep revision and schema compatibility. Rollback cannot undo emitted events or charges. Without deployment access, deliver reviewed source/config and mark deployment checks incomplete.

## Verify

Local emulator/unit tests plus a disposable integration run: tenant CRUD, duplicate and out-of-order events, timeout, credential expiry, partial workflow failure. Never test against live services or production data.

## Stop

Ask before deploying, pushing migrations, setting secrets, deleting resources or spending. Done when allowed and forbidden operations behave correctly under the real runtime role and redelivery causes no duplicate effect.

## Handoffs

[ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) for schema/query work, [ultimate-deployment-workflow](../ultimate-deployment-workflow/SKILL.md) for release, [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md) for deep policy review.
