---
name: ultimate-code-cleaner
description: "Remove unused code, exports, files and dependencies, or break dependency cycles, without breaking public, configured or dynamic entry points. Use static analysis for candidates, then confirm."
argument-hint: "[target-path | --dry-run | --exports-only | --cycles | --full-purge]"
---

# Remove unused code safely

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

**Depth.** Quick (default): one file or export, confirmed by a source search and the build. Full (`--full-purge`, repo-wide): candidate inventory first, then removal in small batches.

**Candidate tools (JS/TS).** `knip` (unused files, exports, dependencies), `ts-prune` (unused exports), `depcheck` (unused dependencies). Run the ones installed or available via `npx`, and treat output as candidates, not proof. Other languages: use the compiler or linter's unused-symbol reports.

1. Establish the cleanup scope, baseline build/tests and user edits. Map entry points from package exports, framework routing, CLI scripts, external consumers, build/test config, conditional exports, plugins, reflection/DI, dynamic imports, generated registries and side-effect registrations.
2. Gather candidates using `knip` / `ts-prune` / `depcheck`, the installed compiler, Graphify or source search. Check tool freshness and coverage. Trace reachability from real entry points and distinguish type-only edges from runtime edges. Preserve uncertain/public candidates until a consumer check resolves the uncertainty. For cycles, capture the complete runtime path and observable consequence before choosing a fix.
3. Record each supported removal with evidence and affected consumers. For a broad cleanup, inspect the inventory before editing. Remove small coherent batches; after each batch, build and run targeted tests for the touched modules (never suites that hit live services). Keep cycle-breaking and boundary work scoped to the requested consequence.
4. Run relevant baseline-equivalent and consumer checks on the resulting state. Verify a dynamic plugin can still load, external exports resolve, and registration side effects still happen where applicable. Compare actual results and report baseline failures or unrun checks. Restore only the affected batch if verification fails.

A graph with fewer nodes is a bookkeeping result. The acceptance condition is that every removed symbol is demonstrably out of use and protected behaviors still work.

## Structural simplification and reachability corroboration

Pair candidate dead-code and cycle analysis with:
- **Code simplification playbooks:** [simplify-codebase](../archify/references/companion-skills/simplify-codebase/PLAYBOOK.md) and [code-simplification](../addyosmani-skills/references/code-simplification/PLAYBOOK.md) to eliminate redundant wrappers, dead feature flags, and over-abstracted helpers after reachability is disproved.
- **Structural graph analysis:** [trailmark-structural](../trailofbits-security/plugins/trailmark/skills/trailmark-structural/PLAYBOOK.md) to corroborate call-graph reachability alongside compiler/Knip/Graphify evidence.

## Stop

Stop and ask before deleting public exports, files with unclear ownership, or dependencies used by scripts or config you cannot read, and before any push. Done when every removed symbol has evidence, the build and targeted tests pass, and uncertain candidates are listed as kept.

## Role and handoffs

**Code maintenance specialist.** Own evidence-backed removal and runtime reachability. Use [ultimate-graphify-workflow](../ultimate-graphify-workflow/SKILL.md) and [ultimate-refactoring-workflow](../ultimate-refactoring-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Keep a runtime plugin, external export, and side-effect registration while removing a demonstrably unused private helper. Exercise the protected entry points after removal.
