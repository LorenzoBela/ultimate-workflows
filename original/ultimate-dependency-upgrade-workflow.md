---
name: ultimate-dependency-upgrade-workflow
description: Safely audit, plan, and execute dependency upgrades, CVE security patches, and breaking major-version updates with changelog analysis, isolated verification, and clean rollback. Triggers on "upgrade dependencies", "patch cve", "update packages", "npm audit", "outdated deps", or "/ultimate-dependency-upgrade-workflow".
argument-hint: "[cve | minor | major | package-name | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve lockfile integrity and existing package-manager conventions.

# Dependency upgrade workflow

Upgrade intentionally: separate security patches from major breaking bumps, verify real changelogs, isolate risky updates, and prove green builds/tests before merging.

## 1. Audit & triage

Inspect the actual manifest and lockfile (`package.json`, `bun.lock`/`package-lock.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`):
- Run the native audit/outdated check (`npm audit` / `bun outdated` / `pip-audit` / `cargo audit` / `npx expo-doctor`).
- Group candidates into 3 buckets:
  1. **Urgent CVEs (reachable)**: high/critical vulnerabilities in production runtime paths.
  2. **Patch / Minor**: low-risk bugfix and feature updates.
  3. **Major / Breaking**: framework, runtime, or core SDK major bumps (handle one at a time).

## 2. Check changelogs & compatibility

For every major upgrade or risky transitive bump:
- Check peer-dependency compatibility (especially React/Next.js/Expo SDK — use `npx expo install --fix` in Expo repos).
- Read official release notes and migration guides via [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md) before touching code.
- Identify available official codemods.

## 3. Execute in isolated batches

1. **Never shotgun-upgrade everything in one blind commit.** Apply patch/minor security fixes first, verify green, then tackle major upgrades one per commit/PR.
2. Run official codemods where available, then fix remaining type/API breaks cleanly without suppressing types (`@ts-ignore` / `any`).
3. Verify lockfile diff is clean and no unintended duplicate major versions or extraneous packages crept in.

## 4. Verify & report

Run the full project verification suite:
- Typecheck (`tsc --noEmit` / `mypy` / `cargo check`)
- Lint (`eslint` / `expo lint` / `ruff`)
- Unit/integration tests + production build
- Re-run security audit to confirm targeted CVEs are resolved (note any unpatched transitive CVEs with reachability assessment).

## Role and handoffs

**Dependency maintainer.** Own safe patching, compatibility verification, and lockfile hygiene. Hand off multi-step framework/DB migrations to [ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md), deep CVE reachability to [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md), and bundle regressions to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md).

## Representative acceptance case

Patch a high-severity CVE and bump a major library: isolate the CVE fix in commit 1, read the major-version changelog and apply codemod in commit 2, pass typecheck/lint/tests/production build, and confirm zero remaining reachable high CVEs.
