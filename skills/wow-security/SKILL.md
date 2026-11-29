---
name: wow-security
description: Use when building, changing or reviewing a Next.js (App Router) application's security - authentication and sessions, Server Actions, route handlers, data access, forms, uploads, headers and CSP, environment variables, third-party scripts, dependencies - and whenever the user says secure, safe, hardened, "before production" or vibe coding. Applies the OWASP Next.js cheat sheet and Next.js data-security guidance: every server entry point treated as a public endpoint, a server-only data access layer, strict CSP, safe cookies, validated input, tested by attacking the running app.
license: MIT
compatibility: Next.js 15/16 App Router (Proxy = former middleware), React 19, TypeScript. Assets are copy-paste modules. Works in Claude Code and any Agent Skills client.
metadata:
  version: "1.0.0"
  author: BrainCoder3
  standards: "OWASP Next.js Security Cheat Sheet; Next.js Data Security and CSP guides; OWASP ASVS/Top 10 2021; CWE"
---

# wow-security - secure Next.js by construction, then prove it

Vibe-coded Next.js fails in predictable ways: authorization only in middleware/layout, Server Actions with no auth, secrets behind `NEXT_PUBLIC_`, whole database rows passed to Client Components, no CSP, tokens in localStorage, open redirects, unvalidated `fetch(url)`, `dangerouslySetInnerHTML`, caches that leak across users.

## Prime directives
1. **Every server entry point is a public endpoint**: Server Actions (client-callable POST), Route Handlers, Pages API routes, Draft Mode handlers, cache-revalidation handlers, Proxy-matched paths. Classify each (public / authenticated / service / webhook) and enforce controls *inside* it.
2. **Authorize at the data**, not at the router. A server-only **Data Access Layer** (`lib/dal`) authenticates, authorizes the exact object (ownership/tenant/role), validates, and returns minimal **DTOs**. Proxy/middleware, layouts and Client Components are optimistic UX filters, never the only line of defense (CVE-2025-29927 bypassed middleware-only auth).
3. **Validate everything** crossing a boundary with a schema (zod/valibot): action args, route inputs, search params, env at startup. Treat client-sent identity/tenant ids as selectors, not proof.
4. **Shrink what reaches the browser**: DTOs only; no ORM records, sessions or config into Client Components; `import 'server-only'` on secret/DB modules; `NEXT_PUBLIC_` only for intentionally public values.
5. **Strict CSP + headers** from day one (nonce- or hash-based; `unsafe-eval` only in dev), HSTS, `nosniff`, `frame-ancestors 'none'`, Referrer-Policy, Permissions-Policy.
6. **Cookies, not localStorage, for sessions**: httpOnly, Secure, SameSite=Lax/Strict, short-lived, rotated; CSRF handled (Server Actions compare Origin; keep `allowedOrigins` narrow; non-Action POSTs need tokens/SameSite).
7. **Audience-scoped caching**: never cache user/tenant-specific data in a shared cache; include verified audience dimensions in cache keys; authorize before returning cached protected data.
8. **Patch and pin**: supported Next.js release, lockfile committed, `npm audit`/Dependabot, no postinstall surprises; review every dependency you add.
9. **Test by attacking**: call actions/handlers directly (no UI), wrong user/tenant/role, tampered input, missing cookies; inspect rendered HTML, RSC payloads and action responses for leaked fields.
10. **No guarantees**: report what was checked, what was fixed, residual risk.

## Workflow
1. **Inventory** (scan + grep): actions, route handlers, loaders, proxy matchers, caches, rewrites/redirects, remote image patterns, third-party scripts, env vars. Write the classification table in `SECURITY_NOTES.md`.
2. **Scaffold the platform** from `assets/`: `proxy.ts` (CSP nonce), `next.config.security.mjs` (headers + image/source-map/Server Action config), `env.ts` (validated env), `dal.ts` + `session.ts` pattern, `safe-action.ts`, `rate-limit.ts`, `safe-redirect.ts`, `safe-fetch.ts`.
3. **Implement features through the DAL and the action wrapper**; never ad-hoc.
4. **Scan**: `python ../wow-verify/scripts/scan.py <project> --fail-on MEDIUM` (rules SEC001-SEC018); fix at the root.
5. **Attack**: `wow-verify` red-team protocol against the running app + tests from [references/security-tests.md](references/security-tests.md).
6. **Report** residual risks and manual follow-ups (WAF/rate limits at the edge, secret rotation, CSP report endpoint, dependency alerts).

## References
- [references/checklist.md](references/checklist.md) - the full checklist by surface
- [references/auth-sessions.md](references/auth-sessions.md) - session design, cookies, CSRF, password/OAuth/passkey choices
- [references/csp-headers.md](references/csp-headers.md) - nonce vs hash vs static CSP, exact header values, third-party scripts
- [references/security-tests.md](references/security-tests.md) - negative-path tests and the direct-call attack list
- Assets: `assets/proxy.ts`, `assets/next.config.security.mjs`, `assets/env.ts`, `assets/dal.ts`, `assets/safe-action.ts`, `assets/rate-limit.ts`, `assets/safe-redirect.ts`, `assets/safe-fetch.ts`
