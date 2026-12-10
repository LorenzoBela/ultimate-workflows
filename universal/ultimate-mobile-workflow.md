---
name: ultimate-mobile-workflow
description: "Build or change mobile app features: SDK compatibility, offline sync, permissions, deep links, performance and release checks. Use only in a repo with an Expo, React Native, Android or iOS project."
argument-hint: "[screen | offline-sync | eas-build | ota | release]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization, user privacy, and Apple App Store / Google Play policies.

# Mobile engineering workflow

**Stop first if there is no Expo/React Native (or native Android/iOS) project in the repo.** Look for `app.json` / `app.config.*`, `package.json` with `react-native` or `expo`, `android/`, `ios/`, `build.gradle` or `*.xcodeproj`. If none exists, say so and do not continue.

Build resilient, offline-capable, 60/120fps mobile applications with reproducible native builds, safe OTA updates, and zero-surprise store releases.

## Choose the depth

- **Feature / screen pass**: verify SDK compatibility, build with Expo Router + safe-area/keyboard/a11y hygiene, test offline/slow-network states, and pass `tsc --noEmit` + `expo lint` + `expo-doctor`.
- **Full release / native change**: audit CNG config plugins, offline sync durability, native permissions & store privacy disclosures, EAS build profiles, `runtimeVersion` OTA compatibility, and real-device smoke tests before store submission.

## 1. Lock SDK, CNG & dependency baseline

Before writing any Expo or React Native code:
1. Read exact `expo`, `react-native`, and native module versions from `package.json` and `app.json` / `app.config.*`.
2. **Never trust stale training data for SDK APIs**: get docs through context7 for the installed version: call `resolve-library-id` for the library (e.g. `expo`, `react-native`), then `get-library-docs` with the resolved ID and the topic. Match the docs to the version read in step 1; fall back to the official docs for that version if context7 lacks it.
3. **Continuous Native Generation (CNG)**: If `ios/` and `android/` are generated (not committed), never edit them by hand — configure all native behavior via `app.json` / `app.config.*` and config plugins.
4. **Package installation rule**: Always use `npx expo install <pkg>` (or `bunx expo install`) instead of bare `npm`/`bun add` so native versions match the SDK. Run `npx expo-doctor` before and after dependency changes.

## 2. Offline-first & field reliability architecture

For mobile/field apps operating on intermittent or zero connectivity:

| Concern | Industry-Standard Pattern | Concrete Rule |
|---|---|---|
| **Local persistence** | `expo-sqlite` (structured relational data) or MMKV (fast sync KV) | Version local schemas with forward migrations; never block first paint on network calls |
| **Mutation queue (Outbox)** | Durable local queue table (`id`, `idempotency_key`, `payload`, `attempts`, `next_retry_at`, `status`) | Generate client UUID `idempotency_key` before enqueueing; server must deduplicate on it |
| **Retry & backoff** | Exponential backoff with jitter (`min(base * 2^n, cap) + rand`) | Pause retries when offline (`NetInfo`); resume automatically on reconnect & foreground |
| **Conflict resolution** | Explicit per-entity policy (server-wins, client-wins, field-merge, or `updated_at`/version check) | Surface unresolved conflicts clearly in UI; never silently drop field-captured user data |
| **Media / photo uploads** | Compress/resize locally first (`expo-image-manipulator`), upload via resumable/signed URL | Persist local file URI until server confirms upload; clean up temp files after sync |

## 3. Navigation, deep links, permissions & mobile UX

- **Routing**: Use Expo Router (`src/app/`) with typed routes; keep non-route code (`components/`, `hooks/`, `lib/`) outside `src/app/`.
- **Deep linking**: Configure Universal Links (`associatedDomains`) and Android App Links (`intentFilters` with `autoVerify: true`), and test cold-start + warm-start link handling.
- **Permissions**: Request camera, location (foreground vs. background), Bluetooth, and notifications **just-in-time** with a clear in-app rationale first. Handle `denied` and `blocked` states gracefully with a direct link to OS Settings (`Linking.openSettings()`).
- **Mobile UX floor**: Respect `SafeAreaView`/insets, `KeyboardAvoidingView`, minimum `44x44pt` / `48x48dp` touch targets, `accessibilityLabel`/`accessibilityRole`, and reduced-motion preferences.

## 4. Performance, memory & battery hygiene

- **Lists**: Use `FlashList` (or tuned `FlatList` with `keyExtractor` and memoized rows); zero inline anonymous render closures.
- **60/120fps animations & gestures**: Run on the UI thread via `react-native-reanimated` worklets and `react-native-gesture-handler`; never drive animations from JS `setState`.
- **Images & memory**: Use `expo-image` with disk/memory caching and downscaled dimensions; unsubscribe GPS, WebSocket, and native event listeners on unmount/background to prevent battery drain and leaks.
- For deep profiling (Hermes TTI, `dumpsys gfxinfo`, bundle visualizer), hand off to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md).

## 5. EAS builds, OTA updates & store release gates

- **Build profiles (`eas.json`)**:
  - `development`: dev client with native debugging (required whenever native code/plugins change).
  - `preview`: internal distribution (APK / TestFlight) matching production env shape.
  - `production`: signed AAB / IPA with `autoIncrement` build numbers and production secrets.
- **Safe OTA (`eas update`)**:
  - Lock `runtimeVersion` using `{ "policy": "appVersion" }` or `"fingerprint"` so JS bundles never load on an incompatible native binary.
  - Only ship JS/asset changes via OTA; any native plugin, permission, or SDK bump requires a new store binary build.
- **Pre-release gate (all mandatory)**:
  1. `npx tsc --noEmit` (zero type errors)
  2. `npx expo lint` (zero lint errors)
  3. `npx expo-doctor` (zero config/version conflicts)
  4. Real-device smoke test: cold start, airplane-mode toggle, offline queue sync, background/foreground resume, permission denial path.

## Stop

Stop and ask before a store submission, `eas update` publish, production build, signing or credential change, or any push or deploy. Done when the depth-appropriate checks pass, device checks are run or listed as unrun, and OTA versus binary impact is stated. Run targeted tests for the changed code only; never suites that hit live backends.

## Role and handoffs

**Mobile engineer.** Own Expo/RN/native architecture, offline sync, and EAS release hygiene. Route frame/TTI profiling to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md), backend API contracts to [ultimate-api-workflow](../ultimate-api-workflow/SKILL.md), native crashes to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md), and store/security audits to [ultimate-security-workflow](../ultimate-security-workflow/SKILL.md).

## Representative acceptance case

Implement an offline-capable field capture screen: save drafts to local SQLite, enqueue submissions with UUID idempotency keys while offline, verify automatic deduplicated sync on reconnect, confirm `FlashList` scrolls without jank, and pass `tsc --noEmit`, `expo lint`, and `expo-doctor`.
