---
name: ui-smells
description: Use when building, designing, or reviewing UIs, HTML pages, components, or user-facing copy. Audits and prevents LLM UI smells.
---

# UI Smells

Prevent and strip out AI-generated UI slop. Every visual flourish, label, and container must **orient the user, communicate state, or reduce cognitive friction**. If a design choice only exists to announce that the creator knew how to make it, delete it.

## Mode Detection

- **Build / Design mode** (writing new UI, components, HTML, CSS, or mockups): apply the rules below while designing and run the audit checklist on your output before finishing.
- **Review / Audit mode** (given existing files, a diff, a PR, copy, or a screenshot): inspect every visible element, style, badge, and string against the 8 smells and report concrete findings. If asked to fix, apply the fixes directly.

## The 8 Smells

1. **Monospace Eyebrows & Tactical Furniture** — Tiny uppercase tracking-spaced monospace tags above headers/cards (`01 — OVERVIEW // ACTIVE`, `// SYSTEM STATUS: OPTIMAL`).
   - *Fix:* Delete the eyebrow. Let the header alone name the section. Reserve monospace tags for real terminal output or serial numbers.
2. **Context Leakage in Copy & Headers** — UI explains its own stack, architecture, database schema, or prompt brief (`Built with Hugo`, `Processed locally in your browser`, `Your upload is in the queue`, `[Save 3 contacts as known people]`).
   - *Fix:* Audit every string from the user's perspective. Remove implementation details, internal state names, and prompt instructions.
3. **Pulsing Badges & Fake Telemetry** — Animated dots or status pills on static/normal states (`ACTIVE`, `VERIFIED`, `LIVE`, `SYNCED`, `SYSTEM READY`).
   - *Fix:* Show badges only for exceptional or non-default states (`DISCONNECTED`, `ERROR`, `SYNCING (3 left)`). Never animate unless an in-flight background process is running.
4. **Generic Purple / Aurora Monoculture** — Unprovoked `#6366f1`/`#8b5cf6` buttons, 135° gradients, blurry background aurora blobs.
   - *Fix:* Use high-contrast neutrals with one deliberate, domain-appropriate accent. Prefer flat solid colors over gradients.
5. **Fingernail Cards & Card Inception** — Curved notch/pill tabs on card tops, or cards nested inside cards inside uniform `auto-fit` grids (`border rounded-xl p-4 shadow-sm` on everything).
   - *Fix:* Use whitespace, typography scale, and divider rules for hierarchy. Make the primary workspace large and asymmetric; keep secondary details compact.
6. **Emoji & Icon Over-Decoration** — Emoji prefixes on headers, nav links, or bullets (`🚀 Fast`, `✨ Smart`, `💡 Pro Tip`).
   - *Fix:* Ban emojis in UI controls and headings. Use a single consistent icon set only where an icon adds functional clarity.
7. **Performative Marketing Copy** — Hype verbs (*Elevate, Supercharge, Unleash, Streamline, Empower, Unlock, Transform*), empty taglines (*"It's not just a dashboard — it's your command center"*), slogans on login screens, hints that repeat the button label, or disabled buttons carrying instructions.
   - *Fix:* Write literal, humble, functional copy (`Assign bugs, track progress, and ship updates`, `Projects`, `[Add a known value]`).
8. **Second-Order "Tasteful AI" Trap** — Over-correcting into the indie-hacker cliché: warm oatmeal `#FBF9F5` paper, Fraunces/Playfair + JetBrains Mono, terracotta/sage accents, decorative `//` on headings.
   - *Fix:* Match the design language to the actual medium and domain.

## Audit Checklist

| Check | Pass Condition | Red Flag |
| :--- | :--- | :--- |
| **Motivation** | Every animation, gradient, and border communicates state or hierarchy. | "It looked too plain without it." |
| **Eyebrows** | Monospace tags only for real terminal output or serial numbers. | `01 // OVERVIEW - ACTIVE` above an H2. |
| **Telemetry** | Badges appear only for dynamic, critical, or non-default states. | Pulsing dots on static items; `Verified` on internal tools. |
| **Leakage** | Copy discusses the user's task, not the tech stack or prompt. | *"Processed client-side"* or internal DB field names. |
| **Copy Voice** | Direct, plain-spoken, functional nouns and verbs. | *Elevate, Unleash, Supercharge, Seamless, Intuitive, Empower*. |
| **Containers** | Whitespace and type contrast structure the layout. | 12 identical rounded bordered cards on a rigid grid. |
| **Iconography** | Consistent monochrome/single-palette icons with functional meaning. | Emojis (`✨`, `🚀`, `🔥`) decorating headers or buttons. |

## Output Format (Review Mode)

For each finding:

**[Smell Name]** — [one-line summary]
- **Where:** [file:line, selector/component, or quoted string]
- **Why:** [what makes it unmotivated or leaky]
- **Fix:** [concrete replacement or deletion]

Skip smells that aren't present. If the UI is clean, say so briefly.

Full guide and background: `references/llm-ui-smells.md`.
