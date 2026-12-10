---
name: ultimate-deployment-workflow
description: Prepare and run releases - CI config, reproducible builds and Dockerfiles, migration order, rollout gates, health checks, feature flags and rollback. Use when handling a release, CI pipeline or deploy target.
argument-hint: "[ci-config | dockerfile | deploy-target | --canary | --rollback]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Deployment workflow

## Depth

- **Quick** (default): small app on a managed host. Build locally, check config and env names, deploy a preview, smoke test, know the rollback.
- **Full**: schema changes, multi-service releases or traffic-sensitive rollouts. Add migration ordering, rollout gates and a rehearsed recovery.

## Inputs and release boundary

Identify runtime versions, target environment, authorized action, source commit, platform, schema/data compatibility, baseline metrics, rollback owner and recovery limits. Discover the actual CI/deploy tools and credential scope. Keep the user's provider; containers and canaries are not required for every project. A local build is not a deployment.

## Reproducible package

Record package-manager version and lockfile; use frozen installs (e.g. `npm ci`); build once and promote the same artifact. Pin base image digests when you need immutable reproduction. Include runtime assets, exclude secrets and dev artifacts. Use a supported runtime and a non-root user where possible; test native/libc compatibility. Don't replace a working Dockerfile with boilerplate.

Framework-neutral CI shape:
```yaml
steps:
  - install with frozen lockfile
  - typecheck and lint
  - targeted tests
  - build once
  - deploy preview, run smoke test
  - promote the same artifact to production (needs approval)
```

Vercel note: Vercel builds on push, gives a preview URL per branch and promotes to production from the main branch. Set env vars per environment in the project settings (names only in logs), run smoke tests against the preview URL, and roll back by promoting a previous deployment (`vercel rollback` or the dashboard). Database migrations are not rolled back with the app.

## Migration and rollout

Review schema changes first. Use the production migration command, lock/time limits and expand-contract so old and new revisions both work (see [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md)). Destructive down SQL can lose new data; plan a forward fix or a tested restore.

Pick rolling, blue/green or canary to match platform and traffic. Define gates relative to baseline error/latency/business metrics with a minimum sample and window; fixed percentages mislead on sparse traffic. Flags need safe defaults when the flag service is down, an owner and an expiry.

## Health and shutdown

Liveness is cheap; readiness checks only dependencies that block serving and has a short timeout; drain on SIGTERM within the host's grace period. Example: [health-shutdown.md](resources/ultimate-deployment-workflow/health-shutdown.md).

## Supply chain (optional)

For CI/Docker/cloud review use [SUPPLY-CHAIN-AND-RELEASE.md](../security-audit/SUPPLY-CHAIN-AND-RELEASE.md), [CLOUD-AND-DEPLOYMENT.md](../security-audit/CLOUD-AND-DEPLOYMENT.md) and the [agentic-actions-auditor](../trailofbits-security/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/PLAYBOOK.md) when AI agents run in CI. The SARIF code-scanning gate is optional: only if the project already uses GitHub Code Scanning, run the scanner with SARIF output and upload it; fail the step if the scanner itself errors.

## Verify

Run the real artifact in a disposable environment: startup, auth smoke test, mixed-schema compatibility, dependency outage, SIGTERM with in-flight requests, failed rollout recovery. Use synthetic data. Record commit/digest, environment, revision and migration IDs, commands and results. Without authorization, deliver a reviewable package and say it is undeployed; never invent health results.

## Stop

Ask before any production deploy, push, migration apply, flag flip, resource delete or spend. Done when the release is verified in its target, or the package and evidence are handed over as undeployed.

## Handoffs

[ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for release tests, [ultimate-project-workflow](../ultimate-project-workflow/SKILL.md) for multi-step plans, [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md) for rollout signals, [ultimate-incident-response-workflow](../ultimate-incident-response-workflow/SKILL.md) for failed releases.
