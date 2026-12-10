---
name: ultimate-incident-response-workflow
description: Manage live production incidents using SRE Incident Command System (ICS), severity SLAs, safe containment decision trees (rollback, feature flags, traffic shedding, failover), forensic evidence preservation, structured stakeholder comms, and blameless postmortems. Triggers on "incident", "prod down", "outage", "sev1", "postmortem", or "/ultimate-incident-response-workflow".
argument-hint: "[sev1 | outage | mitigation | postmortem]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never execute destructive production actions, data wipes, or unapproved rollbacks without explicit authorization.

# Incident response workflow

Restore service first, preserve forensic evidence before restarting failing state, communicate on a fixed cadence, and fix systemic causes afterward without blame.

## 1. Triage, severity matrix & command roles

Classify immediately using observed user impact — never guess severity from internal alarm noise:

| Severity | Definition | Response SLA | Comms Cadence | Postmortem |
|---|---|---|---|---|
| **SEV-1** | Total outage, data loss/corruption, payment failure, or active security breach | Immediate (< 5m) | Every 15m | Mandatory (< 48h) |
| **SEV-2** | Major feature degraded or elevated 5xx impacting many users, no clean workaround | < 15m | Every 30m | Mandatory (< 72h) |
| **SEV-3** | Localized degradation, non-critical job failure, or viable workaround | Next business window | On state change | Optional |
| **SEV-4** | Cosmetic/minor issue, zero SLO impact | Standard backlog | None | None |

**Incident Command Roles (scale to team size):**
- **Incident Commander (IC)**: Owns decisions, severity, and mitigation approval.
- **Operations Lead**: Executes diagnostics and approved mitigations.
- **Comms / Scribe**: Posts time-boxed status updates and records exact UTC timeline + action receipts.

## 2. Containment decision tree (restore service first)

Prefer the fastest **reversible** mitigation over speculative live code patches:

1. **Recent deploy / config change?** -> **Rollback** deployment/config immediately (verify DB schema backward-compatibility before rolling back app code).
2. **Isolated feature or endpoint failing?** -> Flip **feature flag / kill switch** to disable the failing path.
3. **Traffic spike, bot flood, or downstream saturation?** -> Apply **rate limiting, WAF rule, circuit breaker, or load shedding** to protect core checkout/auth/DB paths.
4. **Single region, node, or pool unhealthy?** -> **Failover / drain / scale up** healthy capacity.
5. **Active security breach or leaked credentials?** -> **Revoke/rotate compromised credentials**, isolate affected hosts/tokens, and hand off to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md).

**Authorization floor**: Execute production state changes only within established authorization; otherwise prepare the exact, verified command/rollback target and hand it to the incident owner.

## 3. Forensic evidence preservation (before wiping state)

Before restarting crashed containers, flushing queues, or rotating nodes, capture:
- Exact UTC start/detection/mitigation timestamps, active deployment git SHAs, and recent config/migration IDs.
- Sampled failing `trace_id` / `request_id` values, error stack traces, DB lock/connection snapshots (`pg_stat_activity`), and relevant metric screenshots.
- **Redaction rule**: Scrub all secrets, tokens, and PII before pasting evidence into incident channels or postmortems.

## 4. Structured stakeholder communication

Use concise, predictable updates:
- **Status**: `Investigating` | `Identified` | `Mitigated` | `Resolved`
- **Impact**: Plain-English summary of who/what is affected (no internal jargon)
- **Action**: What is being done right now
- **Next Update**: Exact UTC/local timestamp

## 5. Recovery verification & blameless postmortem

1. Confirm error rate, p95 latency, and queue depth have returned to baseline for at least one full monitoring window before declaring `Resolved`.
2. Hand off permanent root-cause diagnosis and regression tests to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md).
3. Author a **blameless postmortem** (focus on system/process gaps, never human blame):
   - **Summary & Impact** (duration, affected users/requests, SLO budget consumed)
   - **UTC Timeline** (trigger -> detection -> mitigation -> resolution)
   - **Root Cause & Contributing Factors** (why did it happen, why wasn't it caught earlier?)
   - **What Worked / What Didn't**
   - **Concrete Action Items** (owner, priority, and verifiable acceptance check — e.g., new alert, migration lock guard, regression test)

## Role and handoffs

**Incident commander / responder.** Own triage, containment, comms, and postmortem quality. Hand off permanent code fixes to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md), missing alerts/traces to [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md), and security breaches to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md).

## Representative acceptance case

Respond to a post-deploy SEV-2 5xx spike: capture failing trace IDs and active deploy SHA, confirm schema backward-compatibility, execute rollback, verify error rate returns to baseline for 15 minutes, and deliver a redacted UTC timeline + blameless postmortem with owned preventive action items.
