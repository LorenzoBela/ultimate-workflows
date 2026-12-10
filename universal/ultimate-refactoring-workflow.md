---
name: ultimate-refactoring-workflow
description: "Restructure code without changing behavior: characterization tests, incremental steps, optional strangler or Mikado plans, and rollback. Use for refactors, debt cleanup and modernization."
argument-hint: "[target-component | refactor-goal | --strangler | --mikado | --golden-master]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# Refactoring and modernization workflow

**Depth.** Quick (default): local rename or extraction; check callers and run targeted tests. Full: subsystem replacement; characterization corpus, dependency plan, incremental routing and rollback gate.

## Inputs and behavioral boundary

Define pain/goal, interfaces, observable behavior, baseline tests/performance, dynamic/plugin consumers and compatibility. Preserve behavior unless user authorizes a change; separate known-bug fixes from structure. Inspect dirty/staged/untracked baseline and preserve unrelated work.

Scale method to risk: local rename needs caller checks; subsystem replacement may need characterization, dependency plan and incremental routing. Do not require Strangler Fig or large snapshots for every refactor.

## Safety harness and impact evidence

Capture representative legacy inputs/outputs before editing, including failures/boundaries/effects. Freeze expected fixtures with provenance and redact production data. Normalize only documented nondeterminism; don't conceal meaningful differences. Identify preserved bugs and authorized behavior changes explicitly.

Combine characterization/differential checks with targeted assertions; snapshots can preserve irrelevant/incorrect behavior. Establish passing baseline and prove detection of a relevant injected regression in an isolated fixture where feasible. Expectations recomputed from already-modified legacy code are not frozen golden baselines.

Trace callers, exports, dynamic imports, entrypoints, config, reflection and external clients. Graph metadata can aid analysis but stale/incomplete graphs are not deletion proof. Corroborate source/runtime evidence before removing flags/helpers/public APIs; uncertain reachability stays uncertain.

## Incremental experiments and scoped rollback

Use a small dependency/Mikado plan when prerequisites matter. Change one isolated part; if it fails, record prerequisite and restore only this task's experiment. `git revert` undoes commits, not arbitrary uncommitted edits. Use isolated worktree/branch or recorded patch with verified ownership; never blanket-reset user work.

Solve prerequisites in reviewable increments and rerun behavior checks after meaningful steps. Complexity/nesting metrics are diagnostics, not universal limits. Prefer simpler interfaces with less incidental coupling; measure sensitive paths before speed claims.

## Strangler migration when justified

Introduce compatible adapter/router and new implementation alongside legacy. Shadow compare only side-effect-safe work or sandboxed/captured effects; never double-charge/send by replaying production writes to both systems.

Define routing identity, sufficient sample/observation gates, expected differences, error/latency limits and tested kill switch. Keep mixed revisions/schema/state compatible with expand-contract and resumable backfill. Account for in-flight work, sessions and external effects when routing back. Percent ramps alone do not prove safety.

Delete legacy paths after equivalence/usage evidence, client compatibility window and recovery gate. Check flag consumers, operational usage and retained data before declaring dead. Preserve rollback artifacts/config for agreed window.

## Validation, recovery and evidence

**Verify:** run the frozen corpus, targeted tests for changed code (never suites that hit live services), contracts, failures/cancellation and relevant performance checks. Cover dynamic entrypoints/old clients. Verify unrelated edits survive failed experiments. Test mixed versions, resumed backfill and route rollback without duplicate effects/data loss.

Return structure changes, equivalence evidence, authorized differences, actual commands/results and unverified consumers. Compilation alone is not zero regressions. Don't migrate design tokens/framework or reformat unrelated files without need.

## UI harness and structural simplification

For code-level structural refactors, apply step 4. The sloplint harness (steps 1-3) applies to UI refactors only; skip it for backend, library or non-web code.

When refactoring, restyling, or modernizing a web frontend:

1. **Pre-edit DOM & Wiring Snapshot (`hallmark`):** Before modifying markup, components, or styles on an existing web UI, follow [redesign.md](../hallmark/references/redesign.md) and run:
   ```powershell
   node "../hallmark/scripts/sloplint.mjs" <target> --before
   ```
   This records every link (`href`), form, input field (`name`, `type`), event handler, heading, `id`, and `data-testid` in `.hallmark/before.json` and captures baseline screenshots in `.hallmark/before/`.
2. **Explicit Redesign Depth:** Select `polish` (fix tells/tokens in-place, keep layout and system), `restyle` (keep layout and wiring, replace visual system), or `full` (recompose layout and system while preserving 100% of content and wiring), or use Impeccable's [distill.md](../impeccable/reference/distill.md) to strip incidental UI complexity.
3. **Post-edit Wiring Equivalence Proof (`--kept`):** Run:
   ```powershell
   node "../hallmark/scripts/sloplint.mjs" <target> --render --kept --json
   ```
   Assert `notRun == null` and zero unapproved `FAIL kept` findings. Any dropped link, field, handler, test hook, or script selector fails the gate (`FAIL kept`) unless explicitly authorized by the user and recorded in the CSS stamp (`/* Hallmark · dropped ... · reason */`). Inspect `.hallmark/compare.html` for side-by-side before/after verification.

Any refactor (step 4):

4. **Module and dependency simplification:** apply [improve-codebase-architecture](../mattpocock-skills/references/engineering/improve-codebase-architecture/PLAYBOOK.md) (consolidating shallow coupled modules into deep testable interfaces), [code-simplification](../addyosmani-skills/references/code-simplification/PLAYBOOK.md), [deprecation-and-migration](../addyosmani-skills/references/deprecation-and-migration/PLAYBOOK.md), and [simplify-codebase](../archify/references/companion-skills/simplify-codebase/PLAYBOOK.md).

## Stop

Stop and ask before changing public behavior, removing a public API, running a data migration, or any push or deploy. Done when the baseline checks pass on the candidate, authorized differences are listed, and unverified consumers are named.

## Role and handoffs

**Modernization engineer.** Own behavior preservation and incremental migration. Use [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) and [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Introduce an internal seam with a dynamic consumer still in use. Exercise public behavior on baseline and candidate, then verify recovery leaves unrelated edits and committed data intact.
