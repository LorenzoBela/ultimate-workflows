---
name: ultimate-planning-workflow
description: "Write specs, implementation plans, task graphs and recovery steps sized to the risk. Use for a feature, migration or risky change that needs a plan before coding."
argument-hint: "[feature | migration | refactor | design-doc]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

# Planning

Planning produces a proposal; [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) in plan mode checks it before dependent work is dispatched. It does not add a human approval step or revoke existing authorization.

## Depth

- **Quick (default):** small or reversible work. A short checklist: goal, files, steps, check per step.
- **Full:** migrations, data/auth changes, cross-team or hard-to-reverse work. Spec plus task graph, recovery and risks. For production-route plans (plan hash, casebook, plan review), read [production plans](resources/ultimate-planning-workflow/production-plans.md).

Pick the artifact the decision needs (checklist, spec, design doc, RFC or ADR). Do not create all of them.

## Steps

1. Read the actual code, manifests, tests and requirements. Record goal, non-goals, current and proposed behavior, constraints, assumptions, acceptance criteria. Keep unknowns explicit.
2. Write observable requirements including failures, permissions and compatibility. Separate hard constraints from preferences. Compare the incremental option with realistic alternatives where the choice is open. No invented quotes or measurements.
3. Define boundaries, interfaces, state and failure handling. Specify timeout, retry, idempotency and cancellation for external operations. Boundaries and ADRs belong to [ultimate-architecture-workflow](../ultimate-architecture-workflow/SKILL.md).
4. Break work into tasks: ID, dependencies, owned files, a small deliverable, an acceptance check with a real outcome, and how to recover. Map each requirement to a check. Do not invent durations.
5. For substantial application work, use the [implementation and QA guide](resources/ultimate-planning-workflow/implementation-qa.md) for interfaces, failure boundaries and task handoff.
6. For migrations, plan expand, backfill, switch reads, contract. Recovery commands must be valid for the real environment; never suggest `git reset --hard` on the user's tree.

Slicing and spec playbooks: [to-spec](../mattpocock-skills/references/engineering/to-spec/PLAYBOOK.md), [to-tickets](../mattpocock-skills/references/engineering/to-tickets/PLAYBOOK.md), [implement-spec](../mattpocock-skills/references/engineering/implement-spec/PLAYBOOK.md), [spec-driven-development](../addyosmani-skills/references/spec-driven-development/PLAYBOOK.md), [constraint-driven-development](../addyosmani-skills/references/constraint-driven-development/PLAYBOOK.md), [planning-and-task-breakdown](../addyosmani-skills/references/planning-and-task-breakdown/PLAYBOOK.md), [spec-to-code-compliance](../trailofbits-security/plugins/spec-to-code-compliance/skills/spec-to-code-compliance/PLAYBOOK.md).

## Verify

Check that every hard requirement has a feasible task and check, producer/consumer names agree across tasks, and recovery commands exist in the target environment. Distinguish proposed checks from actual passes. Never plan checks that hit live services.

## Stop

Ask only for a real missing decision or authority, or before any push, deploy, delete or spend. Done when the plan lists tasks, checks, recovery and unresolved decisions, and the user's accepted decisions are preserved.

## Handoffs

[ultimate-research-workflow](../ultimate-research-workflow/SKILL.md) for evidence; [ultimate-architecture-workflow](../ultimate-architecture-workflow/SKILL.md) for boundaries and alternatives; [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) for plan review; [ultimate-project-workflow](../ultimate-project-workflow/SKILL.md) for cross-specialty work.
