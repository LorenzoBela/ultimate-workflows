---
name: ultimate-testing-workflow
description: "Pick and run the smallest tests that can fail for the actual risk: regression, integration, concurrency, browser, property or mutation. Use when adding or verifying tests for changed code."
argument-hint: "[test-suite | mock-payload | e2e-plan | --mutation | --fuzz | --e2e]"
---

# Test and verification workflow

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

**Depth.** Quick (default): one targeted test for the changed code path. Full: contract, concurrency or migration risk, with baseline comparison and injected-failure proof.

**Verify.** Run targeted tests for the changed code only. Never run suites that hit live services (production or shared APIs, paid or third-party backends); use fixtures, local databases or recorded responses, and stop if a test needs a live service.

Identify the behavior at risk, affected contracts, available runners, baseline and required checks. Choose the smallest set that can distinguish a broken implementation from a correct one. Preserve test and infrastructure failures as separate outcomes.

| Risk | Check |
|---|---|
| Specific regression or boundary | Exercise the public path with the failing case and relevant neighbors. Compare against baseline when feasible. |
| Contract or data migration | Exercise representative callers and persisted state, including mixed versions, partial failure and restart where relevant. |
| Concurrent or retried mutation | Synchronize overlapping requests or inject the retry condition. Inspect persisted effects and reconciliation, including duplicate and changed-payload cases. |
| Browser or accessibility | Use representative user journeys and viewport/device coverage. Check focus, keyboard and other applicable manual criteria alongside automation. |
| Many valid input combinations or weak assertions | Use property or mutation testing if it answers a material question and fits the project. Apply configured thresholds and inspect equivalent, uncovered and timed-out mutants. |

Use existing runners and representative fixtures. Choose seams where they preserve the relevant behavior and verify integration separately when mocked. A rollback fixture works only if tested operations share the transaction; otherwise isolate worker databases or schemas. Keep resource ownership explicit and validate cleanup independently. Synchronize on observable events rather than fixed sleeps. Record intermittent outcomes and give quarantined tests an owner and expiry.

Report exact commands, target, pass/fail/unrun checks and baseline issues. Verify what matters, such as actual side-effect counts, rather than substituting coverage percentages or matching response IDs.

## Installed runners

Select the runner for the risk class under test and keep raw command receipts for `casebook.py record-check`. Rows marked (UI) apply only when the change touches UI; skip them otherwise.

| Verification Need | Installed Runner / Playbook | Required Isolation & Assertion Rule |
|---|---|---|
| **(UI) Interactive Browser E2E & Accessibility (`agent-browser` & `addyosmani-skills`)** | [agent-browser](../agent-browser/SKILL.md) (`agent-browser --session <id> open/snapshot -i/click/close`) & [browser-testing-with-devtools](../addyosmani-skills/references/browser-testing-with-devtools/PLAYBOOK.md) | Pass unique `--session <task-id>` per parallel worker (`PF-15`). A click on an obscured, disabled, or off-viewport element fails deterministically. |
| **(UI) Multi-Width UI Layout & Refactor Wiring (`hallmark`)** | `node "../hallmark/scripts/sloplint.mjs" <file-or-url> --render [--kept] --json` | Assert `exit 0`, **`notRun == null`** (`PF-03`), and `0 FAIL` (plus `0 FAIL kept` on refactors). Serialize per target folder. |
| **(UI) Visual Consistency & Asset Performance (`design-taste-frontend`)** | `node "../design-taste-frontend/scripts/consistency.mjs" <target> --page <kind> --profile .taste-skill/chrome-<id> --port <5200..5290>` & `perf.mjs` | Isolate `--profile` and `--port` across concurrent workers (`PF-04`, `PF-15`). |
| **(UI) UI Anti-Pattern & SARIF Detection (`impeccable`)** | `cmd /c "set DO_NOT_TRACK=1&& "../impeccable/scripts/impeccable.cmd" detect <path-or-url>"` | Exit `0` = pass; exit `2` = findings detected; exit `1`/`127` = runner error. |
| **Property-Based, Mutation & Fuzz Testing (`trailofbits-security` & `archify`)** | [property-based-testing](../trailofbits-security/plugins/property-based-testing/skills/property-based-testing/PLAYBOOK.md), [mutation-testing](../trailofbits-security/plugins/mutation-testing/skills/mutation-testing/PLAYBOOK.md), [testing-handbook-skills](../trailofbits-security/plugins/testing-handbook-skills/skills/harness-writing/PLAYBOOK.md) (`address-sanitizer`, `libfuzzer`, `cargo-fuzz`, `atheris`), and [test-value](../archify/references/companion-skills/test-value/PLAYBOOK.md) | Use to evaluate assertion strength, parser boundaries, and equivalent/surviving mutants alongside [test-driven-development](../addyosmani-skills/references/test-driven-development/PLAYBOOK.md). |
| **Security Audit Ledger & Findings Schema (`security-audit`)** | `node "../security-audit/validate-coverage-ledger.cjs" <ledger.json>` & `node "../security-audit/validate-findings.cjs" <findings.json>` | Both must exit `0` before any full security audit report is marked complete. |

## Stop

Stop and ask before touching a live service, shared database or paid API, or running a destructive fixture. Done when the targeted tests pass, fail on the injected defect, and unrun checks are listed.

## Role and handoffs

**Verification engineer.** Own outcome assertions and failure coverage. Use [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) and [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Run a baseline regression and inject a duplicate side effect. The same suite must verify normal behavior and fail on the injected duplicate by checking persisted state.
