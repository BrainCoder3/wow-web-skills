# Verification swarm

Launch **in one batch** after each wave and at the end, as FRESH agents (no memory of building). Each gets its own port and a self-contained brief.

| Verifier | Opens / runs | Must produce |
|----------|--------------|--------------|
| design-critic | Screenshots (4 sizes, light/dark) from `browser_check.mjs` + live pages if a browser tool exists; `DESIGN_BRIEF.md` | Rubric scores with evidence, verdict, top-5 fixes, slop tells remaining |
| qa-browser | The running production build in a real browser | Interaction-matrix table with pass/fail + evidence per row; console/network errors; broken flows |
| a11y-perf-auditor | axe via Playwright, keyboard-only walkthroughs, zoom 200/400%, reduced motion, Lighthouse mobile, bundle analysis | Violations with selectors, budget pass/fail, fixes |
| security-reviewer | Code + config vs `wow-security/references/checklist.md`; entry-point inventory | Findings with file:line, fix hints; classification table |
| red-team | Running build, seed users A/B/admin | Reproducible attacks, what held, regression tests to add |
| scanner + machine pass | `scan.py`, `browser_check.mjs` | JSON reports in `.wow-build/reports/` |

## Acceptance rules
- Reports without evidence (screenshots, commands, request/response) are `partial` and re-run.
- A critic's "ship" needs >= 4/5 on every rubric line **and** specific praise/criticism naming elements.
- The lead personally opens the riskiest pages and the signature moment before accepting.
- Final acceptance uses agents that did not take part in the fix loop.
- If a verifier cannot run a check (no browser, no network), it lists it under `not_verified`; the lead decides whether to block release or document the gap for the user.
