---
name: ultimate-automation-workflow
description: Write local automation - CLI scripts, build tasks and scheduled jobs that are safe to re-run, with dry runs, lock files against overlapping runs, and Task Scheduler or cron setup. Use when scripting or scheduling repeated work.
argument-hint: "[cli-script | build-automation | task-runner | --dry-run | --schedule]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Automation workflow

## Depth

- **Quick** (default): one script with a dry run, safe re-runs and, if scheduled, a lock file.
- **Full**: destructive operations, shared resources, several machines or external side effects. Add a manifest, checkpoints and reconciliation.

## Inputs and boundaries

Identify the operation, resolved target roots, shell/OS, credential scope, rerun behavior, destructive effects and recovery needs. Keep local tasks local; don't add distributed scheduling unless needed. A dry run does not authorize extra targets.

## Safe execution

1. Validate flags, paths and env before mutating. Destructive operations get a real dry run that prints exact resolved targets, changes and exclusions. Reject filesystem root, escapes from the allowed root, unexpected symlink/junction traversal and unapproved recursive scope.
2. Preserve user files. Use a unique scratch directory and a manifest; never delete a pre-existing shared `scratch/`. Write replacements atomically where supported. Record a checkpoint before any irreversible step.
3. **Safe re-runs (idempotent)**: use stable record keys, compare-before-write, transactional updates or resumable operation IDs, so running twice equals running once. If an operation cannot be repeated safely, document how to reconcile an unknown outcome and stop automatic replay.
4. Machine output to stdout, progress and diagnostics to stderr. Redact credentials. Return nonzero on failure.
5. Bound network calls, retries, concurrency, runtime and output size. Don't retry side effects without a dedup or reconciliation step.

Code samples (async CLI, lock files): [code-examples.md](resources/ultimate-automation-workflow/code-examples.md).

## Lock files (no overlapping runs)

- Create the lock exclusively at start (fails if it exists), write PID and start time, remove it in `finally`/`trap`.
- A lock whose process is gone or that is older than the job's maximum runtime is stale: log it, then replace it.
- On lock conflict, skip and exit with a clear message (for scheduled jobs) or fail (for manual runs). Don't wait forever.
- Use a shared store (database row, Redis owner-token) only if several machines can run the job.

## Scheduling

Record timezone/DST behavior, run identity, overlap policy, missed-run behavior, retry budget, alert destination and how to disable the job.

**Windows Task Scheduler** (create and inspect with the elevated rights the task needs):
```powershell
schtasks /Create /TN "MyJob" /SC DAILY /ST 02:00 /TR "powershell -NoProfile -File C:\jobs\job.ps1"
schtasks /Query /TN "MyJob" /V /FO LIST
schtasks /Run /TN "MyJob"
schtasks /Delete /TN "MyJob" /F
```
Use full absolute paths and a working directory inside the script; the task does not inherit your shell environment. Log to a file with timestamps. In the task's settings, choose "Do not start a new instance" for overlap, and keep the lock file anyway.

**cron** (`crontab -e`):
```
0 2 * * * cd /srv/job && /usr/bin/flock -n /tmp/job.lock ./job.sh >> /var/log/job.log 2>&1
```
`flock -n` skips the run if the previous one still holds the lock. Cron uses a minimal environment: set `PATH` and use absolute paths. Mind server timezone and DST (avoid 02:00-03:00 for local-time jobs).

Creating the schedule twice must not create duplicates: delete or update by name first (`/F` with `/Create` replaces the task).

## Interruptions

Handle SIGINT/SIGTERM with an idempotent shutdown and bounded cleanup. Exit hooks can't await async work and don't run on power loss or SIGKILL; on next start inspect the manifest and resume or reconcile. Never erase unresolved work automatically.

## Verify

With disposable files or stubs (never live deletion): dry run changes nothing; escaped or symlinked target is rejected; a rejected async action exits nonzero; stdout is valid machine data; a second concurrent run is blocked by the lock; a stale lock is recovered; running twice leaves the same end state; an interrupted run resumes. Report untested scheduler assumptions and the manifest location.

## Stop

Ask before deleting real data, registering a scheduled task, running with elevated rights or touching targets beyond the stated roots. Done when the checks above pass and the schedule (if any) is created, queried and documented.

## Handoffs

[ultimate-deployment-workflow](../ultimate-deployment-workflow/SKILL.md) for release automation, [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for test design, [ultimate-data-workflow](../ultimate-data-workflow/SKILL.md) for import jobs.
