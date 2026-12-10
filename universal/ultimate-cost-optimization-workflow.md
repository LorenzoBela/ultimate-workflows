---
name: ultimate-cost-optimization-workflow
description: Audit and reduce cloud, database, bandwidth/egress, serverless, and LLM API costs without degrading reliability, security, or user-facing latency. Triggers on "cost optimization", "finops", "reduce bill", "cut egress", "token cost", or "/ultimate-cost-optimization-workflow".
argument-hint: "[vercel | supabase | cloud | llm | egress | audit]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve reliability, security controls, and user-facing SLOs.

# Cost optimization (FinOps) workflow

Measure real spend drivers first, eliminate waste with high-leverage levers, and verify both cost reduction and zero SLO regression.

## 1. Baseline spend & unit economics

Capture actual billing/usage data before optimizing:
- Break down monthly spend by **compute/invocations**, **egress/bandwidth**, **database/storage**, **third-party APIs**, and **LLM tokens**.
- Identify unit cost (e.g., cost per 1k requests, per active user, per 1k agent runs) and rank the top 2–3 line items driving >= 70% of the bill.

## 2. High-leverage cost levers by layer

| Layer | Common Waste | Concrete Fix |
|---|---|---|
| **Serverless / Edge** | Polling loops, uncached dynamic SSR, oversized memory/duration, cold-start loops | Add CDN/ISR/`Cache-Control` caching, replace polling with webhooks/SSE, right-size function memory & timeouts |
| **Egress / Bandwidth** | Uncompressed JSON, `SELECT *` over-fetching, unoptimized images, hot-linked blobs | Enable `br`/`gzip`, project exact fields, serve WebP/AVIF via CDN with long `Cache-Control`, move static assets to object storage + CDN |
| **Database (Supabase / Postgres)** | Idle oversized instances, unindexed full-table scans burning CPU/IOPS, bloated logs/audit tables | Fix top slow queries (`pg_stat_statements`), archive/TTL old log tables, use connection pooling, right-size compute tier |
| **LLM / AI APIs** | Frontier model used for trivial routing/extraction, uncached repeated system prompts, bloated context | Route simple tasks to fast/cheap models, enable prompt caching, trim/summarize context, cap max output tokens & retry budgets |
| **CI / Build** | Full rebuilds on every commit, uncached `node_modules`/Docker layers, redundant matrix jobs | Enable remote build cache, scope CI to affected packages, cancel superseded PR runs |

## 3. Apply & verify (cost + latency guard)

1. Apply one cost lever at a time with an explicit **Before vs. After** estimate and rollback plan.
2. Verify latency, error rates, and tests stay within SLO — never trade away correctness or auth/rate-limit safety for savings.
3. Add hard spend/usage guardrails (billing alerts, rate limits, LLM token/step budgets, storage retention TTLs).

## Role and handoffs

**FinOps engineer.** Own spend attribution, waste elimination, and budget guardrails. Hand off query/runtime tuning to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md), caching design to [ultimate-caching-workflow](../ultimate-caching-workflow/SKILL.md), and alerting to [ultimate-observability-workflow](../ultimate-observability-workflow/SKILL.md).

## Representative acceptance case

Audit a spiking Supabase + Vercel bill: attribute 80% of egress to an uncached polling endpoint returning full rows, switch to projected fields + `stale-while-revalidate` caching, prove zero functional regression, and verify projected egress drops > 70%.
