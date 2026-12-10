# Performance Best-Practices Playbook

Concrete, high-leverage patterns across APIs, JSON/serialization, databases, caching, backend runtimes, web, mobile, and build/CI. Apply only after profiling confirms the corresponding chokepoint.

## 1. APIs, Network & Payloads

- **Kill request waterfalls**: Combine dependent round-trips, parallelize independent upstream calls with `Promise.all` / `Promise.allSettled`, and use DataLoader/batching to collapse N+1 API calls.
- **Trim & project responses**: Return only fields the client actually renders (explicit field selection / sparse fieldsets); never dump full ORM/DB rows over the wire.
- **Conditional requests & 304s**: Send `ETag` / `Last-Modified` on read-heavy endpoints so unchanged clients get `304 Not Modified` with zero body transfer.
- **Compression & transport**: Serve `br` (Brotli) or `zstd` for text/JSON responses (`gzip` fallback), keep HTTP/2 or HTTP/3 enabled, and reuse outbound HTTP keep-alive connections/pools (never open fresh TLS handshakes per request).
- **Pagination & streaming**: Replace deep `OFFSET` with cursor/keyset pagination; stream large exports/lists (NDJSON, SSE, chunked responses) instead of buffering megabytes in RAM before sending byte 1.
- **Latency placement**: Move read-only auth/routing/cache-hit paths to the edge when data is co-located; keep DB-heavy endpoints in the same region as the database to avoid cross-region RTT amplification.

## 2. JSON & Serialization

- **Avoid hot-loop `JSON.parse` / `JSON.stringify`**: Parse once at the boundary, pass typed objects internally, and never use `JSON.parse(JSON.stringify(x))` for deep cloning.
- **Prune before serializing**: Strip unused/large fields (blobs, audit logs, nested relations) at the query layer before the serializer ever touches them.
- **Large payload handling**: Stream-parse/stream-stringify multi-megabyte JSON instead of blocking the event loop; paginate or chunk responses >100KB on mobile/web paths.
- **Fast serializers & binary wire formats**: When flamegraphs prove JSON serialization is a top CPU cost, use schema-compiled serializers (e.g., `fast-json-stringify`) for HTTP JSON, or binary formats (Protobuf / MsgPack) for high-frequency internal/IoT/telemetry pipes.
- **Avoid redundant validation/coercion**: Validate once at the trust boundary; skip re-running heavy runtime schema validators inside inner loops.

## 3. Database & Storage (Postgres / Supabase / SQL)

- **Always prove with `EXPLAIN (ANALYZE, BUFFERS)`**: Hunt for `Seq Scan` on large tables, high `Rows Removed by Filter`, nested-loop blowups, disk sorts (`Sort Method: external merge`), and low `shared hit` ratios.
- **Index discipline**:
  - **Composite indexes**: Equality (`=`) columns first, then range (`>`, `<`, `BETWEEN`) or `ORDER BY` columns.
  - **Partial indexes**: Add `WHERE` predicates (e.g., `WHERE deleted_at IS NULL` or `WHERE status = 'active'`) to keep indexes tiny and hot in RAM.
  - **Covering indexes (`INCLUDE`)**: Enable Index-Only Scans on high-QPS lookups so Postgres skips heap fetches.
  - **Specialized indexes**: `GIN` for `jsonb`/arrays/full-text, `BRIN` for huge append-only time-series tables.
  - **Foreign keys**: Index FK columns used in joins and `ON DELETE CASCADE`.
  - **Zero-downtime creation**: Use `CREATE INDEX CONCURRENTLY` on live production tables.
- **Query & write hygiene**:
  - Never `SELECT *` on hot paths; fetch exact columns.
  - Replace deep `OFFSET` with keyset pagination (`WHERE (created_at, id) < ($1, $2)`).
  - Never wrap indexed columns in functions inside `WHERE` (e.g., `LOWER(email) = ...`) unless an expression index matches it.
  - Batch bulk writes (`INSERT ... VALUES (...), (...)`, `UNNEST`, or `COPY`) instead of per-row loops; keep transactions short to avoid lock contention.
- **Supabase RLS performance**: Wrap `auth.uid()` / `auth.jwt()` in an `initPlan` subselect — `(select auth.uid()) = user_id` — so Postgres evaluates it once per statement instead of once per row, and index every column referenced in RLS predicates.
- **Pooling & scaling**: Use connection pooling (PgBouncer / Supavisor in transaction mode for serverless), prepared statements where supported, and materialized views / read replicas for heavy analytics.

## 4. Caching Architecture

- **Explicit cache contract**: Every cache entry must define **key shape, TTL, invalidation trigger, and acceptable staleness**. Never add caching without an invalidation story.
- **Layer from cheapest to most expensive**:
  1. **Browser / CDN**: `Cache-Control: public, s-maxage=..., stale-while-revalidate=...` + `ETag`.
  2. **Edge / Runtime cache**: Per-region KV / Vercel Runtime Cache with tag-based invalidation (`revalidateTag`).
  3. **Distributed cache (Redis / Upstash)**: Shared hot reads, session/rate-limit state, precomputed aggregates.
  4. **In-process LRU**: Tiny, bounded, read-heavy immutable/config data (watch memory ceiling and multi-instance staleness).
- **Stampede & expiry protection**: Coalesce concurrent cache-miss fetches (single-flight / promise deduping) and add **TTL jitter** (±10–20%) so hot keys don't expire simultaneously and thundering-herd the DB.
- **Negative caching**: Cache empty/404 results briefly when bots or repeated lookups hammer non-existent IDs.

## 5. Backend Runtime, Concurrency & Memory

- **Bounded concurrency**: Replace unbounded `Promise.all(items.map(...))` on large arrays with a concurrency limiter (e.g., 5–20 in-flight) so you don't exhaust DB pools, sockets, or RAM.
- **Protect the event loop**: Offload CPU-heavy work (image/PDF/video processing, heavy crypto, large CSV/JSON transforms) to worker threads, background queues, or dedicated services.
- **Memory & GC hygiene**: Avoid allocating throwaway objects/closures inside tight loops, stream buffers instead of concatenating giant strings, and verify zero listener/timer/cache leaks with heap snapshots.

## 6. Web / React / Next.js

- **Kill waterfalls**: Parallelize independent fetches with `Promise.all`; in Next.js App Router, fetch in parallel Server Components and wrap slow sections in `<Suspense>` so fast shells stream immediately.
- **Cut JS bundle weight**: Remove barrel-file re-exports (`index.ts`), lazy-load heavy below-the-fold or modal components (`next/dynamic` / `React.lazy`), and replace heavy utility libs with native ES2024/Web APIs.
- **Stop re-render storms**: Colocate state close to consumers, split high-churn context from static context, and memoize (`React.memo`, `useMemo`, `useCallback`) only when React Profiler proves expensive re-renders.
- **Core Web Vitals**:
  - **LCP**: Preload/prioritize hero image (`priority` / `fetchPriority="high"`), serve AVIF/WebP at exact dimensions, remove render-blocking CSS/scripts.
  - **INP**: Break up main-thread long tasks (>50ms), wrap non-urgent updates in `startTransition`, debounce/throttle high-frequency inputs.
  - **CLS**: Reserve explicit `width`/`height` or `aspect-ratio`; self-host fonts with `next/font` or `font-display: swap`.
- **Compositor-only motion**: Animate `transform` and `opacity` only; never animate layout properties (`top`, `left`, `width`, `height`, `margin`).

## 7. Mobile (React Native / Expo / Android)

- **Virtualize lists properly**: Use `FlashList` (or tuned `FlatList` with `keyExtractor`, memoized row components, and stable props); avoid anonymous closures/objects inside `renderItem`.
- **Protect JS & UI threads**: Run gestures and animations on the UI thread via `react-native-reanimated` worklets; defer heavy post-navigation work until transitions settle.
- **Images & memory**: Use `expo-image` with disk/memory caching and downscaled dimensions; clean up listeners, timers, and subscriptions on unmount.
- **Faster startup (TTI)**: Keep Hermes enabled, lazy-require heavy non-initial screens/SDKs, and avoid synchronous storage/disk reads on the root render path.

## 8. Build & CI

- Enable persistent build/task caching (Turbo/Nx/Bun/Gradle/EAS cache), parallelize independent lint/typecheck/test jobs, and scope CI checks to affected packages in monorepos.

## 9. Profiling CLI Cheat-Sheet

| Layer | Command | What It Exposes |
|---|---|---|
| **Node / API CPU** | `node --cpu-prof app.js` | V8 `.cpuprofile` flamegraph of hot functions |
| **HTTP Load** | `npx autocannon -c 20 -d 15 http://localhost:3000/api/hot` | Requests/sec, p50/p95/p99 latency, throughput |
| **Web Vitals** | `npx lighthouse http://localhost:3000 --output=json --only-categories=performance` | LCP, INP/TBT, CLS, render-blocking assets |
| **Next.js Bundle** | `ANALYZE=true npm run build` (with `@next/bundle-analyzer`) | Oversized chunks, duplicate deps, barrel leaks |
| **Postgres Query** | `EXPLAIN (ANALYZE, BUFFERS) <query>;` | `Seq Scan`, buffer misses, sort spills, row estimates |
| **Postgres Top Slow** | `SELECT query, calls, mean_exec_time, total_exec_time FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 15;` | Highest total-time queries across workload |
| **Android Frame Jank** | `adb shell dumpsys gfxinfo <pkg> framestats` | Dropped frames, 90th/95th/99th frame render times |
| **RN Bundle** | `npx react-native-bundle-visualizer` | Heavy JS modules inflating mobile startup TTI |

## 10. Drop-In Guardrail Templates

- **Lighthouse CI (`lighthouserc.json`)**:
  ```json
  { "ci": { "assert": { "assertions": { "largest-contentful-paint": ["error", { "maxNumericValue": 2500 }], "cumulative-layout-shift": ["error", { "maxNumericValue": 0.1 }] } } } }
  ```
- **Bundle Budget (`package.json` with `size-limit`)**:
  ```json
  "size-limit": [{ "path": "dist/index.js", "limit": "150 kB" }]
  ```
- **Postgres Slow-Query Logging**:
  ```sql
  ALTER DATABASE app SET log_min_duration_statement = '200ms';
  ```
- **Repeatable Bench Gate**:
  ```bash
  python resources/perf_ledger.py bench --cmd "<cmd>" --warmup 3 --runs 10 --out after.json
  python resources/perf_ledger.py compare --before baseline.json --after after.json --min-gain-pct 5.0
  ```
