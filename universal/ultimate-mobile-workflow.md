---
name: ultimate-mobile-workflow
description: End-to-end mobile engineering workflow for Expo, React Native, Android, and iOS covering offline-first sync, EAS builds and OTA updates, native permissions, deep linking, push notifications, and store release gates. Triggers on "mobile workflow", "expo release", "offline sync", "eas build", "mobile app", or "/ultimate-mobile-workflow".
argument-hint: "[screen | offline-sync | eas-build | ota | release]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve established authorization and platform store policies.

# Mobile engineering workflow

Build resilient, offline-capable, 60fps mobile apps with reproducible native builds, safe OTA updates, and zero-surprise store releases.

## 1. Lock SDK & native baseline

Before touching mobile code:
1. Read exact `expo`, `react-native`, and native dependency versions from `package.json` and `app.json`/`app.config.*`.
2. Verify whether Continuous Native Generation (CNG) is used (no manual edits to generated `ios/`/`android/` folders; configure via config plugins).
3. Use `npx expo install <pkg>` (or `bunx`) so native module versions match the installed SDK; run `npx expo-doctor` to catch mismatches early.

## 2. Offline-first & field reliability

For field/mobile apps operating on spotty networks:
- Persist critical state locally (SQLite / MMKV / AsyncStorage) with schema versioning.
- Queue mutations offline with idempotency keys, exponential backoff retries, conflict resolution rules (last-write-wins vs. server-merge), and clear UI sync-status indicators.
- Never block app startup on a network request; render cached state immediately and hydrate in the background.

## 3. Navigation, permissions & device UX

- Use Expo Router (`src/app/`) with typed routes and verified deep-link schemes (`intentFilters` / `associatedDomains`).
- Request native permissions (camera, location, notifications, background GPS) just-in-time with clear rationale and graceful fallback when denied.
- Respect safe areas, keyboard avoidance, touch targets (`>= 44x44pt`), and accessibility labels.

## 4. Performance & battery hygiene

- Virtualize lists (`FlashList` / tuned `FlatList`), keep animations on the UI thread (`react-native-reanimated`), use `expo-image` for caching/downscaling, and clean up GPS/Bluetooth/socket listeners on unmount.
- For deep frame-drop or TTI tuning, hand off to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md).

## 5. EAS builds, OTA updates & release gates

- **Development builds** (`eas build --profile development`): required whenever native code/plugins change.
- **OTA updates** (`eas update`): JS/asset-only changes matching the active `runtimeVersion`; never ship native-API-dependent JS to an older binary.
- **Pre-release gate**: run `npx tsc --noEmit`, `npx expo lint`, `npx expo-doctor`, verify production env vars/secrets, test on a real device (cold start, offline toggle, background/foreground resume), then promote via `eas build --profile production` and `eas submit`.

## Role and handoffs

**Mobile engineer.** Own Expo/RN/native architecture, offline sync, and EAS release hygiene. Route profiling to [ultimate-performance-booster-workflow](../ultimate-performance-booster-workflow/SKILL.md), backend contracts to [ultimate-api-workflow](../ultimate-api-workflow/SKILL.md), and crashes to [ultimate-debugging-workflow](../ultimate-debugging-workflow/SKILL.md).

## Representative acceptance case

Add an offline-capable field form: persist drafts locally, queue submissions with idempotency keys while airplane mode is on, verify automatic sync on reconnect without duplicates, and pass `tsc --noEmit`, `expo lint`, and `expo-doctor`.
