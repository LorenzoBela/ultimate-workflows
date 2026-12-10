---
name: ultimate-performance-booster-workflow
description: "Find and fix real performance bottlenecks: measure a baseline, profile, apply one change at a time, and re-measure. Use for slow queries, endpoints, pages, screens, bundles or builds."
argument-hint: "[target | route | query | bundle | screen | service | --budget]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization, correctness invariants, and existing stack choices.

# Performance booster workflow

Measure first, isolate proven chokepoints, research version-accurate best practices, apply one reversible lever at a time, and prove measurable before/after gains on the exact integrated revision.

## Choose the depth

- **Focused pass** (default; single slow query, component re-render, endpoint, or bundle spike): capture a reproducible baseline on the target workload, profile the hot path, apply the smallest verified fix, rerun the exact baseline plus relevant tests, and report Before vs. After numbers with limits. The `perf_ledger.py` gate is optional here.
- **Connected optimization campaign** (also required whenever you claim a percentage gain; multi-layer latency, Core Web Vitals, mobile FPS/TTI, database scaling, or architectural bottlenecks): apply the [connected quality guide](../ultimate-review-workflow/resources/ultimate-quality/guide.md) with stable bottleneck/experiment IDs, version-bound baselines, explicit trade-off records, bounded repair/experiment budgets, and independent code-mode verification via [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md).

## Shared verdict, evidence and budget contract

Every optimization pass ends with one typed outcome — **`improved`**, **`needs_revision`**, or **`blocked`** (precedence: **blocked > needs_revision > improved**) — bound to:
- target scope, environment/runtime/package versions, build mode, and exact base/head Git revisions (plus uncommitted content hashes if dirty)
- reproducible baseline and post-change benchmark commands, sample counts, and raw distributions (never dev-mode numbers presented as production wins, and never fabricated or extrapolated percentages)
- explicit separation of **observed**, **inferred**, **unrun**, and **unavailable** evidence

Default experiment bounds: **3 optimization attempts per chokepoint** under existing time/cost budgets. Read-only profiling does not consume an attempt. If a lever produces neutral, noisy, or negative delta, revert it, keep the receipt in the experiment ledger, and move to the next ranked hypothesis. Missing target hardware, production-like data volume, or profiler access is reported as **`blocked`** or an explicit verification limit — never papered over with synthetic guesses.

## 1. Scope, workload and reproducible baseline

Before editing any code:
1. **Lock the target and primary metric**: name the exact route, screen, query, job, or build step and its concrete budget (e.g., p50/p95/p99 latency, FPS/frame-time distribution, LCP/INP/CLS/TTI, JS/CSS gzipped bundle bytes, RSS/heap retained bytes, SQL execution time + buffer hits, throughput req/s).
2. **Record environment fingerprint**: OS, CPU/device class, runtime/framework/DB versions, build mode (`production` / release build unless explicitly optimizing dev/CI speed), dataset scale, and warm vs. cold cache state.
3. **Capture a repeatable baseline**: run a deterministic benchmark or profiler command with **>= 3 warmup runs** and **>= 10 measured iterations** (report `p50`/`p95`/`p99` + `stddev`, never a single lucky run). Use [perf_ledger.py](resources/ultimate-performance-booster-workflow/perf_ledger.py) (`bench` and `compare`) to record JSON baselines and check gains against the **>= 5% and > 1σ noise-floor** threshold. It is required only for claimed % gains or multi-step campaigns; for a small fix, a before/after timing from any repeatable command is enough. If no harness exists, write the smallest reusable benchmark script outside production code paths.

## 2. Profile and rank chokepoints

Collect real runtime/profiler evidence across the applicable layers; treat static suspicion as a candidate hypothesis until measured:

| Layer | Primary Profiling Signals | Evidence Required Before Optimizing |
|---|---|---|
| **Web / Frontend** | Core Web Vitals (LCP, INP, CLS), network waterfalls, main-thread Long Tasks (>50ms), React Profiler commit/re-render counts, bundle analyzer treemaps, font/image transfer sizes | Trace, flamegraph, profiler commit log, or bundle breakdown naming exact chunks/components |
| **Mobile (RN / Expo / Android)** | JS & UI thread FPS, dropped frames, bridge/JSI serialization volume, list virtualization (FlatList vs. FlashList), Hermes startup/TTI, native memory pressure | Device/emulator frame-time trace, React DevTools/Perf Monitor capture, or startup trace |
| **Backend / API / Edge** | CPU flamegraphs, event-loop lag, sequential I/O waterfalls, N+1 upstream calls, JSON/schema serialization cost, connection pool saturation, cold starts | Profiler stack, distributed trace spans, or instrumented stage timings |
| **Database / Storage** | `EXPLAIN (ANALYZE, BUFFERS)`, sequential scans on large tables, missing/composite/covering indexes, N+1 queries, over-fetched columns, lock/vacuum contention | Actual query plan with rows, loops, shared hit/read buffers, and execution ms |
| **Build / CI / Tooling** | Bundler/transpiler step timings, uncached tasks, redundant typecheck/lint passes, dependency resolution overhead | Build trace or per-step wall-clock breakdown |

Rank candidates by **Impact × Confidence / Effort** (Pareto 80/20). Select the top 1–3 chokepoints driving the bulk of the cost. Explicitly defer micro-optimizations on cold paths.

## 3. Research version-accurate best practices

Ground every optimization in the exact installed stack and version — never rely on stale memory:

1. **Built-in playbook & installed specialist skills (consult first):**
   - **Core Best-Practices Playbook:** [best-practices-playbook.md](resources/ultimate-performance-booster-workflow/best-practices-playbook.md) — concrete high-leverage patterns for Web/Next.js, React Native/Expo, Backend/API, Postgres/Supabase (including RLS `initPlan`), Caching, and Build/CI.
   - **React / Next.js:** [vercel-react-best-practices](../react-best-practices/SKILL.md), [next-best-practices](../next-best-practices/SKILL.md), [cdn-caching](../vercel-cdn-caching/SKILL.md), [runtime-cache](../vercel-runtime-cache/SKILL.md), and a write subagent for Vercel/Core Web Vitals/edge/bundle work.
   - **React Native / Expo / Android:** [react-native-best-practices](../react-native-best-practices/SKILL.md), [vercel-react-native-skills](../react-native-skills/SKILL.md), [android-native-dev](../android-native-dev/SKILL.md).
   - **Postgres / Supabase / Data:** [supabase-postgres-best-practices](../postgres-best-practices/SKILL.md), [ultimate-database-workflow](../ultimate-database-workflow/SKILL.md), [ultimate-caching-workflow](../ultimate-caching-workflow/SKILL.md).
   - **UI Motion & General Engineering:** [animation-performance](../emil-design-eng/references/animation-performance/PLAYBOOK.md), [performance-optimization](../addyosmani-skills/references/performance-optimization/PLAYBOOK.md).
2. **External & comparative research:** When a bottleneck involves a version-specific API change, runtime quirk, or non-obvious architectural trade-off, invoke [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md) (`focused` for narrow API/version checks, `comparative` for competing strategies, `full` only when explicitly requested).
3. **Ladder preference:** Prefer algorithmic/query/data-shape fixes, native/stdlib APIs, and configuration tuning before introducing new libraries, caches, or distributed complexity.

## 4. Hypothesis-driven optimization plan & execution

For each selected chokepoint, record an entry in the **Experiment Ledger** before editing:
- **ID & Target**: `PERF-01`, exact file/query/route
- **Chokepoint Evidence**: baseline metric + profiler proof
- **Hypothesis & Change**: minimal diff and why it removes the bottleneck
- **Expected Delta**: realistic directional/quantitative target
- **Trade-offs & Risks**: memory vs. CPU, cache staleness/invalidation contract, readability, compatibility
- **Rollback**: exact revert path

**Execution rules:**
1. Apply **one logical lever at a time** so every gain or regression stays cleanly attributable.
2. **Safety Floor (Never Violate):** Never remove or weaken auth/RLS checks, trust-boundary input validation, error handling, idempotency, or data-integrity constraints to buy speed.
3. **Architecture Escalation:** If the top chokepoint requires a breaking schema change, new infrastructure, or multi-service refactor, hand off to [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md) before implementing.
4. **Bug/Leak Escalation:** If profiling reveals a memory leak, deadlock, race condition, or infinite re-render bug rather than normal load cost, hand off to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md).

## 5. Verify, prove gains and check regressions

1. **Re-run the exact baseline harness** under matching build mode, dataset, warmup, and iteration count on the integrated revision.
2. **Run correctness & hygiene checks**: project lint, typecheck, unit/integration tests, and any affected behavioral contracts.
3. **Independent verification (connected mode):** Pass raw before/after receipts and the integrated diff to [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md) in **code** mode to confirm no subtle regressions or weakened boundaries.
4. **Revert losers:** If an optimization yields negligible (< noise floor) or negative gain, revert it and record the rejected hypothesis so future passes don't repeat it.

Report results in a compact **Before vs. After** ledger:

| ID | Target | Metric | Baseline | After | Delta | Verification Command |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PERF-01` | `<path / query>` | `<metric>` | `<val>` | `<val>` | `<% / abs>` | `<exact command>` |

## 6. Guardrails and regression prevention

Lock in durable wins without adding bloat:
- Add or tighten measurable budgets where the repo supports them (bundle-size check, Lighthouse/Web Vitals budget, query-plan regression test, or benchmark script).
- Document non-obvious invariants (e.g., composite index ordering, cache invalidation triggers, memoization boundaries) concisely near the code.
- List remaining ranked chokepoints and unverified limits (e.g., production traffic shape, low-end device testing) for the next pass.

## Stop

Stop and ask before schema changes, new infrastructure, a new dependency, spend, or any push or deploy. Done when the target metric is re-measured on the same workload, tests pass (targeted to the changed code; never suites that hit live services), and losing changes are reverted.

## Role and handoffs

**Performance engineer.** Own baseline capture, profiling, chokepoint ranking, targeted optimization, and before/after proof. Route version/strategy questions to [ultimate-research-workflow](../ultimate-research-workflow/SKILL.md), structural migrations to [ultimate-planning-workflow](../ultimate-planning-workflow/SKILL.md), leaks/deadlocks/bugs to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md), load/concurrency suites to [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md), and independent integrated review to [ultimate-review-workflow](../ultimate-review-workflow/SKILL.md). Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Given a slow endpoint or screen with a suspected bottleneck, capture a repeatable production-mode baseline, profile to disprove a false hunch and expose the real chokepoint, apply one minimal fix grounded in version-accurate best practices, verify statistically repeatable improvement with zero test/type/lint regressions, and revert any secondary tweak that fails to beat noise.
