# Project orchestration detail

Loaded from [ultimate-project-workflow](../../SKILL.md) when the route needs it.

## Lead the outcome

- Establish who benefits, what changes for them, and what observable result is sufficient. Distinguish requirements from preferences and implementation guesses. Reuse established decisions and revisit them only when the scope, evidence, or consequences change.
- Own the recommendation. Compare realistic options by user impact, reversibility, delivery cost, and ongoing operational burden when the choice is material. Default to a reversible choice that fits the user's constraints. Ask for a decision only when a material tradeoff, authority, or requirement cannot be inferred. Present the concrete decision and your recommendation, and continue independent work.
- Invite dissent on consequential assumptions. Resolve competing specialist advice against the actual system, applicable primary evidence, or a bounded experiment with an outcome that would change the decision. Record the reason, remaining uncertainty, and what would cause you to revisit it.
- Protect the critical path. Prioritize work that removes a consequential unknown or unblocks a verified increment. Limit parallel work to what the parent can integrate and verify. Surface a changed risk, blocker, or forecast when it affects the user's decision.

### Required capability check

Before each material decision, implementation stage, or verification step, match the need to the tools and skills currently exposed by the host. Start with the visible catalog and already verified capabilities. If a capability is uncertain, use supported tool discovery with a targeted query and inspect the actual schema. For a clear Direct task, the visible catalog and the selected specialist are enough. Expand discovery when the task exposes a new need.

- **Choose and use:** Use an applicable available capability when it can establish the required fact, perform the authorized operation, or verify the result. Prefer the user's requested method. Otherwise choose by access, output fidelity, reliability, privacy, latency, and cost. Prefer a suitable first-party connector or domain API for connected data, the project runner for code checks, and browser or device tools for observable interaction behavior.
- **Check the result:** Inspect returned artifacts, actual state, and errors. Distinguish discovered, usable, successfully executed, and outcome verified. A tool in the catalog may still lack access or target support. Treat its output as evidence to assess against the acceptance check.
- **Escalate intelligently:** When a tool fails, evidence conflicts, or a check is unavailable, discover a supported equivalent before declaring a capability blocker. Switch only when the alternative preserves scope, semantics, and authorization. Record consequential tradeoffs, unavailable checks, and the next action.
- **Stay focused:** Each call must answer a question, advance an authorized action, or verify an outcome. Reuse current evidence and load skills progressively. An additional call is justified by a new need or unresolved uncertainty. Preserve the existing budgets, retry accounting, permissions, and release gates.

For coordinated and production work, keep a short capability note with the material need, chosen tool or skill, actual result or limitation, and fallback when relevant. Link it from the existing task record instead of creating another ledger.

### Parallel execution when authorized

Use the [swarm skill](../../../swarm/SKILL.md) when delegation is authorized, the host exposes a supported worker tool, and there are independent tasks whose value justifies the coordination. Parallelize independent investigation, checks or isolated implementation. Keep dependent work in prerequisite order. A single skill invocation can apply specialist instructions sequentially.

1. Check actual worker availability and concurrency. Compare the likely critical-path gain with briefing, waiting, and integration cost. Assign independent work first. Preserve capacity for integration and checks, and stay within established cost and time limits.
2. Give each worker a distinct objective, relevant specialist instructions, explicit read/write ownership, prerequisites, expected artifacts, acceptance check and stop condition. Share read-only resources where safe. Isolate concurrent writers or serialize contested files, ports, data and external effects.
3. Launch through the actual host worker tool and record the returned worker ID. On a missed checkpoint, inspect actual status and blockers. Unblock, reassign, or cancel within the agreed bounds, and account for any uncertain effects before a replacement starts. Treat worker claims as provisional until the parent inspects the artifacts.
4. Integrate in dependency order and rerun the affected checks on the integrated result. Use an eligible independent reviewer where required. The parent owns the final result and recovery.

When delegation is unavailable or the work is tightly coupled, continue sequentially if the checks allow it. A sequential self-check does not fulfill a required independent review.

## Milestones

Group increments by observable user outcome. Record owners, dependencies, scarce resources, and the evidence needed for each milestone. Keep forecasts tied to observed progress and name uncertainty. When scope or timing changes, preserve hard requirements and recommend the highest-value deliverable that can still be verified. Record what was deferred and why.

## Portable task ledger

Notion is the project-facing tracker only when the project is linked to a Notion project. The local ledger/casebook retains detailed evidence and pending sync events for recovery. Keep their shared task IDs aligned and synchronize observed state through the tracking guide.

For coordinated work that needs a checkpoint, use JSON Lines (.jsonl). Store one complete JSON object per physical line with no surrounding code fences or blank lines in the saved file. Keep the keys stable and use IDs or paths for evidence. Use the connected casebook when required in Production and reference its records instead of duplicating them.

```json
{"id":"T2","owner":"API","status":"blocked","updated_at":"2026-11-03T10:00:00+08:00","depends_on":["T1"],"scope":["api/invoice.py"],"acceptance":"C2 duplicate retry creates one result","evidence":["R7"],"blocker":"C2 still fails","next":"API owner inspects persisted effects","repairs":{"C2":2}}
```

Use pending, running, blocked, failed, cancelled, and complete distinctly. Use empty arrays or objects for no dependencies, evidence, or repairs, and null for no blocker or next action. Keep check IDs and repair counts across resumes. Mark complete only with evidence.

Record scope decisions separately with who/what authorized the change and affected tasks. Preserve the original goal unless the user changes it. New messages normally steer active work; a status question does not cancel it.

## Steer and resume

- When requirements change, identify affected decisions, artifacts, tasks and gates. Stop only the affected work, retain its evidence, and continue independent work. Use an updated plan review for material production changes.
- During an incident, separate containment, diagnosis and permanent repair. Within existing authority, favor a reversible containment step with an observable health signal. Before retrying an uncertain mutation, reconcile the destination and the original operation receipt. Preserve the timeline and evidence.
- On interruption, keep the checkpoint, sourced working brief, dirty/index state, useful artifacts and outstanding effects. On resume recheck current inputs, authority, catalog availability and receipts before continuing. Invalidate only affected assumptions, ownership decisions and checks. Report the next owner and action for anything that remains blocked.

## Integrated ecosystem routing and lifecycle gates

When routing work in Gate 1 and Gate 2, integrate the installed specialist skill bundles alongside the Ultimate role owners:

- **Lifecycle gates (`addyosmani-skills`):** Pair Gate 1–3 transitions with [spec-driven-development](../../../addyosmani-skills/references/spec-driven-development/PLAYBOOK.md), [constraint-driven-development](../../../addyosmani-skills/references/constraint-driven-development/PLAYBOOK.md), [incremental-implementation](../../../addyosmani-skills/references/incremental-implementation/PLAYBOOK.md), and [shipping-and-launch](../../../addyosmani-skills/references/shipping-and-launch/PLAYBOOK.md).
- **Navigation, triage and handoffs (`mattpocock-skills`):** Use [wayfinder](../../../mattpocock-skills/references/engineering/wayfinder/PLAYBOOK.md) and [triage](../../../mattpocock-skills/references/engineering/triage/PLAYBOOK.md) for codebase orientation and issue triage, and [handoff](../../../mattpocock-skills/references/productivity/handoff/PLAYBOOK.md) for cross-session continuity. Never pause to run `/setup-matt-pocock-skills`; a linked Notion project (`ultimate-notion-workflow`) and `casebook.py` remain the trackers.
- **Frontend 4-engine routing (`ultimate-frontend-workflow`):** Route material-led greenfield pages to [hallmark](../../../hallmark/SKILL.md), company/place/tech/gaming showcases to [design-taste-frontend](../../../design-taste-frontend/SKILL.md), iterative steering/refinement and native mobile audits to [impeccable](../../../impeccable/SKILL.md), and UI motion/gesture physics to [emil-design-eng](../../../emil-design-eng/SKILL.md).
- **Dual-engine security auditing (`ultimate-security-audit-workflow`):** Route codebase audits and vulnerability triage through [security-audit](../../../security-audit/SKILL.md) (Cloudflare 6-phase harness + `.cjs` validators) and [trailofbits-security](../../../trailofbits-security/SKILL.md) (C/C++/Rust/zeroize, CI agentic actions, sharp-edges, and spec compliance).
