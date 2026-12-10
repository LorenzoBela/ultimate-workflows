---
name: ultimate-observability-workflow
description: Design, instrument, and audit production observability using Google SRE Golden Signals, OpenTelemetry semantic conventions, structured JSON logging with strict PII/secret redaction, multi-window SLO burn-rate alerting, and end-to-end telemetry verification. Triggers on "observability", "add logging", "add tracing", "set up alerts", "SLO", or "/ultimate-observability-workflow".
argument-hint: "[service | route | pipeline | slo | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization and data-privacy boundaries.

# Observability workflow

Instrument what answers real incident questions, enforce strict PII/secret redaction at the logger boundary, avoid high-cardinality metric explosions, and alert only on user-facing SLO burn or imminent capacity exhaustion.

## Choose the depth

- **Focused instrumentation** (single endpoint, worker, or bug-prone flow): add structured JSON logs with W3C `trace_id`/`request_id`, capture unhandled errors with release/env context, and verify emitted telemetry in local/staging with zero leaked secrets.
- **Full service observability** (production service, fleet/IoT backend, or multi-service pipeline): define SLIs/SLOs and error budgets, wire OpenTelemetry traces + RED/USE metrics + structured logs, configure multi-window burn-rate alerts with runbook links, and verify end-to-end ingestion and dashboard visibility.

## Shared verdict & evidence contract

Return one typed verdict — **`ready`**, **`needs_revision`**, or **`blocked`** (precedence: **blocked > needs_revision > ready**) — bound to the exact revision, target environment, and observed telemetry receipts (actual emitted log line, trace ID, metric sample, or error-tracker event). Never claim telemetry works because SDK initialization compiled; prove actual emission and redaction.

## 1. SLIs, SLOs & Google SRE Golden Signals

Define concrete, measurable SLIs before adding instrumentation:

| Architecture Type | Primary Method | Mandatory Signals & Targets |
|---|---|---|
| **APIs / Web / Edge** | **RED** (Rate, Errors, Duration) | Request rate (req/s), server error ratio (`5xx / total`, exclude expected `4xx`), latency histograms (`p50`, `p95`, `p99` in ms) |
| **DBs / Queues / Workers / IoT** | **USE** (Utilization, Saturation, Errors) | Pool/CPU/memory utilization %, queue depth / lag age / connection wait ms, dead-letter & retry failure counts |
| **Web / Mobile Clients** | **RUM & Core Vitals** | Crash-free session %, LCP/INP/CLS or cold-start TTI, API failure rate, offline-sync queue age |

Set explicit **SLO targets** (e.g., `99.9%` availability over 30 days = `43.2 min` error budget; `p95 < 300ms`). Never set `100%` SLOs.

## 2. Structured logging & PII/secret redaction rules

- **Format**: Emit single-line JSON to `stdout`/`stderr` (never ad-hoc `console.log` strings in production paths).
- **Mandatory schema fields**: `timestamp` (ISO-8601 UTC), `level`, `service`, `env`, `version` (git SHA), `trace_id`, `span_id`, `request_id`, `route`, `status_code`, `duration_ms`, `error.type`, `error.message`, `error.code`.
- **Level discipline**:
  - `error`: failed operation impacting a user or background job (page/investigate).
  - `warn`: recoverable degradation, retry triggered, fallback used, or approaching limit.
  - `info`: key lifecycle/business transitions (startup, deploy, job start/finish) — never inside tight per-row loops.
  - `debug`: disabled in production by default; toggleable per-service.
- **Safety Floor (PII & Secret Redaction — Never Violate)**:
  - Never log `Authorization`, `Cookie`, `Set-Cookie`, `x-api-key`, passwords, JWTs, refresh tokens, credit cards, SSNs, or raw request/response bodies containing user PII.
  - Enforce an allowlist or redaction serializer at the logger root (e.g., Pino `redact: ['req.headers.authorization', 'req.headers.cookie', '*.password', '*.token', '*.secret']`).

## 3. OpenTelemetry tracing & cardinality hygiene

- **Context propagation**: Propagate W3C `traceparent` and `tracestate` headers across HTTP, RPC, message queues, and background workers so one user action links Frontend -> API -> DB -> Worker.
- **OTel semantic conventions**: Use standard attribute names (`service.name`, `http.request.method`, `http.route`, `http.response.status_code`, `db.system`, `db.operation.name`, `error.type`).
- **Cardinality ban (hard rule)**: Never put unbounded values (`user_id`, `request_id`, `email`, raw URL with IDs, timestamps, full SQL with literals) into **metric labels/tags**. Put bounded route templates (`/api/orders/:id`) in metrics; put high-cardinality IDs in **traces and structured logs**.
- **Sampling**: Use head-based sampling (e.g., 10%) for high-volume healthy traffic, and tail-based sampling (100% capture) for errors (`status >= 500`) and slow traces (`duration > p95`).

## 4. Error tracking & actionable alerting

- **Error tracking (Sentry / equivalent)**: Upload source maps at build time, tag `release` (`git sha`) and `environment`, scrub PII before send, and group by fingerprint/error code rather than dynamic message strings.
- **Multi-window, multi-burn-rate SLO alerts**:
  - **Page (SEV-1/2)**: `2%` of 30-day error budget burned in `1h` (AND confirmed in `5m` short window) OR `5%` burned in `6h` (AND `30m`).
  - **Ticket (SEV-3)**: `10%` burned in `24h`–`72h`.
- **Anti-fatigue rule**: Every alert must name the **symptom**, **affected SLO/service**, **exact threshold**, and a **runbook link**. Never page on raw CPU > 80% if latency and error rates are healthy.

## 5. End-to-end verification

1. Trigger one healthy request and one controlled `500` error in local/staging.
2. Inspect raw emitted JSON logs: confirm `trace_id` matches across API and downstream spans, and confirm `Authorization`/token fields are `[Redacted]`.
3. Confirm expected `4xx` client errors do **not** trigger `5xx` error-budget alerts.
4. Run lint, typecheck, and existing tests.

## Role and handoffs

**Observability engineer.** Own telemetry schemas, correlation, SLOs, and alert quality. Hand off live outages to [ultimate-incident-response-workflow](../ultimate-incident-response-workflow/SKILL.md), trace-exposed bottlenecks to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md), and audit/compliance logging to [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md).

## Representative acceptance case

Instrument an API route and background worker with OTel `traceparent` propagation, Pino/JSON structured logging with header redaction, and an SLO burn-rate alert; trigger a synthetic failure in staging, prove end-to-end trace linkage and `[Redacted]` auth headers, and verify `404`/`422` responses do not page.
