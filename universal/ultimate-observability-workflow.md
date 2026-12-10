---
name: ultimate-observability-workflow
description: Design, instrument, and audit production observability across structured logging, OpenTelemetry tracing, metrics, error tracking, SLOs, and actionable alerts. Triggers on "observability", "add logging", "add tracing", "set up alerts", "SLO", or "/ultimate-observability-workflow".
argument-hint: "[service | route | pipeline | slo | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization and data-privacy boundaries.

# Observability workflow

Instrument what answers real incident questions, redact all secrets/PII at the edge, and alert only on user-facing symptoms or imminent capacity exhaustion.

## Choose the depth

- **Focused instrumentation** (single endpoint, worker, or bug-prone flow): add structured JSON logs with correlation/trace IDs, capture unhandled errors with context, and verify emitted telemetry in a local or staging run.
- **Full service observability** (production service, fleet/IoT backend, or multi-service pipeline): define SLIs/SLOs, wire OpenTelemetry traces + RED/USE metrics + structured logs, configure low-noise alerts with runbook links, and verify end-to-end ingestion.

## 1. Define SLIs, SLOs and golden signals

Before adding instrumentation, name what "healthy" means for the target:
- **RED (request-driven APIs/Web)**: **R**ate (req/s), **E**rrors (5xx / failed business ops), **D**uration (p50/p95/p99 latency).
- **USE (queues, DBs, workers, IoT gateways)**: **U**tilization, **S**aturation (queue depth / pool wait), **E**rrors.
- **Client / Mobile**: Crash-free sessions, cold-start TTI, API failure rate, offline-sync backlog age.

## 2. Structured logging & PII safety

- Emit single-line JSON logs with stable fields: `timestamp`, `level`, `service`, `env`, `trace_id`, `request_id`, `user_id` (or hashed tenant ID), `duration_ms`, `status`, and `error.code`.
- **Redaction floor (never violate)**: Never log passwords, bearer tokens, API keys, session cookies, credit cards, or raw PII payloads. Enforce allowlists or redaction serializers at the logger boundary.
- Keep log levels honest: `error` = failed operation needing attention, `warn` = degraded/retried, `info` = key lifecycle transitions, `debug` = disabled by default in prod.

## 3. Distributed tracing & error tracking

- Propagate W3C `traceparent` headers across HTTP, queues, and background jobs so a single user request links frontend -> API -> DB/worker.
- Tag spans with low-cardinality attributes (`route`, `db.operation`, `status_code`); never put high-cardinality IDs (UUIDs, timestamps, full SQL with literals) into metric labels.
- Wire error tracking (e.g., Sentry) with source maps, release version (`git sha`), environment tags, and scrubbed breadcrumbs.

## 4. Actionable alerting & dashboards

- Alert on **symptoms** (SLO burn rate, elevated 5xx, queue dead-letter growth, health-check failure) rather than noisy raw CPU spikes.
- Every alert must include: severity, exact trigger threshold, affected service/SLO, and a direct link to the dashboard or runbook.
- Avoid alert fatigue: tune deduping, cooldown windows, and maintenance silences.

## 5. Verify telemetry end-to-end

1. Trigger a normal request and a controlled error path in local/staging.
2. Confirm structured logs, trace spans, metrics, and error events actually arrive with intact correlation IDs and zero leaked secrets.
3. Run lint, typecheck, and existing tests to verify zero runtime overhead regressions.

## Role and handoffs

**Observability engineer.** Own telemetry schemas, correlation, SLOs, and alert quality. Hand off to [ultimate-incident-response-workflow](../ultimate-incident-response-workflow/SKILL.md) for live outages, [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md) when traces expose latency chokepoints, and [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md) for audit/compliance logging.

## Representative acceptance case

Instrument a failing API route with correlated JSON logs, a trace span, and an error-tracking capture; trigger a synthetic 500 in staging, verify the trace links API to DB with scrubbed auth headers, and confirm alert noise stays zero on 4xx client errors.
