---
name: ultimate-cost-optimization-workflow
description: Audit and reduce cloud, database, bandwidth/egress, serverless, CI, and LLM API costs using FinOps Foundation principles (Inform, Optimize, Operate), unit-economics attribution, and SLO-preserving guardrails. Triggers on "cost optimization", "finops", "reduce bill", "cut egress", "token cost", or "/ultimate-cost-optimization-workflow".
argument-hint: "[vercel | supabase | cloud | llm | egress | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Never degrade security controls, auth/RLS, data durability, or user-facing SLOs to save money.

# Cost optimization (FinOps) workflow

Measure real spend drivers first, apply high-leverage architectural/config levers one at a time, and prove both cost reduction and zero SLO regression.

## Choose the depth

- **Targeted leak fix** (egress spike, runaway serverless invocations, bloated LLM token bill): isolate the top offending route/query/prompt, apply the minimal fix, and verify projected unit-cost drop with zero regression.
- **Full FinOps audit** (monthly cloud/SaaS bill review): follow **Inform -> Optimize -> Operate** across compute, egress, database, LLM/AI, and CI, and install automated spend/usage guardrails.

## 1. Inform — baseline spend & unit economics

Never optimize blind; capture actual billing/usage receipts first:
1. Break down monthly spend by category: **Compute/Serverless**, **Egress/Bandwidth**, **Database/Storage**, **LLM/AI Tokens**, **Third-Party APIs**, and **CI/Build**.
2. Compute **unit economics** so growth isn't confused with waste:
   - `$/1k API requests`, `$/MAU`, `$/GB egress`, `$/1k LLM runs`, `$/CI merge`.
3. Apply Pareto 80/20: rank the top 2–3 line items driving `>= 70%` of total spend and ignore pennies.

## 2. Optimize — high-leverage cost levers by layer

| Layer | Common Spend Leaks | Concrete High-Leverage Fix |
|---|---|---|
| **Serverless / Edge (Vercel / Lambda)** | Short-interval client polling, uncached dynamic SSR, oversized memory/timeout, redundant middleware on static assets | Add CDN/ISR/`Cache-Control: s-maxage, stale-while-revalidate`, replace polling with SSE/webhooks, exclude static paths from middleware matcher, right-size memory |
| **Egress / Bandwidth** | Uncompressed JSON, `SELECT *` over-fetching, unoptimized PNG/JPEG uploads, hot-linked blobs, missing `ETag`/304 | Enforce `br`/`gzip`, project exact columns, serve AVIF/WebP via CDN with immutable `Cache-Control`, move large files to object storage + CDN |
| **Database (Supabase / Postgres)** | Full-table `Seq Scan` burning CPU/IOPS, unpruned audit/telemetry tables, idle oversized compute, unpooled connections | Fix top queries via `pg_stat_statements` + indexes, partition/TTL old logs, use PgBouncer/Supavisor pooling, right-size compute tier |
| **LLM / AI APIs** | Frontier model used for classification/routing/extraction, uncached repeated system prompts, unbounded chat history, retry storms | Tiered model routing (small/fast model for simple tasks), enable prompt caching, compact/summarize context, use Batch API for async jobs, cap `max_tokens` and retry budgets |
| **CI / Build** | Full monorepo rebuilds on every push, uncached `node_modules`/Docker/Gradle layers, parallel duplicate PR runs | Enable remote build cache (Turbo/Nx/EAS), scope CI to affected packages, enable `concurrency: cancel-in-progress: true` |

## 3. Apply & verify (SLO-preservation gate)

For each optimization lever:
1. Record **Baseline Cost/Usage -> Change -> Projected Savings -> Rollback**.
2. Apply one lever at a time and verify:
   - Lint, typecheck, and targeted tests for the changed code pass.
   - Latency (`p95`), error rate, and cache-invalidation correctness stay within SLO.
   - **Safety floor**: never disable auth/RLS, rate limiting, backups, or input validation to trim compute.

## 4. Operate — automated spend guardrails

Prevent regressions from creeping back next month:
- Configure billing anomaly & budget alerts at **50% / 80% / 100%** of monthly forecast.
- Enforce hard runtime caps: API rate limits, LLM per-user/per-request token & step budgets, DB statement timeouts, and log/storage retention TTLs.

## Role and handoffs

**FinOps engineer.** Own spend attribution, waste elimination, and budget guardrails. Hand off deep query/runtime profiling to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md), cache invalidation design to [ultimate-caching-workflow](../ultimate-caching-workflow/SKILL.md), and budget/anomaly alerting to [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md).

## Representative acceptance case

Audit a spiking Supabase + Vercel bill: attribute 78% of egress to an uncached 5-second polling endpoint returning `SELECT *`, switch to projected fields + `ETag`/304 + `stale-while-revalidate`, verify zero functional/latency regression, and confirm projected egress drops > 75%.
