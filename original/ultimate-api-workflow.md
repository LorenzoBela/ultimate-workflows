---
name: ultimate-api-workflow
description: Design and change API contracts - REST route handlers by default, with schemas, errors, compatibility, versioning, idempotency and retries. GraphQL and gRPC are optional branches. Use when adding or changing endpoints.
argument-hint: "[rest-endpoint | contract-change | idempotency | --graphql | --grpc]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# API workflow

REST over HTTP (framework route handlers) is the default. GraphQL and gRPC apply only when the project already uses them or the user asks: see [GraphQL and gRPC branches](resources/ultimate-api-workflow/graphql-grpc.md).

## Depth

- **Quick** (default): one internal endpoint or a compatible additive change. Schema, auth, error cases, targeted test.
- **Full**: public or multi-consumer contract, breaking change, or duplicate-sensitive side effects. Add schema diff, old-client check, deprecation plan and idempotency design.

## Inputs and scope

Identify consumers, deployed contract versions, auth context, side effects, retry behavior, compatibility window and any existing gateway. A small endpoint does not need a new gateway or version layer. Use the repository's own validator and client generator.

## Contract decisions

1. Define request/response schemas, authorization and error cases before handler code. Use OpenAPI and HTTP semantics for REST.
2. Pick a version policy that fits existing clients (additive fields, path version, or header). Don't add heavy version-transformation layers unless clients need them.
3. Compatibility covers enum growth, nullability, field removal, pagination order, numeric precision and generated clients. Run a schema diff and an old-client check. Deprecation needs an owner, notice period, usage evidence and removal gate.
4. Errors: RFC 9457 Problem Details with stable `type`, right status, trace ID and a safe message. No internals.
5. Bound body size, page size, deadline and concurrency. Send `Retry-After` when throttling. Trust forwarded headers only from configured proxies. Never trust caller-supplied identity.

## Idempotency and side effects

Decide which operations need deduplication; PUT does not need an extra key by default. For costly or non-repeatable effects define: scope (principal + operation + key), key syntax, retention by retry horizon, and a payload fingerprint.

- Create a unique operation record in the same transaction as the local mutation. Concurrent duplicates must not both run. Same key with a different payload is a conflict.
- Model pending, succeeded, retryable failure and terminal failure; define replay, in-progress response, lease recovery and expiry. A response cache alone cannot guarantee one charge.
- For external effects use the provider's idempotency feature plus a durable outbox; reconcile unknown outcomes before retrying. No exactly-once across independent systems.
- Authenticate and authorize before replaying a stored response. Redact secrets; bound stored size.

## Misuse-resistant design

- Apply [sharp-edges](../trailofbits-security/plugins/sharp-edges/skills/sharp-edges/PLAYBOOK.md) to public endpoints, SDK methods and config: no silent verification bypass (empty key meaning permissive), no stringly-typed security values, no ignorable errors.
- For contract evolution see [api-and-interface-design](../addyosmani-skills/references/api-and-interface-design/PLAYBOOK.md) and [deprecation-and-migration](../addyosmani-skills/references/deprecation-and-migration/PLAYBOOK.md). For HTTP/RPC framing, cache keys and webhook verification see [WEB-PROTOCOL-AND-AUTH.md](../security-audit/WEB-PROTOCOL-AND-AUTH.md).

## Verify

Targeted tests with the repo's runner: unauthorized and cross-tenant access, malformed and oversized input, timeout, rate limit, and two concurrent requests with the same key giving one effect (changed payload rejected). Run schema diff and an old client against the new contract. Disposable environments only.

Report the contract diff, actual commands and results, idempotency storage boundary and untested assumptions. Roll out compatible handlers first and keep a rollback that is compatible with committed data.

## Stop

Ask before breaking changes to deployed contracts, removing endpoints, deploying or changing a gateway. Done when the diff is compatible (or the break is approved), tests pass and duplicates produce one effect.

## Handoffs

[ultimate-database-workflow](../ultimate-database-workflow/SKILL.md) for storage, [ultimate-fullstack-workflow](../ultimate-fullstack-workflow/SKILL.md) for UI-to-data slices, [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for test design, [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md) for deep auth review.
