---
name: ultimate-incident-response-workflow
description: Manage live production incidents with fast containment, safe mitigation (rollback, feature flags, rate limits), evidence preservation, clear stakeholder comms, and blameless postmortems. Triggers on "incident", "prod down", "outage", "sev1", "postmortem", or "/ultimate-incident-response-workflow".
argument-hint: "[sev1 | outage | mitigation | postmortem]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never execute destructive production actions without explicit authorization.

# Incident response workflow

Restore service first, preserve forensic evidence, communicate clearly, and fix systemic causes afterward without blame.

## 1. Triage & severity classification

Establish immediately:
- **User impact**: what is broken, which routes/tenants/regions are affected, and when it started.
- **Severity**:
  - **SEV-1**: Total outage, data loss/corruption, or active security breach.
  - **SEV-2**: Major feature degraded or high error rate with no clean workaround.
  - **SEV-3**: Minor/localized degradation or workaround available.
- **Recent changes**: last deployments, config/env changes, DB migrations, DNS/SSL/provider status.

## 2. Stabilize & contain (restore service first)

Prefer the fastest reversible mitigation over speculative live code fixes:
1. **Rollback** the most recent deployment or config change (verify schema compatibility first).
2. **Feature flag / kill switch** to disable the failing path.
3. **Traffic shedding / rate limiting / circuit breaker** to stop cascading overload.
4. **Failover / scale up** if a single region, pool, or instance is saturated.

Only execute state-changing production commands within established authorization; otherwise prepare the exact verified command and hand it to the incident owner.

## 3. Preserve forensic evidence

Before restarting or wiping failing instances, capture:
- Exact timestamps (UTC), failing trace/request IDs, error logs, metrics snapshots, and active deployment SHAs.
- Redact credentials/PII from all shared logs and incident channels.

## 4. Stakeholder communication

Send concise, time-boxed updates (e.g., every 15–30m for SEV-1/2):
- **Status**: Investigating / Identified / Mitigated / Resolved
- **Impact**: Plain-English user impact
- **Next update**: Exact time or milestone

## 5. Root cause & blameless postmortem

Once service is stable:
1. Hand off deep code root-cause analysis and permanent fix to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md).
2. Write a concise blameless postmortem: **Summary -> Impact -> UTC Timeline -> Root Cause -> What Worked / What Didn't -> Concrete Action Items (owner + verifiable check)**.

## Role and handoffs

**Incident commander / responder.** Own triage, containment, comms, and postmortem quality. Hand off permanent bug fixes to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md), telemetry gaps to [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md), and security breaches to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md).

## Representative acceptance case

Respond to a post-deploy 5xx spike: capture failing trace IDs and recent deploy SHA, verify safe rollback compatibility, restore service via rollback, confirm error rate returns to baseline, and produce a UTC timeline + preventive action item.
