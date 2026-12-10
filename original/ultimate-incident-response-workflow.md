---
name: ultimate-incident-response-workflow
description: Handle a live production incident - triage severity, contain with the fastest reversible step, preserve evidence, communicate status and write a blameless postmortem. Solo-developer checklist first. Use for outages and prod errors.
argument-hint: "[sev1 | outage | mitigation | postmortem]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never execute destructive production actions, data wipes, or unapproved rollbacks without explicit authorization.

# Incident response workflow

Restore service first, save evidence before restarting failing state, communicate on a fixed cadence, and fix systemic causes afterward without blame.

## Depth

- **Quick** (default): solo-developer checklist.
- **Full**: several responders or SEV-1/2. Add the severity table and team roles (both optional).

## 1. Solo-developer checklist

1. **Confirm impact**: what is broken, for whom, since when (UTC). Check the status page of your host and database provider first.
2. **Note the evidence** (2 minutes): current deploy SHA, last deploy/config/migration time, a failing request ID and error text, host logs, `pg_stat_activity` if the database is involved. Redact secrets and PII.
3. **Contain** with the fastest reversible step (section 3).
4. **Verify**: error rate, latency and queue depth back to normal for a full monitoring window before calling it fixed.
5. **Tell users**: one short status line now, one when resolved.
6. **Write it down**: 5-10 lines (timeline, cause, fix, one follow-up). Expand to the full postmortem for SEV-1/2.

## 2. Severity (use observed user impact, not alarm noise)

| Severity | Definition | Respond | Updates | Postmortem |
|---|---|---|---|---|
| SEV-1 | Total outage, data loss, payment failure, active breach | immediately | every 15m | required |
| SEV-2 | Major feature degraded, many users, no workaround | < 15m | every 30m | required |
| SEV-3 | Localized or workaround exists | next business window | on change | optional |
| SEV-4 | Cosmetic, no SLO impact | backlog | none | none |

## 3. Containment (fastest reversible first)

1. Recent deploy or config change: roll back (check DB schema is backward-compatible first).
2. One feature or endpoint failing: flip a feature flag or kill switch.
3. Traffic spike or saturated dependency: rate limit, circuit breaker or load shedding.
4. One region, node or pool unhealthy: fail over, drain or add capacity.
5. Leaked credentials or breach: revoke and rotate, isolate, hand off to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md).

Make production changes only within existing authorization; otherwise prepare the exact verified command and rollback target for the owner.

## 4. Evidence before wiping state

Before restarting containers, flushing queues or rotating nodes, capture UTC timestamps (start, detection, mitigation), deploy SHAs, config/migration IDs, sample failing trace/request IDs, stack traces, lock/connection snapshots and relevant metrics. Scrub secrets and PII before pasting anywhere.

## 5. Status updates

Status: `Investigating` | `Identified` | `Mitigated` | `Resolved`. Impact in plain words. What is being done now. Next update time.

## 6. Postmortem (blameless)

Summary and impact; UTC timeline (trigger, detection, mitigation, resolution); root cause and contributing factors; what worked and what didn't; action items with owner, priority and a verifiable check (new alert, regression test, lock guard). Hand root-cause fixes to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md).

## Optional: team roles (SEV-1/2 with several people)

| Role | Owns |
|---|---|
| Incident Commander | severity, decisions, mitigation approval |
| Operations lead | diagnostics and approved mitigations |
| Comms / scribe | status updates, UTC timeline, action log |

## Verify

Recovery is confirmed from actual metrics (error rate, p95 latency, queue depth at baseline for one window), not from a deploy finishing.

## Stop

Ask before rollback, data restore, credential rotation, failover or deleting anything unless already authorized. Done when metrics are at baseline for a full window, users are told and the follow-up items are written.

## Handoffs

[ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md) for permanent fixes, [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md) for missing alerts/traces, [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md) for breaches.
