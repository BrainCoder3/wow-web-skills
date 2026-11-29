# Layout and composition

- **Hierarchy before decoration.** Squint test: blur the page; the eye must still find (1) what this is, (2) the primary action, (3) the proof. If everything weighs the same, nothing was decided.
- **Grid**: 12-column fluid grid with a max width (1200-1440 px content, full-bleed media); use CSS Grid with named areas; asymmetric splits (5/7, 4/8) and column spans for rhythm; break the grid on purpose once (an image crossing the gutter, an oversized numeral).
- **Rhythm**: vary section height and density (tall hero, tight proof strip, airy feature, dense table). Equal sections read as templates.
- **Whitespace** is a feature: generous outer padding (`clamp(1rem, 4vw, 6rem)`), consistent vertical rhythm, text blocks max 65 ch.
- **Alignment**: one left edge per section, optical alignment of large type and icons, baseline alignment across columns.
- **Responsive (mobile-first)**: design the 360 px layout first (thumb reach, 44-48 px targets, bottom actions), then 768, 1280, 1920; container queries for components; no horizontal scroll; images with `sizes`; test landscape phones and 200% zoom/large text.
- **Navigation**: <= 6 top-level items; sticky only if it adds value and is thin; clear active state; skip link; mobile menu is a real dialog (focus trap, Escape, scroll lock); logo links home; footer repeats key links.
- **Density by context**: marketing pages airy, app UIs denser with clear grouping; tables get zebra/hairlines, sticky headers, tabular numerals, row actions on focus/hover and keyboard.
- **Imagery layout**: art-directed crops per breakpoint (`<picture>` or `next/image` with `fill` + `object-position`), consistent aspect ratios, captions where they add meaning.
- **Z-axis**: two or three elevations only (base, raised, overlay); overlays dim and trap focus.
- **Empty and edge states are layouts too**: first-run, no results, offline, error, long text, huge numbers, RTL, 200% zoom, missing images.
- **Print/PDF and email-friendly pages** (invoices, receipts): `@media print` styles.
