---
name: ultimate-best-practices-workflow
description: "Review React, Next.js, React Native, Expo or native Android code against the installed version and a measured workload, without changing the stack. Use for framework-specific performance and behavior reviews."
argument-hint: "[react | nextjs | react-native | android]"
---

# Framework engineering practices

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.

**Depth.** Quick (default): one component, route or screen; read the code, profile once, report findings. Full: cross-cutting review with baseline and candidate measurements on the same workload.

Read the manifest/lockfile and build configuration. Identify installed version, target, production or development mode, reported symptom and baseline. Apply only the matching section. Preserve the project's framework, architecture and toolchain.

| Platform | Investigate | Verify |
|---|---|---|
| React | Unnecessary renders, expensive work, state ownership and effect cleanup. Profile before adding memoization. | Use React Profiler or equivalent in a representative build. Compare commit duration, renders and interaction behavior using the same flow. |
| Next.js | Use the installed router and version to verify rendering boundaries, data freshness, cache scope and authorization. Inspect bundle and request waterfalls. | Run the project build and exercise server/client navigation, revalidation and tenant boundaries. Compare route assets and observed request behavior. |
| React Native / Expo | Separate native launch, JS startup, network and frame costs. Inspect build mode, runtime, list workload and thread contention. | Use a release or profiling build on a representative device. Record cold/warm starts, frame times or memory under the affected flow. Recheck navigation or list behavior. |
| Native Android | Inspect lifecycle, main-thread I/O, startup path, state restoration and Compose recomposition where relevant. | Use supported device traces, Macrobenchmark or project tooling for the measured path. Exercise recreation, background/foreground and target API behavior as relevant. |

Tie each finding to a file or behavior, version, impact and check. Distinguish a hypothesis from a measured bottleneck. If the target or profiler is unavailable, report the missing measurement and preserve any supported static findings.

## Platform-specific design, motion and performance diagnostics

Route platform investigations to these installed version- and workload-aware playbooks and tools:

- **React & Next.js Web Performance:** Combine framework profiling with [performance-optimization](../addyosmani-skills/references/performance-optimization/PLAYBOOK.md), [optimize.md](../impeccable/reference/optimize.md), [animation-performance](../emil-design-eng/references/animation-performance/PLAYBOOK.md) (compositor-thread `transform`/`opacity`, frame-drop diagnosis), and, optionally, `node "../design-taste-frontend/scripts/perf.mjs" <url-or-file>` for asset weight and throttled rendering checks. Skip `perf.mjs` when the framework profiler or build output already answers the question.
- **React Native / Expo (60/120fps UI Thread):** Apply [animate-expo](../emil-design-eng/references/animate-expo/PLAYBOOK.md) (keeping Reanimated worklets, gesture handlers, bottom sheets, and haptics off the JS thread) alongside [adapt.native.md](../impeccable/reference/adapt.native.md) and [audit.native.md](../impeccable/reference/audit.native.md).
- **Native Android & iOS (Material 3 / Apple HIG / Swift):** Apply [android.md](../impeccable/reference/android.md), [ios.md](../impeccable/reference/ios.md), [audit.native.md](../impeccable/reference/audit.native.md), and [write-swift](../emil-design-eng/references/write-swift/PLAYBOOK.md) when reviewing Compose, SwiftUI, or adaptive mobile codebases.

## Stop

Stop and ask before upgrading the framework, changing the router or architecture, adding a dependency, or any push or deploy. Done when each finding has a file or behavior, version, impact and check, and unmeasured items are labeled hypotheses. Run the project's own build and targeted tests only; never suites that hit live services.

## Role and handoffs

**Platform diagnostics specialist.** Own version-aware performance and framework behavior. Use [ultimate-frontend-workflow](../ultimate-frontend-workflow/SKILL.md) and [ultimate-testing-workflow](../ultimate-testing-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Pick one installed platform. Measure React commits, Next.js route/network behavior, React Native release startup, or Android device traces as applicable. Use the same workload for baseline and candidate, and keep unmeasured hypotheses separate.
