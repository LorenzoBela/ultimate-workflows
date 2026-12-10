---
name: ultimate-dependency-upgrade-workflow
description: Safely audit, triage, and execute dependency upgrades, reachable CVE security patches, and breaking major-version updates with SemVer/peer-dep checks, official changelog/codemod analysis, lockfile integrity verification, and isolated regression testing. Triggers on "upgrade dependencies", "patch cve", "update packages", "npm audit", "outdated deps", or "/ultimate-dependency-upgrade-workflow".
argument-hint: "[cve | minor | major | package-name | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve lockfile integrity, existing package-manager conventions, and supply-chain safety.

# Dependency upgrade workflow

Upgrade intentionally: triage real CVE reachability over raw scanner noise, isolate risky major bumps from routine patches, read official changelogs before editing, and prove green builds/tests before merging.

## 1. Audit & reachability triage

Inspect the actual manifest and lockfile (`package.json` + `bun.lock`/`package-lock.json`/`pnpm-lock.yaml`, `pyproject.toml`, `Cargo.toml`, `go.mod`):
1. Run native audit & outdated commands:
   - JS/TS: `npm audit` / `pnpm audit`, `npm outdated` / `bun outdated`, and `npx expo-doctor` (for Expo repos).
   - Python: `pip-audit`, `pip list --outdated`.
   - Rust/Go: `cargo audit`, `govulncheck ./...`.
2. **Triage by risk & reachability (never blindly bump everything)**:

| Bucket | Criteria | Action |
|---|---|---|
| **P0 — Urgent CVE** | Critical/High CVSS **AND** reachable in production runtime path (not dev/test-only) | Patch immediately in its own isolated commit/PR |
| **P1 — Patch / Minor** | SemVer patch/minor updates, non-breaking bugfixes, or Expo SDK patch alignment | Batch cleanly, verify lockfile & tests |
| **P2 — Major / Breaking** | Framework, runtime, ORM, or core SDK major bumps (`1.x -> 2.x`) | Upgrade **one major package per isolated commit/PR** |
| **Defer / Document** | Unreachable transitive dev-only CVE with no upstream fix | Record reachability rationale; do not force broken overrides |

## 2. Changelog, peer-dep & supply-chain checks

Before modifying versions:
- Read official release notes, breaking changes, and migration guides via [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md).
- Check peer-dependency compatibility (especially React / Next.js / Expo SDK — always use `npx expo install --fix` in Expo projects).
- Check for official codemods (`npx @next/codemod`, `npx jscodeshift`, etc.).
- **Supply-chain hygiene**: Prefer well-maintained packages with verified provenance/lockfile hashes; never add unverified forks or `--force` / `--legacy-peer-deps` hacks without documenting the exact conflict.

## 3. Isolated execution & lockfile hygiene

1. Apply P0 CVE patches first and verify green.
2. For each P2 major upgrade:
   - Update the target package + aligned peer deps.
   - Run official codemods if available.
   - Fix remaining type/API breaks cleanly — never silence breaking changes with `@ts-ignore`, `any`, or deleted tests.
3. Inspect the lockfile diff: confirm no unintended duplicate major versions of core libs (e.g., two copies of `react` or `zod`) or extraneous transitive bloat.

## 4. Full verification gate

Every upgrade batch must pass:
1. **Typecheck**: `tsc --noEmit` / `mypy` / `cargo check`
2. **Lint**: `eslint` / `expo lint` / `ruff`
3. **Tests**: targeted tests for the changed code
4. **Production build**: `npm run build` / `eas build` / `cargo build --release` (catches bundler/SSR/native breaks that dev mode misses)
5. **Re-audit**: re-run `npm audit` / `pip-audit` / `govulncheck` / `expo-doctor` and report resolved CVEs plus any remaining non-reachable advisories.

## Role and handoffs

**Dependency maintainer.** Own CVE triage, compatibility verification, and lockfile hygiene. Hand off multi-step framework/schema cutovers to [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md), deep exploitability/reachability audits to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md), and bundle-size regressions to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md).

## Representative acceptance case

Patch a reachable High CVE in a production API dependency and upgrade a major framework package: land the CVE patch in commit 1 with green audit/tests, run the official codemod and fix breaking APIs for the major bump in commit 2, confirm clean lockfile diff, and pass typecheck, lint, tests, and production build.
