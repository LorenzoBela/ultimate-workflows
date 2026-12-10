---
name: ultimate-debugging-workflow
description: "Diagnose bugs, regressions and intermittent failures: reproduce, form hypotheses, run safe experiments, make the smallest fix and verify it. Use for an observed error, hang, leak or incident."
argument-hint: "[symptom | error | regression-range | incident]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization.

# Debugging workflow

## Depth

Quick (default for small, reversible fixes): reproduce the symptom on baseline, isolate the cause, make the smallest repair, and rerun the failing case plus relevant neighboring behavior. Record the cause, actual results and any unrun check. If baseline reproduction is unavailable, distinguish the evidence that remains from a verified before/after result.

Full: use the optional connected ledger below only for multi-session work, production incidents, or work already following the [connected quality guide](resources/ultimate-quality/guide.md). Triage, bisection and verification apply at either depth.

## Optional connected ledger (multi-session or production incidents only)

Skip this section for ordinary single-session fixes.

Assign stable hypothesis and experiment IDs. Keep competing explanations, their predicted observations and a check that could refute each. Select the safest bounded experiment that distinguishes causes rather than simply retesting the leading guess. Retain unsuccessful attempts, counterevidence and nondeterministic trial conditions/results. Missing required target/infrastructure is blocked, not a fabricated reproduction or repeated repair.

Classify the supported cause as an implementation defect within the current plan or a design-level failure of an assumption/interface/decision. For design-level failures, link counterevidence to affected planning records, stop dependent dispatch, revise the plan and renew its semantic-hash-bound plan review. An ordinary expected implementation edit does not invalidate the semantic plan; an incompatible contract or broken consequential assumption does. Preserve unrelated valid tasks/evidence.

A repair experiment/change consumes one of the default **three repair attempts per task**; read-only diagnosis does not. Final-review repairs additionally obey the run's **three final-review repair rounds**, under existing time/cost budgets. Limits can be explicitly configured before the run but never silently expanded. On exhaustion retain the patch, receipts, rejected hypotheses and next discriminating action; report blocked for affected work.

A builder's repair claim becomes **resolved-unverified**. After integration, rerun the original failing check, protected adjacent behavior, affected dependencies and mandatory integration checks against the new exact integrated revision and relevant content hashes. An independent verifier/reviewer, given original criteria/raw evidence before builder conclusions, establishes **verified-fixed** or reopens/blocks the finding. Do not self-close through a success field. Pre-fix evidence and a worker-local branch do not establish post-fix integrated correctness.

Use for an observed error, regression, hang, leak, performance defect or intermittent failure. Inputs: reported versus expected behavior, affected revision/environment, reproduction material, available tests/logs, current user edits and authorized scope. Do not turn a diagnosis into an unrelated rewrite or assume production-change authority. Missing reproduction or target access is a stated limitation; useful read-only progress can continue.

## 1. Triage and containment

Identify consequence, affected users/components and evidence retention needs. For an active incident, consult the actual runbook and incident owner. Apply a specific rollback, flag, traffic or rate-limit change only when already authorized and its target, impact and recovery are understood; otherwise prepare the concrete mitigation while continuing safe diagnosis. Do not automatically revert schema/data or discard a dirty checkout.

Record runtime/library versions, configuration differences, exact error, timestamps, recent deployments and relevant trace IDs. Redact credentials and personal data. Heap dumps may contain secrets and require bounded storage/access; CPU profiles are not deterministic replay traces. Use real platform dump/replay formats only on supported targets.

## 2. Reproduce and localize

1. Capture the smallest meaningful symptom reproduction and run it on baseline code. At least one symptom case should fail before the fix and pass after it; boundary/regression cases may already pass and must retain their expectations.
2. Distinguish application failure from fixture, setup, infrastructure and pre-existing test failures. For intermittent behavior record trials, timing and uncertainty; a few retries do not prove absence of a bug.
3. Trace inputs/state through actual callers, asynchronous boundaries and sensitive sinks. Use a fresh graph where supported, corroborated with source/config/runtime evidence; shortest graph paths are hypotheses rather than exact runtime traces.
4. Rank hypotheses with predicted observations and a disconfirming check. Preserve logs/results so changing hypotheses does not erase contrary evidence.

When statistical localization is appropriate, collect **per-test** coverage for passing and failing tests; aggregate coverage alone cannot calculate Ochiai. For element e, score `ef / sqrt((ef+nf)*(ef+ep))`, where ef/ep count failing/passing tests executing it and nf failing tests not executing it. Handle a zero denominator. Treat ranking as correlation, keep source links and expand beyond the initial candidates when evidence disagrees. AST slicing and keyword relevance help navigation, not causal proof.

## 3. Resolve evidence gaps

Use the applicable primary source for a narrow API or version question. Compare sources and test conflicting assumptions when a consequential design choice depends on them. Report unresolved evidence gaps.

## 4. Regression bisection

Use only with verified good/bad endpoints and a runner whose result tracks the actual defect. The Bash example below is a scoped orchestration template; it was designed for an external executable reproduction script and a clean task-owned worktree. Never run it against an existing bisect session or unrelated dirty checkout.

```bash
#!/usr/bin/env bash
# Illustrative orchestration; execute only in a clean, task-owned worktree.
set -euo pipefail
: "${BAD_SHA:?known bad commit required}"
: "${GOOD_SHA:?known good commit required}"
: "${REPRO_RUNNER:?absolute executable script outside the bisected tree required}"
[[ -x "$REPRO_RUNNER" ]] || exit 2
[[ -z "$(git status --porcelain)" ]] || { echo "Preserve dirty work before bisecting" >&2; exit 2; }
[[ ! -e "$(git rev-parse --git-path BISECT_START)" ]] || { echo "Existing bisect session: preserve it" >&2; exit 2; }
initial_head=$(git rev-parse HEAD)
restore_checkout() {
  rc=$?
  trap - EXIT INT TERM
  if ! git bisect reset; then
    echo "Restore failed; original HEAD: $initial_head. Preserve files and recover manually." >&2
    rc=1
  fi
  exit "$rc"
}
trap restore_checkout EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
git bisect start "$BAD_SHA" "$GOOD_SHA"
git bisect run "$REPRO_RUNNER"
# Only inspect the result after git bisect run succeeds.
git show --no-patch --format=fuller refs/bisect/bad
```

Runner contract: **0=good**, **1=reproduced defect**, **125=untestable revision**. Infrastructure failure aborts with a distinct status outside 0–127. Keep the executable runner outside the changing source tree; no child shell can rely on an unexported function. Preserve logs for diagnosis. The exit trap resets the bisect checkout on success, failure and handled interruption; SIGKILL/power loss requires explicit recovery from recorded state. Skipped revisions next to the boundary may leave multiple candidates; do not claim one culprit without resolving that ambiguity. Delta-debug large diffs only in owned experiments and retain a compilable/reproducible predicate.

## 5. Repair and experiment

State the broken invariant, intended replacement, affected contracts and negative constraints before editing. Prefer a minimal correct diff; no arbitrary line quota may remove error handling. Choose normal scoped edits for small reversible fixes or unique task-owned worktrees for risky/competing experiments. Never delete an existing worktree to create a new one.

Delegate only when task authorization and real host capabilities support it. Roles such as reproducer, investigator, builder and independent reviewer are responsibilities, not API names or a mandatory nine-worker launch. Give workers distinct ownership, dependencies, available evidence and attempt/time limits. If a hypothesis repeatedly fails, revisit the invariant/localization rather than blindly patching; preserve incomplete work at budget exhaustion.

An execution record includes scope, baseline revision, dirty-state fingerprint, tool identity, actual command, artifacts, timeout/cancellation, exit status and verification result. Use pending/running/failed/cancelled/unavailable/completed-unverified/verified states. A print-only adapter, exit zero or PASS substring cannot establish verification. No fake orchestration script is supplied here.

## 6. Verify and integrate

Run the symptom reproduction, relevant previously passing contracts and appropriate build/type/lint/integration checks. Keep baseline failures and unrun checks visible. For high-risk boundaries, use supported mutation/property/concurrency/fault-injection tests when meaningful: configure thresholds per project and inspect equivalent, uncovered and timed-out mutants. Mutation score measures test sensitivity, not proof of repair.

Investigate leaks with retained-owner/allocation evidence; deadlocks with actual wait/blocking edges; UI hitches with measured frame-time distributions on the target device/workload. Use the target latency/frame/stack/resource budgets instead of universal 8.33ms or zero-hitch guarantees. Reproduction must demonstrate the reported consequence, not only a mocked implementation detail.

Integrate only the owned patch into the requested branch with supported repository tools and rerun checks on the integrated revision. Before clean teardown, inspect ownership, tracked/untracked/index changes, ancestry and retained logs. Prefer ordinary Git removal; keep dirty or unmerged work and report its location. No forced removal, branch deletion or invented AST merge is an automatic cleanup step.

## Completion and recovery

Report baseline symptom, supported cause/invariant, changed files, exact checks/results and unresolved limits. Material incidents receive a blameless timeline and evidence-supported prevention actions; do not manufacture five organizational causes. Persist useful redacted lessons only to an available authorized notes mechanism. If unresolved, preserve reproduction, hypotheses, checkpoints, owned artifacts and next discriminating test. Do not claim physical/production recovery from host-only verification.

## Multi-stage regression hunting, patch proof and binary crash analysis

Complement the connected hypothesis ledger and `git bisect` template above with these specialized debugging playbooks:

- **End-to-End Bug Reproduction & Patch Proof (`trailofbits-security`):** Follow [patching-bugs](../trailofbits-security/plugins/patching-bugs/skills/patching-bugs/PLAYBOOK.md) across its four explicit verification stages: [reproduce-bug](../trailofbits-security/plugins/patching-bugs/skills/reproduce-bug/PLAYBOOK.md) -> [validate-bug](../trailofbits-security/plugins/patching-bugs/skills/validate-bug/PLAYBOOK.md) -> [implement-patch](../trailofbits-security/plugins/patching-bugs/skills/implement-patch/PLAYBOOK.md) -> [prove-patch](../trailofbits-security/plugins/patching-bugs/skills/prove-patch/PLAYBOOK.md), followed by [post-patch-validation](../trailofbits-security/plugins/post-patch-validation/skills/post-patch-validation/PLAYBOOK.md).
- **Structured Regression Hunting (`trailofbits-security`):** For complex history bisection and regression adjudication, apply [regression-hunt](../trailofbits-security/plugins/regression-hunt/skills/regression-hunt/PLAYBOOK.md) ([prepare-regression](../trailofbits-security/plugins/regression-hunt/skills/prepare-regression/PLAYBOOK.md), [hunt-regressions](../trailofbits-security/plugins/regression-hunt/skills/hunt-regressions/PLAYBOOK.md), [reproduce-regression](../trailofbits-security/plugins/regression-hunt/skills/reproduce-regression/PLAYBOOK.md), [replay-regression](../trailofbits-security/plugins/regression-hunt/skills/replay-regression/PLAYBOOK.md), [adjudicate-regression](../trailofbits-security/plugins/regression-hunt/skills/adjudicate-regression/PLAYBOOK.md)).
- **Binary/DWARF Crash & Stack Triage:** Use [dwarf-expert](../trailofbits-security/plugins/dwarf-expert/skills/dwarf-expert/PLAYBOOK.md) when diagnosing native/firmware stack dumps, inlined frames, or ABI mismatches.
- **Root-Cause & Recovery Playbooks (`mattpocock-skills` & `addyosmani-skills`):** Apply [diagnosing-bugs](../mattpocock-skills/references/engineering/diagnosing-bugs/PLAYBOOK.md) and [debugging-and-error-recovery](../addyosmani-skills/references/debugging-and-error-recovery/PLAYBOOK.md).

## Stop

Stop and ask before any push, deploy, rollback, schema/data change, deletion or spend not already authorized. Done when the symptom reproduction passes after the fix, neighbors still pass, and unrun checks are listed.

## Role and handoffs

**Incident investigator.** Own reproduction, cause, and minimal repairs. Use [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) and [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Reproduce the failing symptom, distinguish a competing cause with a bounded experiment, and rerun protected neighbors. Route a disproved design assumption back to planning.
