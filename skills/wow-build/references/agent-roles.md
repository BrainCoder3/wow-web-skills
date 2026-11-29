# Agent roles, briefs and contracts

Agents do not see the conversation: give each a self-contained brief.

## Brief skeleton
```text
ROLE: <role>.  PROJECT: <absolute path>.  EDIT ROOT: <worktree or project path>.  BRIEF: .wow-build/DESIGN_BRIEF.md  PLAN: .wow-build/BUILD_PLAN.md  LEDGER: .wow-build/LEDGER.md
GOAL: <one sentence>.  SCOPE: <routes/slices/requirement ids>.
YOU MAY EDIT ONLY: <paths>   (everything else read-only; never touch tokens/layout/config/proxy unless listed)
FOLLOW: skills wow-design, wow-nextjs, wow-security, wow-verify (read SKILL.md and the references you need).
COMMANDS: build: <cmd>  scan: python .wow/scan.py . --fail-on MEDIUM  browser: node .wow/browser_check.mjs --base-url <url> --routes <...>  (use ONLY port <n>)
RULES: local/disposable only; no commits/pushes/network calls/new dependencies unless listed; no weakening security; no placeholder content; no skipped tests.
REPORT: contract below; evidence = command + trimmed output or screenshot path; state what you did NOT verify.
```

## Report contract
```yaml
role: <role>
status: done | partial | blocked
summary: <3 sentences>
files_changed: [paths]
requirements_covered: [UX-001, SEC-002]
commands_run: [{cmd: "...", result: "trimmed"}]
evidence: [screenshots/paths]
findings: [{id, severity: critical|serious|moderate|minor, where, observed, expected, fix_hint}]
rubric: {...}            # critic only
not_verified: [...]
questions_for_lead: [...]    # blocking only
```

## Roles
1. **art-director** (`wow-art-director`): research references (browser), write `DESIGN_BRIEF.md`, tokens, type pairing, signature moment; later supervises polish rounds. Edits docs and `styles/tokens.css` only.
2. **copywriter** (`wow-copywriter`): writes real, specific copy and microcopy in the voice for every section/state; meta/OG; replaces any buzzword; produces `content/*.ts|md` or message files.
3. **implementer** (`wow-implementer`): builds one slice tests-first within owned paths (feature folder + route), applying wow-nextjs/wow-security/wow-design; runs scan/typecheck/lint/tests; screenshots its slice at 4 sizes before reporting.
4. **security-reviewer** (`wow-security-reviewer`): read-only; audits against `wow-security/references/checklist.md`; inventories entry points; reports exploitable findings.
5. **design-critic** (`wow-design-critic`): fresh eyes; opens real pages/screenshots; scores the rubric; top-5 fixes; verdict. Never reviews its own work.
6. **qa-browser** (`wow-qa-browser`): executes the interaction matrix in a real browser (tool or Playwright) with evidence; keyboard/touch/zoom/offline; reports pass/fail per row.
7. **red-team** (`wow-red-team`): attacks the running build per `frontend-red-team.md`; reproducible findings; local only.
8. **a11y-perf-auditor** (`wow-a11y-perf-auditor`): axe, keyboard-only journeys, screen-reader semantics, reflow/zoom, reduced motion, Lighthouse on throttled mobile, bundle analysis; budgets pass/fail.

## Parallelism and ownership
Writers in parallel only on disjoint paths; reviewers/verifiers read-only and parallel; one owner for tokens/layout/config; each server/browser agent gets its OWN port; fixers get the finding text + failing evidence + owned paths only.

## Fallback without an agent tool
Run roles sequentially yourself in order: art-director -> copywriter -> implementer(s) -> security-reviewer -> a11y-perf-auditor -> qa-browser -> red-team -> design-critic, switching hats explicitly; still use fresh-context discipline by re-reading only files and screenshots (not your memory of building them) when critiquing.
