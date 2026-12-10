---
name: ultimate-monorepo-workflow
description: Work in multi-package repos - package boundaries, shared dependency versions, task order, caching, affected-only checks and multi-package releases. Skip for single-package repos. Use when editing workspaces or release flow.
argument-hint: "[workspace-setup | package-link | versioning | cache | release]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Monorepo workflow

**Single package means stop: this skill does not apply.** Check for `workspaces` in `package.json`, `pnpm-workspace.yaml` or similar. If there is one package, say so and hand back.

## Depth

- **Quick** (default): fix one package link, version mismatch or task order. Change, then build and test that package and its dependents.
- **Full**: cache or task-graph redesign, release flow, boundary enforcement. Add cache-invalidation tests and a packed-consumer check.

## Inputs and boundaries

Inventory package manager and lockfile, tool versions, apps vs libraries, public vs private packages, outputs, task graph, consumers and release tooling. Keep existing conventions; don't migrate the repo to another package manager or task runner. Discover installed commands.

Declare dependencies explicitly and import only public entry points. Block private-source imports and forbidden dependency directions. Check cycles and phantom dependencies with a clean install and build.

Align versions in intentional groups (shared tooling, runtime libraries, peers, platform exceptions). Blind uniformity can break native runtimes or peers; review manifests and lockfile before applying fixes.

## Task graph and cache correctness

Use the actual runner's schema for upstream builds, generated inputs, env/config inputs and outputs. If a task runner is in use, cached tasks must include build-affecting env, config, toolchain and generated inputs; keep secrets out of artifacts and logs; publish and migrate tasks are not cacheable. Example config: [turbo-example.md](resources/ultimate-monorepo-workflow/turbo-example.md).

## Validation

Run affected-package checks from a verified merge base plus downstream packages; keep full checks when the graph may be incomplete, and run a clean full build periodically.

If caching is used, confirm: unchanged task hits; source, public-env or shared-config change misses; outputs restore fully; unrelated inputs don't rebuild everything. Correctness before hit rate. Compare cold and warm timings before claiming speedups.

Pack libraries and install the tarballs in a temporary consumer: entry points, types, ESM/CJS, assets, peers, runtime deps. Workspace source resolution can hide missing `dist` files and undeclared dependencies.

## Releases (only if the repo publishes packages)

Follow the existing versioning and changelog policy. Review versions, ranges and publish order. Registry publishing across packages is not atomic: keep a manifest of package/version/hash/status, dry-run or pack first, and publish only with authorization. After an interruption, inspect the registry and resume the missing packages. Don't overwrite versions or unpublish shared dependencies; prefer deprecation or a corrected version.

## Verify

Run build, typecheck and targeted tests for changed packages and dependents, the packed-consumer check, and (if cached) the invalidation checks above. Test publishing only against a stub or disposable registry. Report boundary/task/manifest changes, actual results and unverified assumptions. Keep unrelated manifest and lockfile edits intact.

## Stop

Ask before publishing, changing the package manager, rewriting the lockfile wholesale or enabling remote caching. Done when affected checks pass, consumers resolve and the release (if any) is recorded or handed off unpublished.

## Handoffs

[ultimate-automation-workflow](../ultimate-automation-workflow/SKILL.md) for scripts and schedules, [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) for test strategy, [ultimate-dependency-upgrade-workflow](../ultimate-dependency-upgrade-workflow/SKILL.md) for version bumps.
