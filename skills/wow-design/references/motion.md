# Motion that means something

## Principles
1. **Purpose**: orient (where did this come from/go), give feedback (I heard you), express brand (our rhythm), or direct attention. Decoration alone is polish theatre.
2. **Cheap properties only**: animate `transform` and `opacity` (and `filter` sparingly). Never animate `width/height/top/left/margin` (layout) in keyframes or transitions.
3. **Speed**: micro-feedback 100-200 ms, small transitions 200-300 ms, large/page transitions 300-500 ms, hero sequences <= 1.2 s total. Exit faster than enter (~70%).
4. **Easing tokens** (define once): `--ease-out: cubic-bezier(0.22, 1, 0.36, 1)` (entrances), `--ease-in-out: cubic-bezier(0.65, 0, 0.35, 1)` (moves), `--ease-in: cubic-bezier(0.64, 0, 0.78, 0)` (exits), plus a springy variant for playful brands. No `linear` except progress/loops.
5. **Stagger with meaning** (reading order, 40-80 ms steps, <= 8 items), not on every element.
6. **Scroll-driven**: prefer native CSS `animation-timeline: scroll()/view()` with a JS fallback; avoid scroll-jacking; keep text readable while animating.
7. **Reduced motion is mandatory**: under `prefers-reduced-motion: reduce` replace movement with opacity/instant changes; parallax/auto-play/loops stop. Provide a pause control for anything moving > 5 s.
8. **Performance**: no animation may drop INP/LCP; test at 4x CPU slowdown; `will-change` only briefly; lazy-load animation libraries (GSAP/Framer Motion/three.js) per route.

## Patterns worth having
- Button press (scale 0.98 + tint), link underline growth, focus ring pulse once, form-field label float, toast enter/exit, skeleton shimmer (subtle), optimistic UI with rollback animation, route transitions with the View Transitions API (`@view-transition { navigation: auto }` or `document.startViewTransition`), shared-element transitions for cards -> detail, number count-up once on first view, sticky-header shrink, accordion height via `grid-template-rows: 0fr -> 1fr`.
- Hero sequence: 3 beats max (type in, product settles, CTA appears) with one easing and one duration family.

## Libraries
- CSS first. Add **Motion (Framer Motion successor)** for orchestration/gestures/layout animations, **GSAP + ScrollTrigger** for complex scroll storytelling, **Lenis** only if you can keep native accessibility (anchor links, keyboard), **three.js/R3F** only for a justified 3D hero with a static fallback. Code-split them.

## Anti-patterns
Same fade-up on every block; parallax on text; infinite marquees for no reason; autoplaying video with sound; scroll hijacking; hover-only affordances on touch; animation that delays access to content; spinners where skeletons would do.
