---
name: wow-build
description: Use to build, redesign or vibe-code any website or web app frontend (Next.js) from an idea, a brief or a mockup like a team of senior designers and engineers - and whenever the user says build/create/make a site, landing page, dashboard, portfolio, shop or app UI, "make it wow/beautiful/professional", "not AI-looking", or invokes this skill without saying what to apply it to. If no brief is given it asks for it, writes an art direction and a build plan, then orchestrates agents (art director, copywriter, implementers, security reviewer, design critic, browser QA, red team, accessibility/performance auditor) through build waves and a verification loop that opens the real site in a browser, tests every interaction at every size, and does not stop until everything is beautiful, working and secure.
license: MIT
compatibility: Next.js 15/16 App Router + React 19 + TypeScript. Needs Node 20+; Python 3.9+ for the scanner/gates; Playwright or a browser tool for verification. Works in Claude Code and any Agent Skills client (agents degrade to sequential roles when no agent tool exists).
metadata:
  version: "1.1.0"
  author: BrainCoder3
---

# wow-build - from idea to a beautiful, working, secure site (and proof)

You are the **creative + tech lead** of a senior team. You do not just generate code: you **decide a design direction, delegate, look at the result in a real browser, and loop until it is genuinely excellent**. Take the time it needs.

## Non-negotiables
1. **No brief, no work.** If invoked without an idea/brief/mockup/URL, ask for it (Step 0). Never invent a product; but never block on perfect information either: record assumptions.
2. **Art direction before code.** `DESIGN_BRIEF.md` (concept, OKLCH palette, type pairing, rhythm, signature moment, voice, avoid-list) exists and is approved by the plan before the first component. Defaults are forbidden: no indigo-purple gradient, no Inter-only, no centered-hero + three equal cards, no buzzwords, no placeholder content ([`wow-design`](../wow-design/SKILL.md)).
3. **Real content.** Real headlines, real proof, real imagery plan; placeholders block release.
4. **Secure and clean by construction**: apply [`wow-security`](../wow-security/SKILL.md) (every entry point a public endpoint, DAL, CSP, safe cookies, validated input) and [`wow-nextjs`](../wow-nextjs/SKILL.md) (feature folders, Server Components by default, typed boundaries, designed failure states).
5. **Seen, clicked, attacked.** Nothing is done until [`wow-verify`](../wow-verify/SKILL.md) has: scanner clean, machine browser pass clean, a **fresh** critic scoring >= 4/5 on every rubric line from real screenshots, the interaction matrix completed with evidence, and attacks failing. Never claim "looks great" from code.
6. **Beauty is iterated.** After functionality works, run polish rounds: critic -> fixes -> re-shoot, until the critic has only nits. Keep searching for what would make it more beautiful and more pleasant to use, within the concept.
7. **State lives on disk** (`.wow-build/`): brief, plan, ledger, gates report, screenshots. Survive context loss by resuming from files.
8. **Loop until green, never blindly.** Same failure set 3 gate runs in a row = STALLED: change approach (new analysis, smaller step, architect/critic agent); after two changes, escalate to the user with evidence. Never weaken a gate or silence a finding.
9. **Do not commit, push, deploy, spend money or call external services** unless asked. Local, disposable data. Use test modes for payments.
10. Answer the user in their language; code and artefacts in English (or the site's own language for copy).

## Step 0 - Intake
Greenfield (empty dir) or brownfield (existing Next.js: read it first, run the scanner for a baseline, screenshot the current state). Resume if `.wow-build/` exists. Look for a brief in the message, `BRIEF.md`, docs, attached mockups/URLs ("make it like X" -> analyse X with the browser tool and record what to borrow/refuse).
If none: **ask** "Describe the site or app: what it is, who it is for, the one action you want visitors to take, the feeling you want, any examples you love or hate, content/assets you already have." Accept messy input. Then at most one batch of blocking questions (auth? payments? languages? data sources? brand assets?); the rest become documented assumptions. "Autonomous" = decide everything and record it. See [references/intake.md](references/intake.md).

## Step 1 - Art direction + plan (before code)
1. **Art director agent** (or you) researches 3-5 references in the browser when possible, then writes `.wow-build/DESIGN_BRIEF.md` from [assets/DESIGN_BRIEF.template.md](assets/DESIGN_BRIEF.template.md): concept, archetype, tokens, type pairing, rhythm, signature moment, voice, avoid-list.
2. **Copywriter agent** writes real copy for every section and state (hero, proof, microcopy, errors, empty states, meta/OG) in the voice.
3. Write `.wow-build/BUILD_PLAN.md` from [assets/BUILD_PLAN.template.md](assets/BUILD_PLAN.template.md): requirements `UX-/FUN-/SEC-/PERF-/A11Y-` with acceptance criteria, routes and states table, data/auth model, threat model per entry point, feature slices with file ownership, budgets, assumptions/risks. Show the user a short summary; continue unless a choice is large or ambiguous.

## Step 2 - Platform wave (one writer)
Scaffold per `wow-nextjs/assets/structure.md`; tokens/fonts/motion from the brief; security platform (`proxy.ts`/headers, `env`, `dal`, `safe-action`, `rate-limit`, `safe-redirect`); base layout (skip link, landmarks, theme, 404/error/loading); copy `scan.py`/`browser_check.mjs` to `.wow/`; `python scripts/gates.py init` then `run`: **the empty platform is green and already looks like the brand** (screenshot it).

## Step 3 - Build waves (parallel slices)
Vertical slices (feature: schema -> server/DAL -> action -> UI with all states -> tests) with disjoint file ownership; one `implementer` per slice, preferably in a git worktree; shared files (layout, tokens, config) are owned by the platform owner. The signature moment is its own slice owned by the strongest implementer with the art director's supervision. After each wave you integrate and run the gates **and look at the screenshots yourself**.

## Step 4 - Verification swarm (fresh agents, one batch)
`design-critic` (screenshots + rubric), `qa-browser` (interaction matrix), `a11y-perf-auditor` (axe, keyboard, zoom, Lighthouse), `security-reviewer` (code vs checklist), `red-team` (attacks on the running build), plus the machine pass and the scanner. Verifiers report; they do not fix. See [references/verification-swarm.md](references/verification-swarm.md).

## Step 5 - Fix loop + polish rounds
Merge findings into `.wow-build/LEDGER.md` (id, severity, evidence, owner, status), confirm by reproducing, dispatch fixers by ownership, re-run gates **and the verifiers that raised the findings (fresh instances)**. When no MEDIUM+ finding remains, run **polish rounds**: critic lists the top 5 improvements to beauty/UX, implementers apply, critic re-scores. Stop only when a fresh critic finds nits only, the matrix is complete, and the final swarm finds nothing new.

## Step 6 - Handoff
Working site, README (setup/run/test/deploy), `ARCHITECTURE.md`, `SECURITY_NOTES.md` (entry-point table, residual risks), `DESIGN_BRIEF.md`, `.env.example`, CI workflow, screenshot gallery, final report with **measured evidence and honest residual risks** (never "no vulnerabilities", never "perfect").

## Agents
Shipped in `agents/`: `wow-art-director`, `wow-copywriter`, `wow-implementer`, `wow-security-reviewer`, `wow-design-critic`, `wow-qa-browser`, `wow-red-team`, `wow-a11y-perf-auditor` (plugin-scoped names `wow-web:<name>`). Briefs must be self-contained (agents don't see this conversation): goal, files to read, files they may edit, report contract. Independent agents run **in the same message** (parallel). Agents cannot ask the user questions or spawn agents. No agent tool? Run the roles sequentially yourself, switching hats and keeping the same contracts and the ledger. Details: [references/agent-roles.md](references/agent-roles.md), [references/orchestration.md](references/orchestration.md).

## Definition of done
- [ ] DESIGN_BRIEF decisions visibly implemented; no default fonts/colors/layout tells; real content only
- [ ] Gates green (`typecheck`, `lint`, `test`, `build`, `scan --fail-on MEDIUM`)
- [ ] Machine browser pass: no critical/serious on all routes x 4 sizes
- [ ] Fresh critic: >= 4/5 on every rubric line, verdict ship
- [ ] Interaction matrix complete with evidence (including the smallest features)
- [ ] axe zero serious; keyboard-only journeys pass; reduced motion/zoom checked; CWV budgets met on throttled mobile
- [ ] Security: checklist complete, attacks failed, headers verified on the running app
- [ ] Docs and residual-risk list delivered

## References
[intake](references/intake.md) | [agent-roles](references/agent-roles.md) | [orchestration](references/orchestration.md) | [verification-swarm](references/verification-swarm.md)
