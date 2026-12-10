# Automation code examples

## Await async CLI actions (Commander, illustrative)

Verify the installed version. Await async parsing; set `exitCode` rather than exiting before output flushes. `executeCleanup` must enforce the target policy (resolved roots, no symlink escape), not just print a dry-run banner.

```javascript
import { Command } from 'commander';

export async function runCli(argv, executeCleanup) {
  const program = new Command();
  program.name('artifact-cleaner')
    .requiredOption('--path <dir>', 'Explicit cleanup target')
    .option('--dry-run', 'List proposed changes without mutation', false)
    .action(async (options) => {
      await executeCleanup(options.path, { dryRun: options.dryRun });
    });
  await program.parseAsync(argv);
}
// Entry point: await runCli(process.argv, executeCleanup).catch(error => {
//   console.error(safeError(error)); process.exitCode = 1;
// });
```

## Local lock file (single machine)

Create the file exclusively (fails if it exists), write the PID and start time, remove it in `finally`. On startup, if the lock exists, read the PID; if that process is gone or the lock is older than the job's maximum runtime, treat it as stale, log it and replace it.

```javascript
import { openSync, writeSync, closeSync, unlinkSync } from 'node:fs';

export function acquireLock(path) {
  const fd = openSync(path, 'wx'); // throws EEXIST if another run holds it
  writeSync(fd, JSON.stringify({ pid: process.pid, started: new Date().toISOString() }));
  closeSync(fd);
  return () => { try { unlinkSync(path); } catch { /* already gone */ } };
}
```

Shell equivalent: `mkdir "$LOCKDIR"` is atomic; exit if it fails; `trap 'rmdir "$LOCKDIR"' EXIT`. PowerShell: `New-Item -ItemType File -Path $lock -ErrorAction Stop` fails if the file exists.

## Owner-token lock for a shared store (Redis-style, illustrative)

Only when several machines can run the job. Acquire with SET NX PX; release compares the token and deletes atomically. Throw on contention so the caller chooses skip, retry or fail; never exit the process inside a reusable helper.

```javascript
import { randomUUID } from 'node:crypto';

export async function withLock({ store, key, task, leaseMs = 60000,
  timeoutMs = 30000, signal }) {
  if (!(leaseMs > 0 && timeoutMs > 0 && timeoutMs < leaseMs)) {
    throw new RangeError('Task deadline must be positive and shorter than lease');
  }
  const bounded = signal
    ? AbortSignal.any([signal, AbortSignal.timeout(timeoutMs)])
    : AbortSignal.timeout(timeoutMs);
  const token = randomUUID();
  if (!await store.tryAcquire(key, token, { leaseMs, signal: bounded })) {
    throw new Error('Lock conflict');
  }
  try {
    bounded.throwIfAborted();
    return await task({ signal: bounded });
  } finally {
    try {
      await store.releaseIfOwner(key, token, { signal: AbortSignal.timeout(500) });
    } catch { /* Lease expires; report cleanup failure. */ }
  }
}
```

A deadline shorter than the lease is not a guarantee during process suspension. Use fencing or constraints at the actual resource for exclusive writes. An expired owner must never delete its successor's lock; plain DEL is forbidden. Source: [Redis distributed locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/).
