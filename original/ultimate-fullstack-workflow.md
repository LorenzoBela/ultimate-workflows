---
name: ultimate-fullstack-workflow
description: Build a full-stack feature as one vertical slice from UI through API and database - contracts, auth, persistence, retries, client states and partial-failure handling. Use for features that cross frontend and backend.
argument-hint: "[fullstack-feature | api-spec | database-schema | --monolith]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Fullstack workflow

## Depth

- **Quick** (default): one screen or endpoint with its data change. Smallest working slice, targeted tests.
- **Full**: new tenant/auth model, money, external effects, realtime or offline. Add idempotency, migration order and failure-injection tests.

## Inputs and version check

Identify the user-visible feature, acceptance cases, deployment topology, auth/tenant model, data sensitivity and external effects. Keep the existing stack. Define the smallest complete slice; don't scaffold Redis, offline sync or microservices without need.

Before giving version-specific advice, read the installed versions from `package.json` and the lockfile (e.g. `next`, `react`, the ORM, the auth library). Apply guidance for that version only; if a feature differs between majors (Server Actions, async request APIs, caching defaults), check the docs for the installed one.

## Boundaries and contracts

- Follow existing code organization. Handlers parse/serialize; services own decisions; skip layers that only forward calls.
- Use the existing transport (route handlers, server actions, tRPC, etc.). Specify runtime schemas, errors, auth, pagination, deadlines and retries. Generate types/clients when supported and check real consumers.
- Money: currency scale, representation, rounding and overflow. Don't assume two decimals.
- Authorize objects and properties inside server operations, not only in middleware. Client tenant IDs, prices and permissions are untrusted.

## Persistence and migration

Model keys, relationships, constraints, tenant scope, index patterns and retention. Use bounded transactions for local atomic changes. For external effects use durable operation/outbox state and reconciliation; a DB transaction does not cover a remote charge.

Use reviewed production migration commands; development reset tooling stays in development. Expand-contract keeps old and new revisions working (see [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md)). Take pool settings from the provider and driver limits.

## Backend behavior

Inspect the framework's middleware order. Cover request correlation, redacted logs, bounded parsing, CORS where needed, authentication, object authorization, abuse controls and validation before effects. Return safe errors. CSRF protection applies to cookie-authenticated mutations.

Duplicate-effect risks need idempotency: key scope, payload fingerprint, atomic uniqueness, mismatch rejection, defined crash outcome. Handle deadlines, cancellation, outages, write conflicts and size limits.

## Client and realtime

Use the current framework data model; keep secrets server-side and authorize inside actions. Define loading, error and empty states and optimistic rollback; don't fake local success when the server is down. Add offline storage only when needed, with conflict rules and replay. For SSE/WebSockets define reconnect/backoff, resume IDs, duplicate suppression and auth expiry.

## Verify

Run targeted tests and a disposable end-to-end slice: happy path, unauthenticated and cross-tenant access, invalid input, concurrent writes, duplicate retry, dependency timeout, optimistic rollback. Run the repo's typecheck, lint and build. TypeScript passing does not prove tenant isolation. Don't run suites that hit live services. Report contract/UI changes, actual results, migration order and unverified provider assumptions.

## Stop

Ask before deploying, running production migrations, deleting data or spending. Done when a cross-tenant mutation has no effect and an interrupted mutation retried leaves one result the UI reconciles to.

## Handoffs

[ultimate-api-workflow](../ultimate-api-workflow/SKILL.md) for contracts, [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) for schema, [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for tests, [ultimate-frontend-workflow](../ultimate-frontend-workflow/SKILL.md) for UI polish.
