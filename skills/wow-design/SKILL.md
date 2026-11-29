---
name: wow-design
description: Use when designing or restyling any website or web app UI - landing pages, product sites, dashboards, portfolios, e-commerce - and whenever the user wants it beautiful, "wow", premium, modern, attractive, professional, human-made or NOT looking AI-generated / vibe-coded. Produces an art direction (concept, OKLCH color system, type pairing, spacing, motion language, signature moments, voice) BEFORE any code, applies the anti-slop rules, and defines the tokens and component recipes that make the result distinctive, accessible and fast.
license: MIT
compatibility: Framework-agnostic rules; the assets (tokens.css, motion.css) target Next.js/React with plain CSS or Tailwind v4. Works in Claude Code and any Agent Skills client.
metadata:
  version: "1.0.0"
  author: BrainCoder3
  sources: "Lindgaard et al. first-impression research; WCAG 2.2 AA; Core Web Vitals; Material 3 motion tokens; published 2026 'AI tell' audits (see references/sources.md)"
---

# wow-design - decide, then build: a site that looks made, not generated

Visitors judge a site in ~50 ms and the verdict is mostly visual; a page that pattern-matches to "default AI output" loses trust before a word is read.
AI builders converge on the same defaults (indigo-purple gradient, Inter, centered hero, three equal cards, fade-in everywhere, buzzword copy) because they
learned from the same templates. **"Wow" is not an effect: it is a set of deliberate, consistent decisions, one signature moment, flawless details and speed.**

## The rules of this skill
1. **Art direction first, code second.** Never write a component before `DESIGN_BRIEF.md` exists (template in `../wow-build/assets/DESIGN_BRIEF.template.md`): audience, one-sentence concept, mood words, references, color system, type pairing, layout rhythm, motion language, signature moment, voice, what to avoid.
2. **Say what you actually are.** Specific copy beats any visual trick: the headline must be impossible to paste onto a competitor's page ([references/copy-and-imagery.md](references/copy-and-imagery.md)).
3. **Tokens, not values.** Colors in OKLCH, a fluid type scale, a spacing scale, radii, shadows, durations and easings are defined once ([assets/tokens.css](assets/tokens.css)); components use only tokens.
4. **One idea per page, one hero moment per site.** Hierarchy, asymmetry and contrast of scale; restraint everywhere else. Choose ONE signature (an oversized type moment, a scroll-driven sequence, a tactile hover, a data visual, a real product demo) and execute it perfectly.
5. **Craft the details nobody screenshots:** states (hover, focus-visible, active, disabled, loading, empty, error, success), 404/500 pages, skeletons, form feedback, scroll behavior, selection color, favicon, OG image, print styles. These separate "pretty" from "professional".
6. **Motion has a job**: orient, give feedback, express brand. Transform/opacity only, 150-500 ms, shared easings, `prefers-reduced-motion` honored ([references/motion.md](references/motion.md)).
7. **Accessible by construction**: WCAG 2.2 AA (contrast, focus, target size, keyboard, reduced motion, zoom). A beautiful site that excludes people is not finished.
8. **Fast is a design feature**: LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 on a mid-range phone; no layout shift from fonts/images; weight discipline.
9. **Look at it.** Every claim of beauty is checked in a real browser at 360, 768, 1280 and 1920 px with screenshots and the human-feel rubric (`wow-verify`). Never declare "wow" from code.

## Workflow
1. **Brief the art direction** (ask only for what the user's request does not give: audience, product truth, tone, references; otherwise decide and record assumptions). Pick a *design archetype* from [references/wow-playbook.md](references/wow-playbook.md) and adapt it; never ship the default.
2. **Write DESIGN_BRIEF.md + tokens** (copy `assets/tokens.css`, set the OKLCH hues and the type pairing from [references/typography-color.md](references/typography-color.md)).
3. **Design the content first** (real headlines, real proof, real imagery plan) per [references/copy-and-imagery.md](references/copy-and-imagery.md); lay out sections with rhythm per [references/layout-composition.md](references/layout-composition.md).
4. **Build with `wow-nextjs` and `wow-security`**; run `wow-verify` (scanner + browser) and iterate: critique screenshots, fix, re-shoot.
5. **Polish pass** from [references/ux-details.md](references/ux-details.md): every state, every empty/error screen, microcopy, loading, keyboard path.
6. Done when the scanner's design category is clean, the human-feel rubric scores >= 4/5 on every line from a *fresh* critic agent, and the checklist in `ux-details.md` is complete.

## Companion skills (use them when present)
`impeccable` and `frontend-design` (design critique/polish commands), `dataviz` (charts), `artifact-design` is NOT for this (artifacts are single-file pages). If a companion is missing, this skill's references are sufficient.

## References
- [references/anti-slop.md](references/anti-slop.md) - the 14 vibe-coded tells and their replacements (checked by `wow-verify/scripts/scan.py`)
- [references/wow-playbook.md](references/wow-playbook.md) - archetypes, signature moments, section patterns that convert
- [references/typography-color.md](references/typography-color.md) - pairings, fluid scale, OKLCH palettes, dark mode
- [references/layout-composition.md](references/layout-composition.md) - grids, rhythm, asymmetry, responsive behavior
- [references/motion.md](references/motion.md) - purposeful motion, tokens, scroll-driven animation, reduced motion
- [references/copy-and-imagery.md](references/copy-and-imagery.md) - specific copy, proof, imagery sourcing, OG images
- [references/ux-details.md](references/ux-details.md) - states, forms, navigation, empty/error, polish checklist
- [references/sources.md](references/sources.md) - where the rules come from and what is opinion vs measured
