---
name: wow-nextjs
description: Use when scaffolding, structuring or writing Next.js (App Router, TypeScript, React 19) code - project layout, feature modules, Server vs Client Components, data fetching and caching, forms and Server Actions, error/loading/not-found boundaries, metadata/SEO, fonts and images, accessibility, performance budgets, tests - and whenever the user wants clean, modular, scalable, easily debuggable frontend code. Gives the architecture and quality bar (and scaffold assets) that make a Next.js codebase professional instead of vibe-coded.
license: MIT
compatibility: Next.js 15/16 App Router, React 19, TypeScript strict, Node 20+. Tailwind v4 or plain CSS tokens. Works in Claude Code and any Agent Skills client.
metadata:
  version: "1.0.0"
  author: BrainCoder3
---

# wow-nextjs - architecture and quality for Next.js

Next.js is unopinionated about structure; vibe-coded projects therefore drift into a `components/` dump, `'use client'` at the top of everything, data fetched in effects, duplicated types and no failure states. This skill fixes a structure that stays readable at 10 or 1000 files.

## Rules
1. **Server by default.** Components are Server Components; add `'use client'` only on the smallest interactive leaf (event handlers, state, browser APIs). Never on `layout.tsx`/`page.tsx` [PERF003].
2. **Feature folders.** Routes in `app/` stay thin (compose features). Domain code lives in `features/<name>/` with its own `components/`, `server/` (queries, actions, DAL calls), `schemas.ts`, `types.ts`, `index.ts` (public API). Shared primitives in `components/ui`, cross-cutting helpers in `lib/`. Features import only each other's public API.
3. **Typed boundaries.** TypeScript `strict`; zod schemas are the single source of truth for inputs (infer types); DTO types for what leaves the server; no `any` [ARCH002].
4. **Data**: fetch on the server (RSC) through the DAL; stream with `<Suspense>`; mutate with Server Actions via the `safeAction` wrapper (`wow-security`); revalidate precisely (`revalidateTag`); client data libs (TanStack Query/SWR) only for interactive client state.
5. **Designed failure states**: `loading.tsx` (skeletons), `error.tsx` (retry + support id), `not-found.tsx`, `global-error.tsx`; forms show field errors; empty states invite action [ARCH005].
6. **Design tokens** drive styles (`wow-design/assets/tokens.css`); components consume tokens via CSS variables/Tailwind theme; variants via a tiny `cva`-style helper; no inline hex.
7. **SEO & sharing**: `generateMetadata` per route, canonical URLs, `sitemap.ts`, `robots.ts`, JSON-LD (via safe serialization), designed OG images (`opengraph-image.tsx` with `next/og`), `manifest.ts`, icons.
8. **Performance budgets**: LCP image `priority` + `sizes`; `next/font`; dynamic import heavy client libs; no layout shift; third parties deferred; measure with Lighthouse CI on a throttled mobile profile.
9. **Accessibility in the component**: semantic elements first, labelled controls, focus management in dialogs (native `<dialog>` or a vetted primitive such as Radix/React Aria), keyboard paths, reduced motion.
10. **Debuggability**: one logger module (structured, request id, no PII), error boundaries that surface a digest, descriptive names, small files (< 300 lines), colocated tests, no clever abstractions, `console.log` banned [ARCH003], source maps for staging only.
11. **Tests**: unit (Vitest) for schemas/utilities/DAL logic, component tests (Testing Library) for interaction states, e2e (Playwright) for every user journey and a11y (axe) [see `wow-verify`], security tests per `wow-security`.

## Workflow
1. Scaffold: `npx create-next-app@latest <name> --ts --app --eslint --src-dir --import-alias "@/*"` (+ Tailwind only if the design system needs it), then apply `assets/structure.md` (folders, scripts, strict tsconfig/eslint rules) and delete boilerplate.
2. Add tokens/fonts (`wow-design`), security platform (`wow-security`), the base layout (skip link, landmarks, theme, toaster, analytics-after-consent).
3. Build **feature by feature**: schema -> DAL/server function -> action -> UI states -> tests.
4. Run `scan.py`, typecheck, lint, unit tests, build, then the browser verification (`wow-verify`).

## References
- [references/architecture.md](references/architecture.md) - folder layout, naming, module boundaries, example feature
- [references/rsc-data-forms.md](references/rsc-data-forms.md) - Server/Client boundaries, fetching, caching, forms, optimistic UI
- [references/quality-gates.md](references/quality-gates.md) - tsconfig/eslint/prettier, scripts, CI, budgets, accessibility and performance gates
- Assets: `assets/structure.md`, `assets/tsconfig.strict.json`, `assets/eslint.config.mjs`, `assets/layout.tsx`
