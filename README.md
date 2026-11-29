# wow-web-skills

> Build Next.js sites that **don't look vibe-coded**: distinctive design, clean architecture, serious security - verified by agents that open the real site, click everything and attack it.

AI builders converge on the same look (indigo-purple gradient, Inter, centered hero, three equal cards, fade-in everywhere, buzzword copy). Visitors judge a site in ~50 ms, so that sameness costs trust before anyone reads a word. This plugin makes an AI team **decide a design direction first, write real content, build with senior-level architecture and security, then prove the result in a browser** before saying it is done.

## What you get
| Skill | Purpose |
|-------|---------|
| `wow-build` | The conductor. No brief? it asks. Writes an art direction + plan, runs build waves with agents, a verification swarm and a fix/polish loop until a fresh critic is satisfied. |
| `wow-design` | The "wow" playbook: anti-slop rules (14 tells), archetypes, OKLCH tokens, type pairings, motion, copy and imagery, UX details, a release checklist. |
| `wow-nextjs` | Architecture and quality bar: feature folders, Server Components by default, typed boundaries, designed failure states, SEO, budgets, strict config. |
| `wow-security` | OWASP Next.js cheat sheet applied: every entry point a public endpoint, server-only DAL, strict CSP (proxy nonce), safe cookies, validated input, SSRF/redirect guards, tests that call actions directly. |
| `wow-verify` | Static scanner (score), real-browser pass (4 viewports, axe, console/network, focus, reduced motion, screenshots), human-feel rubric, interaction matrix, red-team playbook. |

Agents (`agents/`): art director, copywriter, implementer, security reviewer, design critic, browser QA, red team, accessibility/performance auditor.

## Install
```text
/plugin marketplace add BrainCoder3/wow-web-skills
/plugin install wow-web@wow-web-skills
```
Then just ask: *"Use wow-build to make a site for ..."* (or `/wow-web:wow-build`). With no brief it asks for one. For verification you need Node 20+ and either a browser tool (Claude in Chrome / built-in browser) or Playwright:
```bash
npm i -D playwright @axe-core/playwright && npx playwright install chromium
```
Scanner only (Python 3.9+, stdlib): `python skills/wow-verify/scripts/scan.py <next-project> --fail-on MEDIUM`.

## How a run goes
1. **Intake**: your idea (or a site you like) -> assumptions recorded.
2. **Art direction + plan**: `DESIGN_BRIEF.md` (concept, palette, type, rhythm, signature moment, voice, avoid-list), real copy, requirements and a threat model.
3. **Build waves**: platform (tokens, fonts, security base) -> parallel feature slices -> signature moment -> polish.
4. **Verification swarm** (fresh agents): design critic scores screenshots with a rubric, QA walks the interaction matrix, a11y/perf auditor, security reviewer, red team.
5. **Fix + polish loop** until: gates green, no critical/serious findings, critic >= 4/5 on every line, matrix complete, attacks fail.
6. **Handoff**: site, docs, evidence, residual risks.

## Honest limits
- A scanner finds *tells*, not taste; the critic needs a real browser or screenshots, otherwise it says what it could not verify.
- No tool guarantees "no vulnerabilities"; reports list what was checked, fixed and what remains.
- Design rules reflect 2026 practitioner consensus (see `skills/wow-design/references/sources.md`); taste is partly subjective.
- Pair with the [`drf-secure`](https://github.com/BrainCoder3/drf-secure-skills) kit when the backend is Django REST Framework.

## Development
`python -m unittest discover -s tests` (scanner, gates). MIT licensed. See `CONTRIBUTING.md`.
