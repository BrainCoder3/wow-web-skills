# Typography and color

## Type
- **Pair deliberately**: one display/heading face with character + one quiet text face (or a single variable family used with real range). Never "Inter at 400/600 only".
- **Source (via `next/font`, self-hosted, no layout shift)** - good Google-hosted starting points: display: Fraunces, Newsreader, Playfair Display, Bricolage Grotesque, Instrument Serif, DM Serif Display, Space Grotesk (use sparingly: widely seen), Anybody; text: Instrument Sans, Geist, Hanken Grotesk, Figtree, Manrope, Public Sans, IBM Plex Sans, Source Sans 3; mono: Geist Mono, JetBrains Mono, IBM Plex Mono. Check the license and the subsets; load only used weights/axes.
- **Fluid scale** (`clamp()`), ratio 1.2-1.333 on text, up to 1.5+ on display; line-length 45-75 ch; line-height 1.5-1.7 body, 1.05-1.2 display; tracking: tighten large display (-0.01 to -0.03em), open small caps (+0.05em).
- **Hierarchy through contrast of scale and weight**, not through color. 3-4 text sizes per page is plenty.
- **Details**: `text-wrap: balance` (headings) and `pretty` (paragraphs); `font-optical-sizing: auto`; tabular numerals (`font-variant-numeric: tabular-nums`) for data; proper quotes, dashes and non-breaking spaces; no more than 2 families + mono.
- **Fallback metrics**: `next/font` generates size-adjusted fallbacks; keep `display: swap` and check CLS.

## Color (OKLCH)
- Define **roles**, not swatches: `--bg`, `--surface`, `--surface-2`, `--fg`, `--muted`, `--border`, `--accent`, `--accent-fg`, `--success/warn/danger`.
- Pick the brand hue from the product's world (material, mood, industry), not from a default palette. Use OKLCH so lightness is perceptually even: `oklch(L C H)`; vary L for ramps, keep C modest at the extremes, adjust C per hue to stay in gamut.
- **Tinted neutrals**: greys carry 0.005-0.02 chroma at the brand hue; pure `#000/#fff` only for deliberate contrast.
- **Contrast (WCAG 2.2 AA)**: body text >= 4.5:1, large text >= 3:1, UI components and focus indicators >= 3:1. Check in both themes and on image overlays.
- **60-30-10**: 60% background/surface, 30% secondary, ~10% accent. One accent, used for actions and key emphasis only.
- **Dark theme**: a designed palette (not an inversion): raised surfaces lighter, reduced saturation, softer shadows -> borders/elevation by lightness; set `color-scheme: light dark`; follow `prefers-color-scheme` with a manual toggle persisted in a cookie/localStorage (no flash: set the class in an inline script with nonce or use cookie on the server).
- **Gradients**: if used, same-hue or analogous and subtle; never the default indigo-purple.
- Data viz: categorical palettes that stay distinguishable under color-blindness (see `dataviz` skill).

## Spacing, radius, elevation
- 4 px base scale (4, 8, 12, 16, 24, 32, 48, 64, 96, 128). Section padding scales with the viewport (`clamp`).
- One radius family (e.g. 4/8/16 px) applied consistently; one shadow recipe (two layered, low-opacity, tinted with the hue) for elevation levels 1-3.
- Hairline borders (1px, 8-15% foreground) often beat shadows for a refined look.

See `assets/tokens.css` for ready-to-edit tokens.
