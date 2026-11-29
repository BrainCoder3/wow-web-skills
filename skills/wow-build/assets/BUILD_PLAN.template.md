# BUILD PLAN - <project>

> Single source of truth with stable ids. Brief: DESIGN_BRIEF.md. Mode: greenfield | brownfield. Autonomous: yes/no. Created: <date>

## 1. Vision and scope
<what, for whom, the one outcome> | **Out of scope:** <list>

## 2. Requirements
| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| UX-001 | First impression: concept visible within 3 s on 360 and 1440 px (critic >= 4/5) | must | todo |
| UX-002 | Signature moment implemented, performant, with reduced-motion fallback | must | todo |
| FUN-001 | <functional requirement> | must | todo |
| A11Y-001 | WCAG 2.2 AA: axe zero serious, keyboard-only journeys, 200% zoom | must | todo |
| PERF-001 | LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 (throttled mobile) | must | todo |
| SEC-001 | Every Server Action/route handler authenticated, validated, object-authorized, rate-limited | must | todo |
| SEC-002 | CSP + security headers on all responses; no secrets/DTO leaks in HTML/RSC/bundles | must | todo |
| SEO-001 | Unique metadata, OG images, sitemap/robots, JSON-LD | should | todo |
### Acceptance criteria
**FUN-001** Given ..., when ..., then ...

## 3. Routes and states
| Route | Purpose | Auth | Data | States designed (loading/empty/error/success) |
|-------|---------|------|------|-----------------------------------------------|

## 4. Data, auth and integrations
<entities, DTOs, roles, provider choice, third parties with data sent and consent handling>

## 5. Server entry points (threat model)
| Entry point | Audience | Effects | Controls | Test |
|-------------|----------|---------|----------|------|

## 6. Slices and ownership
| Slice | Requirements | Depends on | Owns (paths) | Wave |
|-------|--------------|------------|--------------|------|
| platform | UX-001, SEC-002 | - | config, styles, layout, lib | 0 |

## 7. Budgets and gates
<JS per route, image weights, Lighthouse thresholds, scan threshold, test commands, ports for agents>

## 8. Assumptions, risks, open questions

## 9. Traceability
<generated at handoff>
