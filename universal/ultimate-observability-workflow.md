---
name: ultimate-observability-workflow
description: Add or audit logging, error tracking, metrics, traces and alerts for a service. Small-app path first (structured logs, error tracking, one alert); SLOs and tracing for larger systems. Use when adding logging or alerts.
argument-hint: "[service | route | pipeline | slo | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization and data-privacy boundaries.

# Observability workflow

Instrument what answers real incident questions, redact PII and secrets at the logger boundary, avoid high-cardinality metric labels, and alert only on user-facing impact or imminent capacity exhaustion.

## Depth

- **Quick** (default): small-app path below.
- **Full**: production service with several components or an SLO. Add sections 2-4.

## 1. Small-app path (start here)

1. **Structured logs**: one JSON line per event to stdout/stderr with `timestamp` (ISO-8601 UTC), `level`, `service`, `env`, `version` (git SHA), `request_id`, `route`, `status_code`, `duration_ms`, `error.type`, `error.message`. No ad-hoc `console.log` strings on production paths.
2. **Error tracking**: capture unhandled errors with `release` and `environment` tags; upload source maps at build time; scrub PII before sending; group by error code, not dynamic message text.
3. **One alert**: pick the failure users feel most (e.g. 5xx rate above a threshold for 5-10 minutes, or the health check failing). It names the symptom, threshold and where to look (runbook link or one line). Add more alerts only after this one proves useful.
4. **Verify**: trigger one healthy request and one controlled 500 locally or in staging. Read the raw log line, confirm the error reached the tracker, confirm auth headers show `[Redacted]`, and confirm expected 4xx do not fire the alert.

## 2. Logging rules

- Levels: `error` = failed operation affecting a user or job; `warn` = recoverable degradation or retry; `info` = key lifecycle events, never per-row loops; `debug` = off in production by default.
- Never log `Authorization`, `Cookie`, `Set-Cookie`, `x-api-key`, passwords, JWTs, refresh tokens, card numbers, government IDs, or raw bodies with PII.
- Enforce redaction at the logger root, e.g. Pino `redact: ['req.headers.authorization', 'req.headers.cookie', '*.password', '*.token', '*.secret']`.

## 3. SLIs, SLOs and tracing (full path)

| Type | Method | Signals |
|---|---|---|
| APIs / web / edge | RED | request rate, server error ratio (`5xx / total`, exclude expected `4xx`), latency p50/p95/p99 |
| DBs / queues / workers | USE | utilization, saturation (queue depth, lag age, pool wait), errors and retries |
| Web / mobile clients | RUM | crash-free sessions, LCP/INP/CLS or cold start, API failure rate |

- Set explicit SLO targets (e.g. 99.9% over 30 days = 43.2 min budget; p95 < 300 ms). Never 100%.
- Propagate W3C `traceparent` across HTTP, RPC, queues and workers. Use OpenTelemetry semantic attribute names (`service.name`, `http.request.method`, `http.route`, `http.response.status_code`, `db.system`, `error.type`).
- Cardinality: never put `user_id`, `request_id`, email, raw URLs with IDs or SQL literals in metric labels. Use route templates (`/api/orders/:id`) in metrics; keep IDs in traces and logs.
- Sampling: head-sample healthy traffic (e.g. 10%); keep errors and slow traces.

## 4. Alerting (full path)

- Page: 2% of the 30-day budget burned in 1h (and confirmed in 5m) or 5% in 6h (and 30m). Ticket: 10% in 24-72h.
- Every alert names symptom, SLO/service, threshold and a runbook link. Don't page on CPU above 80% when latency and errors are healthy.

## Verify

Run the controlled-failure check from section 1, plus the repo's lint, typecheck and targeted tests. For full path confirm trace IDs match across services in staging and that burn-rate rules evaluate on test data. Prove emission and redaction from actual output; SDK initialization compiling is not proof.

## Stop

Ask before enabling paid telemetry plans, sending data to a new vendor, paging real people, or changing production alert routing. Done when a controlled failure shows up in logs and the tracker, redaction holds and the alert fires only for the intended condition.

## Handoffs

[ultimate-incident-response-workflow](../ultimate-incident-response-workflow/SKILL.md) for live outages, [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md) for bottlenecks the traces expose, [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md) for audit/compliance logging.
