# Orchestration protocol

## State on disk (`.wow-build/`)
`DESIGN_BRIEF.md`, `BUILD_PLAN.md` (requirement ids, routes/states, threat model, slices, ownership), `LEDGER.md` (findings, decisions, ownership, iteration log), `gates.json` + `gates-report.json`, `screens/` (before/after per iteration), `reports/` (verifier reports persisted by the lead). Generated files are git-ignored by `gates.py init`.

## Waves
0. Platform (tokens, fonts, layout, security base, boundaries, CI) - one writer. Gate: green + on-brand screenshot.
1. Shared UI primitives (Button, Input, Dialog, Toast, Skeleton, Card variants) - one writer or few with disjoint files; states complete; Storybook-like test page optional.
2. Feature slices in parallel (worktrees: `git worktree add ../<name>-<slice>` or the agent tool's isolation); integrate -> gates -> look.
3. Signature moment + motion layer (after content exists).
4. Polish: copy pass, imagery, empty/error states, 404, OG images, metadata.
5. Verification swarm; fix loop; polish rounds; final fresh swarm.

## Gates (`scripts/gates.py`)
`init` detects the package manager and scripts and writes `.wow-build/gates.json`; `run` executes: typecheck, lint, unit tests, build, scan (`--fail-on MEDIUM`), optional browser pass (needs a running server; the gate starts `next start` on a free port), optional e2e. Output: pass/fail per gate with tails; exit 1 on required failure; exit 3 on STALL (same failing set 3 runs).

## Ledger discipline
One row per finding: `ID | Sev | Source | Where | Evidence (screenshot/log) | Owner | Status | Test`. Close only with evidence from a fresh verification. Decisions table records why (so context loss does not reopen settled choices). Iteration log: what changed, gates result, failing set, next hypothesis.

## Stall rule
Same failing set 3 times -> change strategy (smaller step, different approach, architect/critic consult). After two strategy changes without progress -> stop and ask the user with evidence (what was tried, what blocks).

## Failure modes seen in practice (and the fix)
| Symptom | Cause | Fix |
|---------|-------|-----|
| Everything compiles but looks default | Tokens/fonts not wired (class names not using variables) | Critic compares rendered computed styles vs brief; scanner DSG001/003/013 |
| Layout fine on desktop, broken on phone | Only checked at 1280 | Machine pass at 360/768; critic reviews mobile first |
| Beautiful but `'use client'` everywhere | Agents add it to silence errors | Scanner PERF003; review boundaries |
| Security "done" but only middleware checks | Auth in proxy only | SEC005/006 + direct-call tests |
| Agents' servers collide | Same port | One port per agent in the brief |
| Verifier says "looks great" without evidence | No screenshots | Report contract requires evidence; reject reports without it |
| Critic anchored on builder's intent | Same agent / shared context | Always a fresh agent for critique and final acceptance |
| Parallel `next build` fail with 'another build is running' / EBUSY | Same `.next` dir | `NEXT_DIST_DIR=.next-<agent>` per agent (next.config `distDir`), one port each; delete a stale lock dir; a build takes minutes on a loaded machine |
| `npm install` hangs or leaves `node_modules/.bin` empty | Interrupted/slow install | Run it in the background to completion once, then verify `node_modules/.bin/next` exists before agents start building |
| Perf numbers swing 2-7x between runs | Other agents/browsers loading the machine | Run the perf audit alone; keep best-of-N and flag contamination |
| Playwright can't run | Browsers not installed / sandbox | Use the browser tool; else list unverified checks honestly |
