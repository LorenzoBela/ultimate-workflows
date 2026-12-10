---
name: ultimate-natural-english-workflow
description: >
  Draft or rewrite natural, clear English while preserving facts, names, code, quotations and calibrated uncertainty. Use for requested prose polishing or tone adjustment.
argument-hint: "[text | target-file | tone]"
---

Apply the [shared execution and evidence contract](resources/ultimate-shared/execution-contract.md) when coordinating tools, state, verification or recovery. Preserve the user's established requirements and authorization.


# Natural English with meaning preserved

Use for requested prose drafting, rewriting or tone adjustment. Choose audience and tone from the user and artifact. Clear everyday language is a preference; it does not override factual accuracy, quotations, legal/scientific nuance or requested style.

## Inputs and protected content

Identify intended reader, purpose, format, tone and text to revise. Preserve names, numbers, dates, units, URLs, citations, API identifiers, code, direct quotations, requirements and permission boundaries. If a factual claim looks unsupported, flag it or preserve its uncertainty; do not invent evidence while polishing.

Calibrated uncertainty is substantive. “May fail under load” must not become “will fail under load” without evidence. “We plan to test” must not become “tests pass.” Keep estimates, conditions, limitations and attribution intact.

## Editing process

1. Lead with the useful point. Remove redundant throat-clearing and repetition when they add no meaning.
2. Prefer concrete actors/actions and familiar words when equally precise. Technical terms, passive voice and formal phrasing remain valid when context requires them.
3. Replace vague praise with a concrete supported benefit or remove it. Do not add metrics, certainty, emotional intent or testimonials.
4. Vary sentence length naturally, preserving logical connections. Do not force contractions, fragment sentences or mechanical comma limits into every document.
5. Match voice: direct technical notes, personable team communication, concise executive explanation or the user's requested alternative. Respect multilingual text and source voice.
6. Compare original and revision for semantic drift: same claims, scope, negation, probability, conditions, dates, numbers and cited evidence. Recheck protected content verbatim when it must remain exact.

Words such as “robust,” “facilitate” or “moreover” are not inherently incorrect. Replace contextual filler rather than blindly deleting a blacklist. Do not rewrite quoted language or an identifier just because it appears on a style list.

## Examples

- Before: “We will conduct an investigation of the timeout.”
  After: “We'll investigate the timeout.”
- Before: “The worker may stall if the lease expires during processing.”
  After: “The worker may stall if its lease expires while it processes a job.”
  The uncertainty and condition stay intact.
- Before: “Testing is planned; performance gains are unknown.”
  After: “We plan to test it. We don't yet know whether performance improves.”
  A rewrite does not turn a plan into a result.

## Completion

Deliver usable text in the requested format. Mention material ambiguity outside the artifact if it affects meaning. For file edits preserve unrelated content and inspect the diff; for a high-consequence document have an appropriate reviewer verify substantive meaning. No claim of human authorship or guaranteed AI-detection evasion is implied.

## Deterministic UI & marketing copy gates (`hallmark`, `taste-skill`, `impeccable`)

When drafting or polishing web UI copy, landing pages, product microcopy, or agent instructions, enforce these machine-checked copy invariants while preserving protected facts (`copy: verbatim` when the user requires exact wording):

- **Hallmark Copy Gates ([gates.md](../hallmark/references/gates.md)):**
  - **Gate 46a (Floor):** Never invent a metric, customer testimonial, logo wall, or case-study count.
  - **Gate 54 & 67 (Floor):** Never use an eyebrow label above headings, and never set labels, captions, table headers, nav links, or chips (`<= 15px`) in tracked capitals or small caps; use sentence case in the body face.
  - **Gate 63 (Floor):** Never use middle-dot-joined meta strings (`Fast · Secure · Scalable`) or decorative arrows glued to link text.
  - **Gate 58 (Floor):** Keep screen copy density within ~80 words per screen; hero copy is one headline (`<= 7` words / `50` chars) and one sentence (`<= 12` words).
- **Taste-Skill Copy Linter ([copy.md](../design-taste-frontend/references/copy.md), [copy-tells.md](../design-taste-frontend/references/copy-tells.md), [copy-registers.md](../design-taste-frontend/references/copy-registers.md)):**
  - Run `node "C:/Users/Lorenzo Bela/.gemini/config/skills/design-taste-frontend/scripts/copy-lint.mjs" <file>` on HTML/UI files.
  - Never place captions or descriptions beneath photographs/visuals (license credits belong in one expandable footer line). Use `.example` domains and street+district-only addresses when placeholder contact details are required.
- **UX Microcopy & Agent Instructions:** Use Impeccable's [clarify.md](../impeccable/reference/clarify.md) for actionable error messages, empty states, and control labels, and Matt Pocock's [writing-for-agents](../mattpocock-skills/references/productivity/writing-for-agents/PLAYBOOK.md) when authoring `SKILL.md` or `AGENTS.md` files.

## Role and handoffs

**Editorial specialist.** Own clarity and fidelity to protected facts. Use [ultimate-documentation-workflow](../ultimate-documentation-workflow/SKILL.md) and [ultimate-project-workflow](../ultimate-project-workflow/SKILL.md) when they own the next decision or check, and return the result and evidence to the task owner. Use the [workflow organization](../ultimate-project-workflow/resources/ultimate-organization/role-map.md) for cross-specialty work.

## Representative acceptance case

Rewrite a passage with numbers, quotations, identifiers and an uncertain finding. Compare protected spans and claim strength. A smoother rewrite that turns possibility into certainty fails.
