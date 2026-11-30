# Quality gates for a Next.js project

## Scripts (package.json)
```json
{
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "typecheck": "tsc --noEmit",
    "lint": "eslint .",
    "test": "vitest run",
    "e2e": "playwright test",
    "scan": "python3 .wow/scan.py . --fail-on MEDIUM",
    "verify": "npm run typecheck && npm run lint && npm test && npm run build"
  }
}
```
(`scan.py` is copied from the kit into `.wow/`; any Python 3.9+ works.)

## Strictness
- `tsconfig`: `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` (optional), `noImplicitOverride`, `verbatimModuleSyntax`; no `any`.
- ESLint: `next/core-web-vitals`, `@typescript-eslint/strict`, `jsx-a11y`, `no-console` (warn/err), `no-restricted-imports` for boundaries, `react-hooks`. Prettier for formatting.
- Dependency hygiene: lockfile committed, exact versions for critical libs, `npm audit --omit=dev`, Renovate/Dependabot.

## Performance budgets (mobile, throttled: 4x CPU, Slow 4G)
LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1, TBT < 200 ms, total JS per route < 170 KB gzip (marketing) / < 300 KB (app), images < 200 KB each above the fold. Measured floor on Next 16 + React 19: ~120-145 KB gzip of framework JS on an empty page (a first run of the kit measured 145-190 KB per route against copied 80-100 KB targets: infeasible). Set a `browserslist` of modern browsers to drop the ~38 KB `nomodule` polyfill; lazy-load form code; record the measured floor in the brief. Lighthouse CI assertions: performance >= 0.9, accessibility = 1.0 (and axe zero serious), best-practices >= 0.95, SEO >= 0.95.

## Accessibility gates
`jsx-a11y` lint, axe scan per route and state (Playwright + `@axe-core/playwright`), keyboard walkthrough tests for main flows, reduced-motion emulation, 320 px reflow and 200% zoom screenshots.

## CI (GitHub Actions sketch)
install -> typecheck -> lint -> unit -> `next build` -> start server -> Playwright e2e + axe + visual snapshots -> Lighthouse CI -> `scan.py` -> `npm audit`. Cache `.next/cache` and Playwright browsers. Upload traces/screenshots as artifacts.

## Definition of done (code)
Types clean, lint clean, tests green, build green, scanner clean at MEDIUM, no TODO/console.log, every route has loading/error/not-found handling, every action wrapped by `safeAction`, every list/page paginated or bounded, docs (`README`, `ARCHITECTURE.md`, `SECURITY_NOTES.md`) updated.
