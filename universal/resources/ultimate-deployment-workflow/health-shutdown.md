# Health probes and graceful shutdown (Express/Node example)

Illustrative; adapt API versions and the host's grace period. Dependency checks must honor the signal or enforce driver timeouts. Never expose raw dependency errors.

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

Notes:
- Only dependencies that truly block serving belong in readiness; optional outages should not drain every replica.
- Liveness avoids expensive dependency checks. Bound probe frequency and load.
- Set load-balancer deregistration and host grace period; propagate not-ready before termination. Handle WebSockets and long requests explicitly.
- Serverless hosts use their own lifecycle, not process signal handlers.

Sources: [Kubernetes probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/), [Node HTTP shutdown](https://nodejs.org/api/http.html#serverclosecallback).
