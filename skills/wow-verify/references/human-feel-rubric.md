# Human-feel / wow rubric (score 1-5, each with a concrete fix)

The critic looks at real screenshots (360, 768, 1280, 1920 px; light and dark if supported) and, if possible, the live page. Scores need **evidence**: name the element and screenshot. Anchors:

| Dimension | 1 (reads as generated) | 3 (competent) | 5 (made by someone who cares) |
|-----------|------------------------|---------------|-------------------------------|
| **First impression (3 s)** | Could be any site; default gradient/Inter/centered hero | Clean, forgettable | A distinct point of view is felt instantly; the concept is obvious |
| **Concept coherence** | Elements unrelated to the brief | Mostly consistent | Every choice (type, color, imagery, motion, copy) expresses one idea |
| **Hierarchy & focus** | Everything same weight; unclear primary action | Clear headline and CTA | Squint test passes; eye path is intentional; one dominant element per view |
| **Typography** | One font, default sizes, uneven line lengths | Decent scale and pairing | Distinctive pairing, fluid scale, optical details, balanced wrapping, tabular numerals where needed |
| **Color & contrast** | Default palette, low contrast, gradient everywhere | Consistent palette, AA mostly | Tinted neutrals, one confident accent, AA everywhere in both themes |
| **Layout & rhythm** | Equal cards, identical spacing, flat | Tidy grid | Asymmetry, varied density, deliberate grid-breaking, generous whitespace |
| **Imagery & icons** | Stock/plastic/placeholder | Acceptable, mixed treatment | Owned/real, consistent treatment, art-directed crops, one icon system |
| **Copy & microcopy** | Buzzwords, generic claims, hedging | Clear but generic | Specific, confident voice; proof; buttons/errors/empty states written with care |
| **Motion & feedback** | None, or identical fade-ins | Some hover/transition polish | Purposeful motion, one signature moment, instant feedback, reduced-motion respected |
| **Craft & details** | Missing states, 404 default, misalignments | Most states present | Every state designed, pixel-aligned, focus/hover/active/empty/error/loading, favicon/OG |
| **Responsiveness** | Breaks or cramped on mobile | Works on mobile | Designed per breakpoint, thumb-friendly, no overflow at 320 px/zoom 200% |
| **Trust & credibility** | No proof, no humans, no contact | Some proof | Real proof, named people, clear policies, professional polish throughout |
| **Delight / memorability** | Nothing to remember | Pleasant | One moment visitors would screenshot/share; works without hurting performance |
| **Accessibility feel** | Mouse-only; unclear focus | Basic semantics | Keyboard flow is a joy; focus is designed; screen-reader names precise |
| **Speed feel** | Layout shifts, spinners, jank | Fine on desktop | Instant on mid-range phone; skeletons match; no CLS |

## Output format for the critic
```
VERDICT: ship | fix-first | rethink   (rethink = concept or system problem, not polish)
SCORES: first_impression 3, hierarchy 2, ... (every line)
TOP 5 FIXES (ordered by impact): 1) where (route@viewport + element) - observed - why it hurts - concrete change (tokens/copy/layout)
WHAT IS WORKING (keep): ...
SLOP TELLS STILL PRESENT: ...
NOT VERIFIED: ...
```
A page needs >= 4 on **every** line from a fresh critic to be called done. Scores of 5 require a stated reason. Praise is evidence-based; "looks great" without detail is invalid.
