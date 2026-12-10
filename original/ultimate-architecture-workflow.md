---
name: ultimate-architecture-workflow
description: "Design system boundaries, domain models, event flows and ADRs, and compare options when a choice is unsettled (alternatives, sensitivity, bounded spikes). Use for architecture decisions or an open design choice."
argument-hint: "[system-boundary | event-flow | adr]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# System architecture and domain boundaries

## Depth

Quick (default): one decision, a short comparison and a recommendation. Full: boundary changes, event delivery, migrations or lasting decisions, with ADR and spike. Task breakdown belongs to [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md); this skill owns boundaries, alternatives and ADRs.

Use for architecture decisions, domain models and event flows. Start from the actual system and the simplest viable boundary, including an existing modular monolith. Distributed services, event buses, DDD and three C4 diagrams are choices to justify, not prerequisites for every change.

## Inputs

Record business outcome, current implementation and topology, deployment/runtime constraints, data ownership, authorization boundaries, availability/latency/recovery needs, workload evidence and migration limits. Separate measured facts from estimates. Use focused evidence for a narrow technical question and comparative research for a material design decision.

## Compare options when a choice is unsettled

Skip when the implementation is already settled; do not invent alternatives. Brainstorming does not authorize cloud provisioning or production experiments.

1. Include the do-nothing or incremental option as a baseline, plus two to four genuinely different feasible options. State why an option violates a hard constraint instead of scoring it low.
2. Per option record mechanism, operational cost, failure modes, reversibility, performance evidence and unknowns. Use a decision matrix only if it clarifies; label scores measured, estimated or unknown.
3. Check sensitivity: vary plausible weights or assumptions and disclose if the winner changes. A narrow lead is not decisive.
4. Recommend one option with accepted tradeoffs, rejected alternatives and the observation that would change the decision.
5. List credible risks with mitigation, owner and trigger. A short pre-mortem is enough.
6. When one uncertainty decides the outcome, run a bounded spike in an isolated workspace. Write down the question, dataset/environment, time/cost limit and success criterion first; capture actual results; do not merge exploratory shortcuts; remove only owned disposable code.

When requirements or vocabulary are unclear, use [grill-with-docs](../mattpocock-skills/references/engineering/grill-with-docs/PLAYBOOK.md) (or [grill-me](../mattpocock-skills/references/productivity/grill-me/PLAYBOOK.md) for non-code decisions); store glossary and ADR notes in the project record, `docs/` or the scratchpad. Pressure-test with [idea-refine](../addyosmani-skills/references/idea-refine/PLAYBOOK.md) and [doubt-driven-development](../addyosmani-skills/references/doubt-driven-development/PLAYBOOK.md).

## 1. Boundaries and decisions

- Identify core, supporting and generic capabilities when domain modeling helps. Use shared terminology and explicit business invariants.
- Compare a local module boundary with remote/event-driven alternatives. Consider transactions, operational ownership, coupling, consistency, deploy independence and failure isolation.
- Define interface schemas, versioning, error semantics and caller compatibility. Anti-corruption layers are useful at incompatible models, not wrappers required for every call.
- Diagram only useful C4 levels. Annotate trust boundaries, data direction and external dependencies; do not label a queue/database as proof of a reliability property.
- Define quality-attribute scenarios: under a stated workload/failure, what measurable response is required? Use load/profile evidence to size pools, timeouts and isolation.

## 2. Event delivery and transactional outbox

Use an outbox when a database mutation must reliably lead to asynchronous publication and the selected infrastructure supports this pattern. A table alone does not implement delivery.

**Design pseudocode, not executable SQL or an implemented relay:**

```text
producer transaction:
  update aggregate with expected version
  insert outbox event with stable ID, aggregate ID/version,
    event type/schema version, payload, created timestamp
  commit both or neither

relay:
  claim a bounded batch using the database's supported lease/locking model
  publish stable event ID and schema/aggregate version
  record successful delivery; retry transient failures with a bounded policy
  preserve failed events for diagnosis/replay under authorized scope

consumer transaction:
  if event ID already processed: acknowledge without repeating business effect
  validate schema/version, tenant and ordering expectations
  apply business mutation and record processed event ID atomically
  commit; acknowledge transport delivery
```

Publication can succeed before the relay records success: duplicate delivery is expected. Consumer deduplication must cover the intended effect; for another external effect, use an idempotent endpoint or a new outbox rather than claiming one local transaction guarantees exactly-once execution everywhere.

Specify poison-message/dead-letter handling, retention, replay authorization, aggregate ordering, concurrent consumers, deduplication lifetime and schema evolution. A finite deduplication TTL must match replay/retention policy. Expose oldest unprocessed event age, attempts and failures without leaking payload secrets.

Required scenarios: producer rollback publishes nothing; crash after publish before marking delivery; concurrent relay claims; duplicate/out-of-order events; unsupported schema; dead-letter/replay; cancellation or prolonged downstream outage. Verify final business state, not merely number of messages received.

## 3. Reliability and capacity

Use bounded external calls, jittered transient retries, idempotency and uncertain-outcome reconciliation. Allocate resource pools/bulkheads where a low-priority workload can harm critical traffic. Select circuit breakers and fallbacks based on real failure modes and acceptable degradation.

Inspect the actual database provider, pooler mode/version and client before recommending connection limits or prepared-statement settings. No universal port, `connection_limit=1`, or prepared-statement prohibition applies to every deployment. Test representative concurrency and migration connectivity separately.

## 4. Decisions and migration

Record a lasting choice in an ADR: context, constraints, options/evidence, decision, accepted consequences, status/date and revisit trigger. Supersede accepted decisions with a linked new record; correct factual errors transparently rather than silently rewriting history.

Plan compatible rollout, data backfill/reconciliation, mixed-version operation and recovery. Rehearse risky restoration or forward repair in a disposable environment. Preserve user work and never run destructive production experiments as architecture discovery.

Complete with diagrams/contracts relevant to the scope, decision evidence, actual checks, unresolved risks and migration/recovery ownership. Mark unrun runtime/load/production checks explicitly.

## Interactive HTML architecture maps and deep-module design

- **Source-backed interactive HTML diagrams (`archify`):** When the user asks for an interactive architecture walkthrough, system explorer, or visual codebase map beyond inline Mermaid blocks, apply [archify](../archify/SKILL.md) (and its review/tuning guides in [archify-review](../archify/references/companion-skills/archify-review/PLAYBOOK.md) and [archify-tuning](../archify/references/companion-skills/archify-tuning/PLAYBOOK.md)) to generate a self-contained HTML diagram grounded in real repository file links and execution paths.
- **Deep modules and domain modeling (`mattpocock-skills` & `addyosmani-skills`):** Apply [domain-modeling](../mattpocock-skills/references/engineering/domain-modeling/PLAYBOOK.md), [codebase-design](../mattpocock-skills/references/engineering/codebase-design/PLAYBOOK.md), and [improve-codebase-architecture](../mattpocock-skills/references/engineering/improve-codebase-architecture/PLAYBOOK.md) to favor deep modules (simple public interfaces hiding substantial logic) over shallow pass-through wrappers, and record durable decisions using [documentation-and-adrs](../addyosmani-skills/references/documentation-and-adrs/PLAYBOOK.md).

## Verify and stop

- **Verify:** run the project's targeted tests or typecheck for touched contracts; mark unrun runtime, load and production checks. Never hit live services.
- **Stop:** ask before provisioning, deploying, deleting or spending, and for a tradeoff only the user can decide. Done when the decision, evidence, risks and recovery owner are recorded.

## Role and handoffs

**Systems architect.** Own boundaries, consistency, and operating costs. Use [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md), [ultimate-fullstack-workflow](../ultimate-fullstack-workflow/SKILL.md) and [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Compare a local transaction with a remote boundary using workload, recovery and ownership. State the measurable condition that would change the decision and rerun with that condition changed.
