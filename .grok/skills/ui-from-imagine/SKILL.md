---
name: ui-from-imagine
description: >-
  Spec → Grok Imagine mockup → production UI code. Use when the user wants a UI
  from a product/spec, mockup-first design, /ui-from-imagine, /mockup, image-to-code,
  or building screens from screenshots/imagine output.
when-to-use: >-
  ui mockup, design to code, /ui-from-imagine, /mockup, imagine then implement,
  Figma-less UI, screenshot to component
argument-hint: "[optional path or short UI brief]"
compatibility: Requires xAI Imagine (paid tier). Works best with frontend repos.
metadata:
  author: productivity-pack
  short-description: Spec → image → code
---

# UI from Imagine

Turn a product brief into a **real mockup** (Grok Imagine), then implement UI that
matches it. Do **not** skip the image step unless the user already provided an image path.

## Inputs

Accept any of:

1. Free-text brief (e.g. "dark mode billing page, Stripe-like")
2. Structured spec (use `templates/ui-spec.md` shape)
3. Existing image path (screenshot / prior `/imagine` output)

If the brief is vague, ask **at most 3** clarifying questions (platform, density, brand), then proceed.

## Pipeline (mandatory order)

### Phase 0 — Context (fast)

1. Detect stack: look for `package.json`, `Cargo.toml`, `*.xcodeproj`, Android/iOS, etc.
2. Find design tokens / existing components (`components/ui`, `theme`, Tailwind config).
3. Prefer extending existing primitives over inventing a new design system.

### Phase 1 — Spec freeze

Write a short **UI Spec** (in the reply or a temp file under the session folder):

- Goal / user job
- Platform + breakpoints (mobile / desktop)
- Layout regions (header, main, side, footer)
- Components list (buttons, inputs, tables…)
- States (loading, empty, error, success)
- Accessibility (focus, contrast, labels)
- Non-goals (what not to build)

### Phase 2 — Imagine mockup

Call Imagine **before** large code dumps:

```text
/imagine <prompt>
```

Or use the `image_gen` tool with a precise prompt.

**Prompt recipe:**

```
Product UI mockup, high-fidelity, clean modern SaaS.
Screen: <name>
Platform: <iOS / web desktop 1440 / mobile 390>
Layout: <regions>
Components: <list>
Style: <dark/light, density, brand keywords>
NOT: photorealistic people, watermark, fake browser chrome unless requested
Flat design system, consistent spacing, readable typography
Aspect ratio: <9:16 mobile | 16:9 desktop | 1:1 icon>
```

Rules:

- Generate **1 primary screen** first; variants only if asked.
- After generation, record the **absolute image path**.
- If Imagine fails (tier / auth), stop and explain; do not fake a mockup in ASCII as "done".
- Optional: `image_edit` to tighten spacing, fix contrast, or match brand colors.

### Phase 3 — Design tokens from image

From the mockup (and user brand if any), extract:

| Token | Value |
|-------|--------|
| bg / surface / border | … |
| text primary / muted | … |
| accent | … |
| radius / spacing scale | … |
| font style | … |

Map tokens onto the project's existing system (CSS variables, Tailwind theme, SwiftUI, etc.).

### Phase 4 — Implement

1. Create/update components in the **project's conventions**.
2. Match the mockup structure **section by section** (top → bottom).
3. Wire realistic placeholder data; mark TODOs for real API.
4. Implement critical states (at least empty + loading OR error).
5. Keep files focused; no drive-by refactors.

**Hard rules:**

- Do not invent UI chrome that is not in the mockup or spec.
- Prefer accessible defaults (`label`, `aria-*`, keyboard).
- If stack unknown, pick the dominant one in the repo; ask only if zero signals.

### Phase 5 — Verify

1. Typecheck / lint if cheap (`tsc --noEmit`, `npm test -w …`, `cargo check -p …`).
2. Summarize:
   - Image path(s)
   - Files changed
   - How to run/preview
   - Deltas vs mockup (intentional)

## Slash-style invocation

When the user runs `/ui-from-imagine …`:

- Treat remaining text as the brief.
- If they pass a path to an image, **skip Phase 2** and start at Phase 3.
- If they say "iterate", edit the image with `image_edit` then update code.

## Output format

```markdown
## Spec (freeze)
…

## Mockup
path: /absolute/path/to/image.png
prompt: …

## Tokens
…

## Implementation
- files …
- run: …

## Follow-ups
- …
```

## Anti-patterns

- Coding the whole UI before any image when the user asked for mockup-first
- One giant component file with no structure
- Ignoring existing design system
- "Looks like" without the image path
