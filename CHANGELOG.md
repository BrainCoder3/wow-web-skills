# Changelog

## [1.1.0] - 2026-11-30
### Changed (first full run on a real site: art direction, copy, 2 implementers, then a 4-verifier swarm)
- Scanner: 4 rules from real findings - `SEC019` (leftmost x-forwarded-for as identity), `SEC020` (FormData into a strict schema without removing the framework `$ACTION_*` fields: every valid form submission failed on hard page loads), `A11Y009` (skip link that never shows on focus), `PERF007` (`generateStaticParams` without `dynamicParams = false`).
- Assets: `client-ip.ts` (trusted client address), `form-data.ts` (`$ACTION_*` filter), bounded `rate-limit.ts`, `safe-action.ts` using both, `bodySizeLimit` 8kb, per-build `distDir`, `APP_ORIGIN`/`TRUSTED_PROXY_COUNT` in `env.ts`.
- Docs: hard-load form testing rule, one port and build dir per agent, perf audits on an idle host, frame-by-frame check of signature animations, measured contrast, framework JS floor (~120-145 KB gzip), hidden-pane screenshot timeouts.

## [1.0.0] - 2026-11-29
### Added
- Skills: `wow-build` (conductor), `wow-design`, `wow-nextjs`, `wow-security`, `wow-verify`.
- 8 agents: art director, copywriter, implementer, security reviewer, design critic, browser QA, red team, accessibility/performance auditor.
- `scan.py` (50 rules over design tells, accessibility, security, performance, code quality; score per category), `gates.py` (gates with stall detection), `browser_check.mjs` (Playwright real-browser pass with axe, screenshots, focus and reduced-motion checks).
- Assets: OKLCH design tokens, motion CSS, DESIGN_BRIEF and BUILD_PLAN templates, Next.js security platform modules (CSP nonce proxy, headers config, env validation, DAL, safe action wrapper, rate limit, safe redirect, safe fetch), strict tsconfig/eslint, Playwright/Lighthouse templates.
