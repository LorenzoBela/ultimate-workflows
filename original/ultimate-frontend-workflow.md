---
name: ultimate-frontend-workflow
description: >
  Unified master workflow for building premium, production-grade frontend interfaces.
  Synthesizes brand alignment, token systems, copywriting, local assets, utility-first
  styling, fluid motion, and strict UX/accessibility quality checks.
  Triggers on "ultimate frontend workflow", "/ultimate-frontend-workflow", or when
  coordinating high-fidelity UI/UX projects.
argument-hint: "[page | component | dashboard]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# Ultimate Frontend Workflow

## Inputs and design direction

Identify the actual framework/version, routes/components, users, task, brand, reference assets, content, data sources, devices and accessibility requirements. Preserve the project's design system and useful assets. A button fix does not require rebranding or a new animation dependency. Discover available skills/tools; missing image/browser tools must not cause fabricated output or verification.

Define success in user terms: primary action, information hierarchy, readable copy, realistic content and supported states. Do not invent testimonials, customer metrics or product capabilities. Ask only for missing decisions that materially block work; document reversible assumptions and proceed within scope.

## Design system and implementation

1. Choose visual direction appropriate to product and brand: intentional typography, spacing, layout rhythm and meaningful imagery. Familiar grids, system fonts, standard components and user palette are valid. Avoid novelty for its own sake.
2. Prefer existing tokens. For a new system, separate primitive values, semantic intent and component overrides where useful. Theme colors, spacing, type, radii and focus consistently; avoid unnecessary token layers for isolated details.
3. Use approved assets or generate requested imagery with an available tool. Preserve SVG/vector assets where suitable; bitmap generation is not mandatory. Store assets locally when permitted, record source/license, optimize sizes and include meaningful alt text; decorative images use empty alt.
4. Write concrete copy/action labels. Keep implementation details out of user flows unless useful to a decision. Provide honest empty/error feedback and recovery; skeletons reflect real loading, not artificial delay.
5. Match architecture to stack. Apply composition for meaningful variants/context; retain semantic links/buttons. Reuse accessible primitives rather than rebuilding complex keyboard behavior without reason.

## Rendering and state boundaries

In Next.js App Router, keep appropriate data/secret-bearing work in server components. Client boundaries belong where state, browser APIs, context or interactive libraries require them; providers/containers can validly be client components. Keep server-only modules out of client bundles. Do not force RSC into SPAs, static sites or native apps.

Fetch independent data in parallel; co-locate loading/error boundaries with meaningful sections. Avoid effect-driven derived state. Use the existing query library for client caching/mutations. Server actions/handlers require authentication, authorization, input validation and framework-appropriate CSRF protections; TypeScript is not runtime validation.

Optimistic updates need rollback, conflict handling and accessible feedback. Distinguish stale data, empty data, permission denial, timeout and offline states. Cancel stale requests and clean up subscriptions/observers. Do not mask server failure with fake local success.

## Layout, media and motion

Design mobile-first; test widths selected from actual layout stress points, narrow screens, long localized text and zoom. Container queries can help reusable components. Respect safe areas and platform touch targets; do not copy pt/dp directly into unrelated web requirements.

Reserve media space with dimensions/aspect ratio. Use responsive assets, font subsets and fallback metrics. Font swapping alone does not guarantee zero CLS. Prioritize actual LCP media using the installed framework API; do not preload every image.

Prefer transform/opacity for inexpensive motion. Filter/clip-path are not automatically GPU-only; inspect cost on target hardware. Use CSS for simple interactions and a suitable library when needed. Respect reduced motion, keep essential content visible and clean up observers/timelines. Measured layout animation is valid where benefit justifies cost.

Code-split heavy components where useful; disable SSR only for genuinely browser-only behavior in supported boundaries. Blanket `ssr:false` can delay content and is not a performance rule.

## Accessibility and performance evidence

Use the requested accessibility level, normally WCAG 2.2 AA for web work. Verify keyboard operation, logical focus, visible focus, headings/landmarks, names/labels, validation feedback, announcements where needed, contrast, target size and reduced motion. Modal focus containment is intentional; inescapable keyboard traps are defects. Automated scans do not replace manual checks.

Use one documented performance budget appropriate to product/baseline. Current Core Web Vitals are LCP, INP and CLS; FID is retired. Typical good field thresholds are LCP <=2.5s, INP <=200ms and CLS <=0.1 at p75; project targets may be stricter. Separate field evidence from lab proxies and specify device/network/test conditions. Without field data do not claim production p75 success. Bundle budgets follow actual runtime needs, not a universal cap.

## Verification, recovery and evidence

Verify relevant loading/error/retry/disabled/empty/success states and primary actions. Noninteractive elements need no invented disabled/error states. Inspect available screenshots, overflow and console/network failures at representative widths. Run relevant repository-native type/build/lint checks. If browser tools are unavailable, explicitly report visual checks unverified.

Deliver changed routes/assets, behavior, actual checks and limitations. Retain prior assets/tokens until migration is verified; use a scoped flag or revertible replacement for risky redesign. Do not claim pixel perfection, certification or measured speed without evidence.

Sources: [Web Vitals](https://web.dev/articles/vitals), [WCAG 2.2](https://www.w3.org/TR/WCAG22/), [Next.js boundaries](https://nextjs.org/docs/app/getting-started/server-and-client-components).

## Four-engine frontend router and anti-slop verification

Select **one primary layout/token engine** per frontend task before editing so styles and conventions never collide, while composing read-only linters and motion playbooks as needed:

| Task Archetype | Primary Build Engine | Composable Checkers & Motion Playbooks | Governing Artifacts & Rules |
|---|---|---|---|
| **1. Greenfield Marketing / Editorial / SaaS Page (Material-led)** | **[hallmark](../hallmark/SKILL.md)** (`theme.mjs deal/draw/scaffold`, `--stage hero`) | `sloplint.mjs --render --json`, `impeccable.cmd detect --sarif`, [emil-design-eng](../emil-design-eng/SKILL.md) | `tokens.css`, `base.css`, Line-1 CSS Stamp, `.hallmark/log.json`, Hallmark **16 Floor Rules** (all colors/fonts via `:root` tokens, `overflow-x: clip`, `minmax(0, 1fr)`, `:focus-visible`, `prefers-reduced-motion`, no eyebrows/tracked-caps, no single italic/colored word in headings, hero visible at `1280x800`). |
| **2. Company / Showcase / Place / Tech / Gaming Site (1-section-per-screen or WebGL)** | **[design-taste-frontend](../design-taste-frontend/SKILL.md)** (`start.mjs deal --page <kind>`, `assets/layout/deal.mjs`, `effects.mjs`, `moments.mjs`, `photos.mjs`, `icons.mjs`) | `consistency.mjs`, `copy-lint.mjs`, `perf.mjs`, `gate.mjs` | `<html data-type>`, `<meta name="site-kind">`, `1440x900` 1-section-per-screen cadence, equal left/right edges, **WebGL/shaders strictly limited to `software`/`tech`/`gaming` (`<= 4` contexts, static mobile/reduced-motion fallback)**, zero captions under images (footer license credit only). |
| **3. Existing App / Dashboard / Component Iteration or Token Extraction** | **[impeccable](../impeccable/SKILL.md)** (`context`, `bolder`, `quieter`, `distill`, `colorize`, `typeset`, `layout`, `animate`, `delight`, `overdrive`, `polish`, `extract`, `document`) | `impeccable.cmd detect`, [frontend-ui-engineering](../addyosmani-skills/references/frontend-ui-engineering/PLAYBOOK.md), [emil-design-eng](../emil-design-eng/SKILL.md) | `PRODUCT.md`, `DESIGN.md`, `.impeccable/config.json` (`"telemetry": false`, `DO_NOT_TRACK=1`). |
| **4. Motion, Gestures & Choreographed UI Physics** | **[emil-design-eng](../emil-design-eng/SKILL.md)** ([animate](../emil-design-eng/references/animate/PLAYBOOK.md), [choreograph](../emil-design-eng/references/choreograph/PLAYBOOK.md), [gestures](../emil-design-eng/references/gestures/PLAYBOOK.md), [remove-animations](../emil-design-eng/references/remove-animations/PLAYBOOK.md), [pick-ui-library](../emil-design-eng/references/pick-ui-library/PLAYBOOK.md)) | [review-animations](../emil-design-eng/references/review-animations/PLAYBOOK.md), [animation-performance](../emil-design-eng/references/animation-performance/PLAYBOOK.md) | Correct enter/exit easing (`ease-out` for entrances, never slow `ease-in`), interruptible 1:1 gesture tracking, zero superfluous motion on keyboard shortcuts or repeated tooltips. |

### Design System Lock Protocol (`DESIGN.md` — `PF-08`)
- Canonical root filename is uppercase `DESIGN.md`.
- If `.impeccable/design.json` exists alongside `DESIGN.md`, `impeccable` owns the token sidecar; if `tokens.css` carries a `/* Hallmark · ... */` line-1 stamp, `hallmark` owns it. Both engines treat `DESIGN.md` as locked brand truth and never overwrite the other's sidecar.

### Deterministic Browser Verification Oracles (`PF-02`, `PF-03`, `PF-04`)
- **Hallmark Render Check:** Run `node "C:/Users/Lorenzo Bela/.gemini/config/skills/hallmark/scripts/sloplint.mjs" <target-or-url> --render --json`. Assert `exit 0`, **`notRun == null`** (a truthy `notRun` means Puppeteer/Chrome did not execute and must be treated as **unverified/blocked**, never a pass), `0 FAIL`, and all `REFLEX` findings fixed or waived with guard evidence.
- **Taste-Skill Render Check:** Run `node "C:/Users/Lorenzo Bela/.gemini/config/skills/design-taste-frontend/scripts/consistency.mjs" <target-or-url> --page <kind> --profile .taste-skill/chrome-consistency --port 5200`.
- **Impeccable Detector Check:** Run `cmd /c "set DO_NOT_TRACK=1&& "C:/Users/Lorenzo Bela/.gemini/config/skills/impeccable/scripts/impeccable.cmd" detect <path-or-url>"` (exit `0` = clean, exit `2` = findings to triage, exit `1`/`127` = scanner error).

## Role and handoffs

**Frontend engineer.** Own uI behavior, rendering, and performance. Use [ultimate-ux-workflow](../ultimate-ux-workflow/SKILL.md) and [ultimate-best-practices-workflow](../ultimate-best-practices-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Exercise a primary interaction at narrow width with keyboard and a failed network request. Verify focus, overflow, recovery, and a comparable performance baseline. Confirm the check detects an introduced failure.
