---
name: wow-verify
description: Use to verify a Next.js/React site or web app the way a demanding human would - open it in a real browser, walk every route, state and interaction at phone/tablet/desktop sizes, take screenshots and critique them against a human-feel/wow rubric, scan the code for vibe-coded tells, accessibility, security and performance problems, attack the running app, and keep fixing until nothing is left. Use whenever the user says test, check, verify, QA, "does it look good", "make sure everything works", or before declaring any frontend done.
license: MIT
compatibility: Needs Node 20+ and Playwright (npm i -D playwright @axe-core/playwright; npx playwright install chromium) OR a browser tool available to the agent (Claude in Chrome / built-in browser). scan.py needs Python 3.9+ (stdlib only). Works in Claude Code and any Agent Skills client.
metadata:
  version: "1.1.0"
  author: BrainCoder3
---

# wow-verify - nothing is "done" until it has been seen, clicked and attacked

Code review cannot tell you whether a page is beautiful, whether the menu opens on a phone, or whether a form survives a double submit. **Open the real thing.**

## The verification stack (run all; each catches what the others miss)
1. **Static scan** - `python scripts/scan.py <project> --fail-on MEDIUM` (design tells, a11y, security, perf, code quality; score per category). Fast, run on every iteration.
2. **Machine browser pass** - `node scripts/browser_check.mjs --base-url http://localhost:3000 --crawl 40` against a production build (`next build && next start`): every route x 360/768/1280/1920 px, console/page/network errors, overflow, broken images, alt text, dead links, headings/landmarks, Tab-walk focus visibility, reduced-motion, CLS/LCP, CSP/headers, axe (WCAG 2.2 AA), full-page screenshots.
3. **Human-feel critique** - a *fresh* design-critic agent opens the screenshots (and the live page if it has a browser tool) and scores the rubric in [references/human-feel-rubric.md](references/human-feel-rubric.md) with concrete fixes. Never the same agent that built the page.
4. **Interaction walkthrough** - a QA agent drives the real UI through the matrix in [references/interaction-matrix.md](references/interaction-matrix.md): every nav link, menu, dialog, tab, accordion, carousel, form (valid/invalid/empty/double submit), theme toggle, copy button, search, filter, pagination, auth flow, error/empty/loading states, keyboard-only and touch emulation, zoom 200-400%, offline/slow network, back/forward, deep links, 404.
5. **Attack the running app** - red-team agent per [references/frontend-red-team.md](references/frontend-red-team.md): actions/handlers called directly, wrong user/role, XSS payloads in every field, open redirects, headers/CSP, cache isolation, leaked fields in HTML/RSC, secrets in bundles.
6. **Performance** - Lighthouse (mobile, throttled) for LCP/INP/CLS/TBT/weight; budgets in `wow-nextjs/references/quality-gates.md`.

## Browser tool options (pick what the environment gives you)
- **Claude in Chrome / built-in browser tools** (preferred for the critic and QA agents: they can look, click and read the DOM). Use screenshots at the four sizes, `read_page`/`find` for structure, console and network readers.
- **Playwright** (`browser_check.mjs`, `assets/e2e.spec.ts`) for repeatable automation and CI.
- If no browser is available, say so explicitly and list the visual/interaction checks you could NOT do; never claim "looks great".

## Rules learned from real runs
- **Test forms after a HARD page load** (`page.goto(url)`, fill, submit), not only after client-side navigation: framework-added hidden fields made every valid submission fail while demos and unit tests passed.
- **One port (and one build dir) per agent**; never run performance checks while other agents hammer the same server or the machine is loaded (LCP/TBT/INP were 2-7x slower and CLS spuriously high). Run the perf audit alone, on an idle host, and re-run if numbers look contaminated.
- **If the browser pane is hidden, screenshots time out**: use Playwright with the installed Chrome (`WOW_BROWSER_CHANNEL=chrome`) instead of waiting.
- **The critic must watch the signature animation frame by frame** (CDP animation events or screenshots every 150 ms from navigation start): a finished state in a screenshot proves nothing about the motion.
- Contrast must be MEASURED (computed colors, composited alpha), in both themes, for every token pair actually used.
- Budgets: JS per route has a framework floor (~120-145 KB gzip with Next 16 + React 19); state the floor in the brief rather than copying 80-100 KB targets from folklore, then spend the rest deliberately.

## Loop
scan -> fix -> build -> machine pass -> critique -> fix -> interaction walkthrough -> fix -> attack -> fix -> **repeat with fresh agents** until: scanner clean at MEDIUM, machine pass has no critical/serious, rubric >= 4/5 on every line, matrix complete with evidence, attacks all fail. Keep `.wow-build/LEDGER.md` (findings, owner, status, evidence screenshots) so progress survives context loss. Same failure three times -> change approach; two approach changes -> escalate with evidence.

## Report contract (every verifier)
```yaml
role: design-critic | qa-browser | red-team | a11y-perf
status: done | partial | blocked
summary: <3 sentences>
evidence: [screenshot paths, commands, report.json excerpts]
findings: [{id, severity: critical|serious|moderate|minor, where: "route/component@viewport", observed, expected, fix_hint}]
rubric: {first_impression: 1-5, hierarchy: 1-5, ...}   # critic only
not_verified: [what you could not check and why]
```

## References
- [references/human-feel-rubric.md](references/human-feel-rubric.md) - the wow/human rubric with anchors per score
- [references/interaction-matrix.md](references/interaction-matrix.md) - what to click, type and break
- [references/frontend-red-team.md](references/frontend-red-team.md) - frontend attack playbook
- Scripts: `scripts/scan.py`, `scripts/browser_check.mjs`; assets: `assets/playwright.config.ts`, `assets/e2e.spec.ts`, `assets/lighthouserc.json`
