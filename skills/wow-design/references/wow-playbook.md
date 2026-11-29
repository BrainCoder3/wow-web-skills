# The wow playbook: archetypes, signature moments, section patterns

"Wow" = **concept + contrast + craft + speed**. Pick an archetype that fits the product, commit to it, and add ONE signature moment.

## Archetypes (choose one, adapt, never ship the generic SaaS template)
| Archetype | Fits | Look & feel | Typography | Signature moment ideas |
|-----------|------|-------------|-----------|------------------------|
| **Editorial** | brands, agencies, media, ceramics/fashion/food, portfolios | Magazine grid, big image crops, generous whitespace, captions, asymmetry | High-contrast serif display (Fraunces, Newsreader, Playfair) + grotesk text (Instrument Sans, Geist, Hanken) | Oversized headline with a cropped image breaking the grid; scroll-linked image reveal |
| **Swiss / brutal-clean** | dev tools, fintech, infra, B2B | Strict grid, hairlines, monochrome + one hot accent, mono details | Neo-grotesk (Geist, Satoshi, General Sans) + mono (JetBrains/Geist Mono) | Live product/terminal as hero; numbers that count up once; keyboard-first demo |
| **Product-led / demo-first** | SaaS, apps | The real UI is the hero, annotated; calm surfaces, depth through layered panels | Humanist sans pair; tabular numerals for data | Interactive sandbox of the product; before/after toggle; command palette |
| **Warm & human** | wellness, education, community, local business | Soft neutrals, rounded but not bubbly, real photography, hand-drawn details | Soft serif or rounded grotesk (Recoleta-like display, Nunito Sans alternative) | Photography with texture; testimonials as large pull-quotes; hand-lettered accent |
| **Kinetic type** | launches, events, creative studios | Type is the artwork; variable-font axes animate on scroll/hover | Variable display (Anybody, Bricolage Grotesque, Space Grotesk alternatives) | Variable-weight headline responding to cursor/scroll; marquee with purpose |
| **Immersive / 3D** | hardware, games, premium launches | One real 3D/WebGL scene, lazy-loaded, with a static fallback | Restrained type so the scene leads | Scroll-driven camera path; model you can rotate; reduced-motion = still frame |
| **Data-storytelling** | reports, analytics, public-interest | Charts as hero, annotation layer, narrative scroll | Clear sans + tabular figures | One chart that animates its argument; scrollytelling |
| **Dark luxe** | premium products, audio, automotive | Near-black tinted neutrals (not pure #000), restrained accent, high-res imagery | Elegant sans/serif with generous tracking in caps | Slow cinematic reveal; subtle parallax; cursor light |

Rules: dark is a mood, not a default; glass/blur/neon only if the concept demands it; 3D only if you can ship a static fallback and stay inside the performance budget.

## Section patterns that convert (vary, don't stack identical ones)
1. **Hero**: a specific promise (who + outcome), one primary action, proof within the first viewport (logo row, number, quote), the real product or object visible. 2-line max headline; the subhead adds detail, not repetition.
2. **Proof strip**: named customers/press/numbers; logos in monochrome; link to evidence.
3. **How it works**: 3-4 steps shown with product frames, not icons; sequence with numerals.
4. **Feature story**: alternate big/small, text/image; one feature gets the full width; demonstrate with real UI/video loop.
5. **Social proof**: quotes with face, name, role, company; one long-form case study teaser with a measurable result.
6. **Pricing/offer** (if relevant): 2-3 plans max, recommended one distinguished by structure not by gradient, honest FAQ right under it.
7. **FAQ**: real objections, direct answers; accessible disclosure widgets.
8. **Final CTA**: restate the promise; one action; remove navigation noise.
9. **Footer**: real links, contact, legal, language/theme toggles, newsletter with consent copy.

## Signature-moment checklist (pick one, make it excellent)
- It supports the concept (not decoration), is obvious within 3 seconds, works on touch, has a reduced-motion/static variant, costs < 100 KB extra JS (lazy), does not harm LCP/INP/CLS, and is verified in a real browser at 360 and 1440 px.

## Premium signals that cost little
Tinted neutrals; consistent 4/8 px spacing scale; optical alignment; 1px hairlines at low contrast; tabular numerals in tables; `text-wrap: balance` on headings and `pretty` on paragraphs; real focus styles; smooth anchor scroll with `scroll-margin-top`; custom `::selection`; `color-scheme` and a designed dark theme; view transitions between routes; skeletons that match the final layout; instant (optimistic) feedback on actions; keyboard shortcuts for power features; a thoughtful 404.
