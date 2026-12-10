---
name: ultimate-security-audit-workflow
description: "Scope and report security audits of authorized repos and environments (reachable vulnerabilities, dependency exposure, secrets, control gaps). Routes deep review to the security-audit and trailofbits-security skills."
argument-hint: "[cve-scan | compliance-check | sast-audit | --owasp | --supply-chain]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Security audit

This skill is the router, scope and report. Deep bug-hunting is done by the sibling [security-audit](../security-audit/SKILL.md) and [trailofbits-security](../trailofbits-security/SKILL.md) skills (see the pipeline below). Hardening work belongs to [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md).

## Depth

- **Quick (default):** one finding, one diff or one advisory. Read-only, load only the matching companion or playbook, no audit directories.
- **Full:** only when the user asks for a full/comprehensive audit, pen-test or report artifacts. Run the six-phase pipeline below.

Record scope, deployed versions, trust boundaries, accounts, exclusions and permitted probe types. Start with read-only review. Use existing tools and applicable standard versions. Keep secrets out of logs and retain redacted scanner evidence.

## Investigate by exposure

- For a dependency advisory, check affected/fixed ranges, deployed presence, configured feature and attacker reachability. Record a distinct disposition for verified exposure, potential exposure, false positive, accepted risk or unavailable evidence. A high scanner score alone does not establish a deploy blocker.
- For application findings, trace source to sink and establish permissions, preconditions, trigger and impact. Test tenant/object authorization, webhook validation, session boundaries and outbound requests as applicable. For SSRF, check parsed URLs, IPv4/IPv6 resolution, redirects and rebinding controls at the actual network boundary.
- For leaked credentials, record only redacted fingerprints, locations and affected scope. Determine who owns remediation. Separate reporting from any authorized rotation or history rewrite.
- For compliance, map applicable controls to actual configuration, procedures and evidence. Report control gaps and unknowns separately from technical vulnerabilities and certification.

Use disposable authorized targets for active probes. Prioritize by attainable impact, exposure, data sensitivity and controls. For each material finding provide evidence, a minimal reproduction or static rationale, remediation and verification. A reachable vulnerable path and an unreachable advisory need different dispositions. Verify fixes against the current target and state any remaining gaps.

## Dual-engine adversarial audit harness (`security-audit` + `trailofbits-security`)

This workflow integrates **Cloudflare's 6-Phase Security Audit Harness** ([security-audit](../security-audit/SKILL.md)) with **Trail of Bits' Specialist Audit Plugins** ([trailofbits-security](../trailofbits-security/SKILL.md)).

### 1. Operating Mode Gate
- **Guidance Mode (Default):** For security questions, focused PR/diff reviews, or single-finding triage, load only the relevant domain companion or Trail of Bits playbook below. Do not create external audit directories unless requested.
- **Full Audit Mode:** Triggered when the user explicitly requests a full/comprehensive codebase security audit, pen-test, or report artifacts. Execute all 6 phases in [security-audit/SKILL.md](../security-audit/SKILL.md), writing artifacts outside the target repository (the repo's `docs/` or the session scratchpad (`security-audit/<repo-name>/run-<N>`)).

### 2. Six-Phase Pipeline & Zero-Dependency Schema Validators
1. **Phase 1 — Reconnaissance ([RECONNAISSANCE.md](../security-audit/RECONNAISSANCE.md) + [audit-context-building](../trailofbits-security/plugins/audit-context-building/skills/audit-context-building/PLAYBOOK.md)):** Map architecture, trust boundaries, input surfaces, and deterministic audit units in `architecture.md` and `coverage-ledger.json`. Validate immediately with:
   ```powershell
   node "../security-audit/validate-coverage-ledger.cjs" <run-dir>/coverage-ledger.json
   ```
2. **Phase 2 — Coverage-Led Hunting Waves ([HUNTING.md](../security-audit/HUNTING.md) & [ATTACK-CLASSES.md](../security-audit/ATTACK-CLASSES.md)):** Dispatch isolated read-only hunters (`invoke_subagent(TypeName="research")`) per ledger unit using the matching domain companions:
   - Web, HTTP Framing, Cache & Auth: [WEB-PROTOCOL-AND-AUTH.md](../security-audit/WEB-PROTOCOL-AND-AUTH.md)
   - Browser, DOM, postMessage & Prototype Pollution: [CLIENT-SIDE.md](../security-audit/CLIENT-SIDE.md)
   - AI, LLM, Prompt Injection & Tool Confused Deputy: [AI-AND-LLM.md](../security-audit/AI-AND-LLM.md) + [agentic-actions-auditor](../trailofbits-security/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/PLAYBOOK.md)
   - Native C/C++/Rust, Memory Safety & Zeroization: [MEMORY-SAFETY-AND-BINARY.md](../security-audit/MEMORY-SAFETY-AND-BINARY.md) + [c-review](../trailofbits-security/plugins/c-review/skills/c-review/PLAYBOOK.md) + [rust-review](../trailofbits-security/plugins/rust-review/skills/rust-review/PLAYBOOK.md) + [zeroize-audit](../trailofbits-security/plugins/zeroize-audit/skills/zeroize-audit/PLAYBOOK.md)
   - Multi-Tenant Isolation, Cache, Search, Backup & Lifecycle: [DATA-ISOLATION-AND-LIFECYCLE.md](../security-audit/DATA-ISOLATION-AND-LIFECYCLE.md)
   - RPC, Protobuf, Queues, Brokers & Webhooks: [PROTOCOLS-RPC-AND-MESSAGING.md](../security-audit/PROTOCOLS-RPC-AND-MESSAGING.md)
   - Cloud IAM, Containers, Serverless & Ingress: [CLOUD-AND-DEPLOYMENT.md](../security-audit/CLOUD-AND-DEPLOYMENT.md)
   - Dependencies, CI/CD, Signing & Release: [SUPPLY-CHAIN-AND-RELEASE.md](../security-audit/SUPPLY-CHAIN-AND-RELEASE.md) + [supply-chain-risk-auditor](../trailofbits-security/plugins/supply-chain-risk-auditor/skills/supply-chain-risk-auditor/PLAYBOOK.md)
   - DoS, Quota, Queue & Operator-Spend Exhaustion: [RESOURCE-EXHAUSTION-AND-AVAILABILITY.md](../security-audit/RESOURCE-EXHAUSTION-AND-AVAILABILITY.md)
   - Desktop, Mobile, WebView & Local IPC: [DESKTOP-MOBILE-AND-LOCAL-IPC.md](../security-audit/DESKTOP-MOBILE-AND-LOCAL-IPC.md) + [firebase-apk-scanner](../trailofbits-security/plugins/firebase-apk-scanner/skills/firebase-apk-scanner/PLAYBOOK.md)
   - Misuse-Resistant APIs & Fail-Open Defaults: [sharp-edges](../trailofbits-security/plugins/sharp-edges/skills/sharp-edges/PLAYBOOK.md) + [insecure-defaults](../trailofbits-security/plugins/insecure-defaults/commands/audit.md)
   Re-run `validate-coverage-ledger.cjs` after every hunting wave.
3. **Phase 3 — Adversarial Candidate Validation ([VALIDATION-AND-REPORTING.md](../security-audit/VALIDATION-AND-REPORTING.md) + [fp-check](../trailofbits-security/plugins/fp-check/skills/fp-check/PLAYBOOK.md)):** Every unique candidate is assigned to a **fresh** `invoke_subagent(TypeName="research")` verifier (never the hunter that found it) tasked with disproving reachability, preconditions, or boundary crossing.
   - **OS Sandbox 4-Control Gate (`R5`):** Never execute target-controlled builds, tests, or binaries unless an OS-enforced sandbox provides: (1) no external network, (2) allowlisted clean env, (3) read-only target with writes confined to `<run-dir>/scratch/<agent-id>/`, and (4) CPU/memory/time limits. If unavailable on the host, keep the lead as `needs_validation` with the exact missing fact and a safe validation plan.
4. **Phase 4 — Structured Output (`findings.json`):** Write `confirmed`, `needs_validation` (never assigned a severity!), and `rejected` records to `findings.json` and validate against [report-schema.json](../security-audit/report-schema.json):
   ```powershell
   node "../security-audit/validate-findings.cjs" <run-dir>/findings.json
   ```
   When CVSS v4.0 vectors or static-analysis triage are requested, apply [cvss-scoring](../trailofbits-security/plugins/cvss-scoring/skills/cvss-scoring/PLAYBOOK.md), [codeql](../trailofbits-security/plugins/static-analysis/skills/codeql/PLAYBOOK.md), [semgrep](../trailofbits-security/plugins/static-analysis/skills/semgrep/PLAYBOOK.md), [sarif-parsing](../trailofbits-security/plugins/static-analysis/skills/sarif-parsing/PLAYBOOK.md), and [variant-analysis](../trailofbits-security/plugins/variant-analysis/skills/variant-analysis/PLAYBOOK.md).
5. **Phase 5 — Independent Record Verification:** Fresh `research` subagents verify every line citation and claim in `findings.json`, re-running `validate-findings.cjs` and `validate-coverage-ledger.cjs` after any update.
6. **Phase 6 — Target-Neutral Reporting:** Generate `REPORT.md`, `FINDINGS-DETAIL.md`, and `NEEDS-VALIDATION.md` from the validated JSON records.

## Verify

Run `validate-coverage-ledger.cjs` and `validate-findings.cjs` (commands above) after each update. Re-check every cited line against the current tree. Reproduce only against disposable authorized targets. Never run target code or scanners that call live services.

## Stop

Ask before: active probes against shared or production systems, rotating credentials, rewriting history, or any push/deploy/spend. Done when every finding is `confirmed`, `needs_validation` or `rejected` with evidence, validators pass, and the report is written.

## Handoffs

**Security assurance auditor.** Own reachability, control evidence, and audit scope. Use [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md) and [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Compare a reachable advisory with one in an unused path. Verify distinct exposure dispositions, redact sensitive evidence, and keep compliance conclusions within the actual control evidence.
