---
name: ultimate-deployment-workflow
description: >
  Workflow for CI/CD, multi-stage Docker packaging, blue-green / canary rollouts,
  automated health check synthetic probes, feature flag safety shields, and zero-downtime rollbacks.
  Triggers on "ultimate deployment workflow", "/ultimate-deployment-workflow", or when
  handling releases, Dockerfiles, CI configurations, or service deployments.
argument-hint: "[ci-config | dockerfile | deploy-target | --canary | --blue-green | --rollback]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# Ultimate Deployment and Release Workflow

## Inputs and release boundary

Identify application/runtime versions, target environment, authorized action, source commit, platform, schema/data compatibility, SLO/baseline, traffic volume, rollback owner and recovery constraints. Discover actual CI/deploy tools and credentials scope. Preserve provider; containers/canaries are not mandatory for every project. Local build success does not mean deployed.

## Reproducible package

Pin runtime/base image digest when immutable reproduction is required; specific tags can move. Record package-manager version/lockfile, use frozen installs, build once and promote the same artifact. Maintain a digest/security-update process.

Use supported runtime, minimal production dependencies and non-root identity where supported. Alpine is not distroless; test native/libc compatibility. Include runtime manifests/assets and exclude secrets/dev artifacts. Verify artifact identity/provenance and scans required by project policy. Do not replace a working Dockerfile with mismatched boilerplate.

## Migration and rollout

Review schema changes before rollout. Use production migration commands, lock/time limits, resumable backfill and expand-contract compatibility with old/new revisions. Destructive down SQL can lose new data; specify forward recovery or tested restore meeting RPO/RTO.

Choose rolling, blue/green or canary to fit platform/traffic. Define baseline-relative error/latency/business gates, minimum sample and observation window. Fixed percentages mislead on sparse traffic. Include queue lag/saturation/region/tenant effects where relevant. Flags need safe outage defaults, owner/expiry and measured propagation; remote switches are not guaranteed instantaneous.

## Bounded health and shutdown example

Illustrative Express/Node integration with injected operations. Adapt API versions and host grace timing. Dependency functions must honor signals or enforce driver timeouts. Response timeout does not stop noncooperative background work. Never expose raw dependency errors.

```javascript
export function installHealth(app, { checkDependencies, isDraining,
  probeMs = 1000 }) {
  app.get('/healthz', (req, res) => res.status(200).send('OK'));
  app.get('/ready', async (req, res) => {
    if (isDraining()) return res.status(503).json({ status: 'UNAVAILABLE' });
    const controller = new AbortController();
    let timer;
    try {
      await Promise.race([
        Promise.resolve().then(() => checkDependencies({ signal: controller.signal })),
        new Promise((_, reject) => {
          timer = setTimeout(() => {
            controller.abort();
            reject(new Error('Probe timeout'));
          }, probeMs);
        }),
      ]);
      const draining = isDraining();
      return res.status(draining ? 503 : 200).json({
        status: draining ? 'UNAVAILABLE' : 'READY',
      });
    } catch {
      return res.status(503).json({ status: 'UNAVAILABLE' });
    } finally {
      clearTimeout(timer);
    }
  });
}

export function installShutdown({ server, markDraining, closeResources,
  deadlineMs = 30000 }) {
  let started = false;
  const shutdown = () => {
    if (started) return;
    started = true;
    markDraining();
    const deadline = setTimeout(() => {
      server.closeAllConnections?.();
      process.exit(1); // Hard stop; unfinished work must be recoverable.
    }, deadlineMs);
    server.close((serverError) => {
      Promise.resolve().then(closeResources).then(() => {
        clearTimeout(deadline);
        process.exit(serverError ? 1 : 0);
      }, () => {
        clearTimeout(deadline);
        process.exit(1);
      });
    });
    server.closeIdleConnections?.();
  };
  process.once('SIGTERM', shutdown);
  process.once('SIGINT', shutdown);
}
```

Decide which dependencies truly block readiness: optional/shared outages should not unnecessarily drain all replicas. Liveness avoids expensive dependency checks; startup probes may cover initialization. Bound probe load/frequency.

Configure load-balancer deregistration/host grace period; propagate not-ready before termination where platform permits. Handle WebSockets/long requests explicitly. Serverless hosts require their lifecycle, not generic process handlers.

## Verification, recovery and evidence

Test actual artifact in disposable infrastructure: startup, probe timeout/redaction, auth smoke, mixed-schema compatibility, dependency outage, SIGTERM with active/hung requests and failed canary recovery. Use safe synthetic data. Rehearse rollback/forward repair rather than only writing commands.

Record commit/digest, environment, revision/migration IDs, actual commands/results, gate observations and recovery path. Keep old artifact/config until stable. Without authorized release, finish reviewable package/config/evidence and state undeployed status; never invent revision/health results.

Sources: [Docker pinned images](https://docs.docker.com/build/building/best-practices/#pin-base-image-versions), [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/), [Node HTTP shutdown](https://nodejs.org/api/http.html#serverclosecallback).

## Supply-chain security, CI agentic-action auditing and SARIF design gates

- **CI/CD & Supply-Chain Auditing (`security-audit` & `trailofbits-security`):** Audit Dockerfiles, GitHub Actions workflows, lockfiles, and cloud IAM/ingress definitions against Cloudflare's [SUPPLY-CHAIN-AND-RELEASE.md](../security-audit/SUPPLY-CHAIN-AND-RELEASE.md) and [CLOUD-AND-DEPLOYMENT.md](../security-audit/CLOUD-AND-DEPLOYMENT.md), plus Trail of Bits' [agentic-actions-auditor](../trailofbits-security/plugins/agentic-actions-auditor/skills/agentic-actions-auditor/PLAYBOOK.md) (detecting untrusted PR/issue input reaching AI agents in CI) and [supply-chain-risk-auditor](../trailofbits-security/plugins/supply-chain-risk-auditor/skills/supply-chain-risk-auditor/PLAYBOOK.md).
- **Release Readiness & Observability (`addyosmani-skills`):** Apply [ci-cd-and-automation](../addyosmani-skills/references/ci-cd-and-automation/PLAYBOOK.md), [shipping-and-launch](../addyosmani-skills/references/shipping-and-launch/PLAYBOOK.md), and [observability-and-instrumentation](../addyosmani-skills/references/observability-and-instrumentation/PLAYBOOK.md).
- **Automated Impeccable SARIF Code-Scanning Gate (`impeccable` — `PF-02`):** In frontend/full-stack CI pipelines, run `impeccable detect --sarif src/ > impeccable.sarif` and upload to GitHub Code Scanning (`category: impeccable`). Treat exit code `2` (findings recorded in SARIF) as a completed scan artifact ready for upload, while failing the step on exit code `1` or `127` (`executionSuccessful: false`).

## Role and handoffs

**Release engineer.** Own rollout gates and service recovery. Use [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) and [ultimate-project-workflow](../ultimate-project-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Simulate release failure after a schema change. Roll back the application if the old version can consume committed data. If incompatible, use a verified forward repair or rehearsed restore with explicit data-loss bounds. Verify service and reconcile new writes.
