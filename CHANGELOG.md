# Changelog

## [1.0.0] - 2026-11-29
### Added
- Skills: `wow-build` (conductor), `wow-design`, `wow-nextjs`, `wow-security`, `wow-verify`.
- 8 agents: art director, copywriter, implementer, security reviewer, design critic, browser QA, red team, accessibility/performance auditor.
- `scan.py` (46 rules over design tells, accessibility, security, performance, code quality; score per category), `gates.py` (gates with stall detection), `browser_check.mjs` (Playwright real-browser pass with axe, screenshots, focus and reduced-motion checks).
- Assets: OKLCH design tokens, motion CSS, DESIGN_BRIEF and BUILD_PLAN templates, Next.js security platform modules (CSP nonce proxy, headers config, env validation, DAL, safe action wrapper, rate limit, safe redirect, safe fetch), strict tsconfig/eslint, Playwright/Lighthouse templates.
