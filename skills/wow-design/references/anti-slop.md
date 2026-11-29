# Anti-slop: the 14 vibe-coded tells and what to do instead

One tell proves nothing (designers use gradients and Inter too). **Stacked** untouched defaults are what readers recognise. `wow-verify/scripts/scan.py` checks the machine-detectable ones (rule ids in brackets).

| # | Tell | Why models produce it | Do instead |
|---|------|----------------------|-----------|
| 1 [DSG001] | Blue/indigo-to-purple gradient on hero, buttons, icons (`#667eea -> #764ba2`, `from-indigo-500 to-purple-600`) | Tailwind's indigo-500 propagated through training data | One brand hue chosen on purpose (OKLCH), flat color or a same-hue tonal ramp; tinted neutrals (add 0.005-0.02 chroma toward the brand hue to greys) |
| 2 [DSG002] | Gradient text on headlines | "looks modern" | Solid, high-contrast type; scale and weight carry the emphasis |
| 3 [DSG003] | Inter (or Roboto/Poppins/Arial) alone at default weights | Default of every builder and kit | A distinctive display face + a clean text face, real hierarchy, optical sizes; variable fonts via `next/font` |
| 4 [DSG004/014] | Buzzword copy: seamless, robust, cutting-edge, unlock, elevate, supercharge, "build the future of work", "in today's fast-paced world" | Statistically common marketing text | A concrete claim: who, which problem, what measurable change; numbers, names, verbs |
| 5 [DSG006] | Placeholder residue: Lorem ipsum, Acme, John Doe, "Feature One" | Scaffolding never finished | Real content before layout polish; fail the build on placeholders |
| 6 [DSG007] | Centered hero then 3 equal cards with identical spacing and radius | Safest layout | Hierarchy: one dominant feature, varied sizes, asymmetric grids, editorial rhythm, sections of different heights |
| 7 [DSG011] | Same fade-in-on-scroll on every element | "modern sites animate" | Motion tied to state/orientation; one signature sequence; stagger with meaning |
| 8 [DSG005] | Emoji as icons/bullets (rocket, sparkles) | Cheap visual anchors | One icon family, one stroke width, or typographic markers |
| 9 [DSG009] | Stock/placeholder/AI plastic imagery, 3D blobs | Free and fast | Real product screenshots, owned photography, purposeful illustration; consistent treatment |
| 10 | No real proof: no screenshots, logos, numbers, names | Model cannot know your proof | Real customers, quotes with names, measurable results, the actual product UI |
| 11 [DSG010] | Em-dash confetti, symmetrical tricolons ("fast, simple, and powerful") | Style fingerprint | Vary rhythm; one clear idea per sentence; cut hedges ("may help", "can potentially") |
| 12 [DSG008] | Default or templated metadata, no OG image, generic alt text | Boilerplate | Unique title/description per page, designed OG image, specific alt text |
| 13 [DSG012/013] | Boilerplate assets (`next.svg`), no tokens, inline hex everywhere | No system | Tokens + a small component set; delete scaffolding |
| 14 | Pill badge "New - Now with AI" above the headline; glassmorphism everywhere; neon glow on dark | Trend residue | Use at most one trend element, justified by the concept |

## The "replace" test
For each page element ask: *could this exact element appear on a competitor's site selling something else?* If yes, it is a default; replace it with something only this product could say or show.

## What the scanner cannot see (a critic must look)
Rhythm and hierarchy, whether the hero is memorable, whether imagery feels owned, whether copy is specific, whether motion has meaning, consistency of radius/shadow/spacing, density, tone. Use the rubric in `wow-verify/references/human-feel-rubric.md` with real screenshots.
