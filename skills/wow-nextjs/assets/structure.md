# Scaffold recipe (apply after `create-next-app`)

1. Delete boilerplate: `public/next.svg`, `public/vercel.svg`, default page content, default metadata, default favicon.
2. Create folders: `src/features`, `src/components/ui`, `src/components/layout`, `src/lib`, `src/styles`, `src/tests`.
3. Copy: `wow-design/assets/tokens.css` and `motion.css` -> `src/styles/`; import both in `app/globals.css`.
4. Copy security assets: `proxy.ts` (-> `src/proxy.ts`), `next.config.security.mjs` merged into `next.config.mjs`, `env.ts`, `dal.ts`, `safe-action.ts`, `rate-limit.ts`, `safe-redirect.ts` -> `src/lib/`.
5. Replace `tsconfig.json` options with `tsconfig.strict.json`; replace ESLint config with `eslint.config.mjs`.
6. Add `app/error.tsx`, `loading.tsx`, `not-found.tsx`, `global-error.tsx`, `sitemap.ts`, `robots.ts`, `manifest.ts`, `opengraph-image.tsx`.
7. Add dev dependencies: `vitest`, `@testing-library/react`, `@playwright/test`, `@axe-core/playwright`, `eslint-plugin-jsx-a11y`, `eslint-plugin-boundaries` (optional), `zod`, `server-only`, `jose` (if using the cookie session pattern).
8. Copy `wow-verify/scripts/scan.py` -> `.wow/scan.py` and `browser_check.mjs` -> `.wow/browser_check.mjs`.
9. Write `README.md`, `ARCHITECTURE.md` (this layout), `SECURITY_NOTES.md` (entry-point table), `DESIGN_BRIEF.md`.
