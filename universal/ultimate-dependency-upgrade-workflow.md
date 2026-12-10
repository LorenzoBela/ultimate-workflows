---
name: ultimate-dependency-upgrade-workflow
description: Audit and upgrade dependencies - triage CVEs by reachability, batch minor/patch updates, move major versions one at a time with changelog and codemod checks, and verify build and tests. Use for outdated packages or npm audit.
argument-hint: "[cve | minor | major | package-name | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve lockfile integrity, existing package-manager conventions, and supply-chain safety.

# Dependency upgrade workflow

Upgrade on purpose: triage real CVE reachability over scanner noise, keep risky majors apart from routine updates, read official changelogs first, and prove build and tests before merging.

## Depth

- **Quick** (default): minor/patch batch or one CVE patch.
- **Full**: one or more majors, framework/runtime/ORM bumps, or peer-dependency conflicts. One major per change.

## 1. Audit and triage

Inspect the manifest and lockfile (`package.json` + `package-lock.json`/`pnpm-lock.yaml`/`bun.lock`, `pyproject.toml`, `Cargo.toml`, `go.mod`). Run the native commands:
- JS/TS: `npm audit` / `pnpm audit`, `npm outdated` / `bun outdated`; Expo repos also `npx expo-doctor`.
- Python: `pip-audit`, `pip list --outdated`. Rust/Go: `cargo audit`, `govulncheck ./...`.

| Bucket | Criteria | Action |
|---|---|---|
| P0 urgent CVE | Critical/High and reachable in the production runtime path | Patch now, in its own commit/PR |
| P1 patch/minor | Non-breaking updates | Batch (section 2) |
| P2 major | Framework, runtime, ORM or core SDK majors | One major per commit/PR (section 3) |
| Defer | Unreachable dev-only transitive CVE, no upstream fix | Record the reasoning; no broken overrides |

## 2. Batch minor updates

1. List what would change: `npx npm-check-updates --target minor`.
2. Apply it: `npx npm-check-updates --target minor -u`, then the install command (`npm install`, `pnpm install` or `bun install`).
3. Run typecheck, build and targeted tests. If something breaks, bisect by reverting half the batch.
4. Review the lockfile diff for duplicate copies of core libraries (e.g. two `react`).
In Expo repos run `npx expo install --fix` instead of picking versions by hand.

## 3. Majors, one at a time

1. Read the official release notes and migration guide ([ultimate-research-workflow](../ultimate-research-workflow/SKILL.md)); check peer-dependency compatibility and official codemods (`npx @next/codemod`, `npx jscodeshift`, etc.).
2. Update the package and its aligned peers; run the codemod.
3. Fix remaining type/API breaks properly. Never hide them with `@ts-ignore`, `any` or deleted tests.
4. Run the gate below before starting the next major.

Supply-chain hygiene: prefer maintained packages with verified provenance; no unverified forks, and no `--force` or `--legacy-peer-deps` without documenting the exact conflict.

## Verify

Every batch must pass: typecheck (`tsc --noEmit`, `mypy`, `cargo check`), lint (`eslint`, `ruff`), targeted tests for changed code, production build (`npm run build`, `cargo build --release`) and a re-audit showing resolved CVEs and remaining non-reachable advisories. Don't run suites that hit live services.

## Stop

Ask before force-resolving peer conflicts, adopting a fork, bumping a runtime or framework major without a plan, or pushing. Done when the gate passes, the lockfile diff is clean and the re-audit is reported.

## Handoffs

[ultimate-migration-workflow](../ultimate-migration-workflow/SKILL.md) for multi-step framework cutovers, [ultimate-security-audit-workflow](../ultimate-security-audit-workflow/SKILL.md) for exploitability audits, [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md) for bundle-size regressions.
