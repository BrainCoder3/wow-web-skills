# Next.js security checklist (by surface)

Legend: scanner rule ids in brackets (`wow-verify/scripts/scan.py`).

## Entry points
- [ ] Inventory of every Server Action, Route Handler, API route, Draft Mode/revalidate handler, loader, proxy matcher, with audience + effect.
- [ ] **Server Actions**: wrapped by `safeAction` (auth context from the server, schema validation, object-level authorization, rate limit, minimal return) [SEC005]. Page-level auth does not protect them.
- [ ] **Route Handlers**: authenticated or intentionally public; mutating verbs validate with a schema and authorize the object; webhooks verify signatures with `timingSafeEqual` and a timestamp tolerance [SEC006].
- [ ] **Proxy/middleware** only for redirects/header injection/optimistic filtering; matcher reviewed; every protected path re-checked in the handler/DAL.
- [ ] No endpoint left public "because only the page calls it": if no external client needs it, call the DAL from the Server Component and delete the handler.
- [ ] **Hard-load test of every form**: Next.js adds hidden `$ACTION_*` inputs on hard page loads; a strict schema must ignore them (`assets/form-data.ts`) and a real-browser test must submit each form after `page.goto` [SEC020].
- [ ] **Body size**: `serverActions.bodySizeLimit` small (8kb default; parsing precedes any limiter) + edge/WAF limits on body size, field count and request rate.
- [ ] **Client IP**: never the leftmost `x-forwarded-for`; platform header or right-most trusted hop (`assets/client-ip.ts`); no shared 'unknown' bucket; global ceiling per action [SEC019].
- [ ] **Closed slug sets**: `dynamicParams = false` so unknown URLs are not rendered and cached forever [PERF007]; `APP_ORIGIN` required in production (no localhost fallback in sitemap/canonical/OG).
- [ ] Draft Mode enable handler authenticates the caller / validates a shared secret and the content id [CWE-862].
- [ ] Revalidation handlers (`revalidatePath/Tag`) authenticated, targets constrained.

## Data crossing to the browser
- [ ] DTOs: explicit field lists; select only needed columns.
- [ ] `import 'server-only'` in DAL, DB, secrets modules [SEC018]; React taint APIs optional defense in depth.
- [ ] `NEXT_PUBLIC_*` contains no secret/token/key [SEC002]; secrets validated at startup via `env.ts`.
- [ ] Server Action return values and RSC props contain only authorized fields; inspect the rendered HTML and RSC payload.
- [ ] No sensitive data in URLs/logs/analytics; errors don't leak stack traces (use `error.tsx` with digest only).

## Authentication and sessions
- [ ] Sessions in httpOnly + Secure + SameSite cookies; short TTL + rotation; server-side revocation list or stateless token with rotation [SEC015, SEC003].
- [ ] Password hashing (Argon2id/bcrypt/scrypt) if you own passwords; prefer a vetted provider (Auth.js, Clerk, WorkOS, Supabase Auth, passkeys) over hand-rolled.
- [ ] Rate-limit login/signup/reset/OTP per IP and per account; generic errors (no user enumeration); lockout alternatives; MFA for admins.
- [ ] Re-authentication for high-impact actions; session invalidated on password/role change.
- [ ] OAuth: PKCE, `state`, exact redirect URIs, validate `iss/aud`.

## Input, output, injection
- [ ] zod/valibot schema for every input; strict objects (reject unknown keys) to prevent mass assignment.
- [ ] Parameterized queries/ORM only; no string-built SQL/NoSQL/shell/paths.
- [ ] No `dangerouslySetInnerHTML` with user data; if rich text is needed sanitize server-side with a vetted library + CSP [SEC001]; no `eval/new Function/document.write` [SEC004].
- [ ] URL sinks (`href`, `src`, `redirect`) only allow `https:`/relative paths; open-redirect allow-list [SEC012]; `target=_blank` has `rel=noopener noreferrer` [SEC014].
- [ ] Server-side `fetch` of user-influenced URLs: allow-list hosts, resolve and reject private/link-local/loopback/metadata IPs, no redirects, timeout, size cap [SEC013] (`safe-fetch.ts`).
- [ ] Uploads: size/type allow-list by magic bytes, random names, store outside public/, scan if possible, serve with `Content-Disposition` and `nosniff`.

## Headers and transport
- [ ] CSP via `proxy.ts` nonce or hashes; `object-src 'none'`, `base-uri 'self'`, `frame-ancestors 'none'`, `form-action 'self'`; no `unsafe-eval` in production [SEC016, SEC007].
- [ ] HSTS (2 years, includeSubDomains, preload when ready), `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy` minimal, COOP/CORP where applicable.
- [ ] CORS: exact origins, no wildcard with credentials [SEC017].
- [ ] `productionBrowserSourceMaps` off [SEC008]; `images.remotePatterns` explicit, `dangerouslyAllowLocalIP` off [SEC009]; `serverActions.allowedOrigins` minimal.
- [ ] Production run via `next build` + `next start`/adapter, never `next dev`.

## Caching
- [ ] Audience classified per cache (public, tenant, user, permission set); keys include verified audience; no user data in shared caches/ISR/`getStaticProps` [OWASP]. `Cache-Control: private, no-store` on personalized responses.
- [ ] After role/tenant changes, invalidate or version keys.

## Third parties and supply chain
- [ ] Third-party scripts via `next/script` with nonce, `strategy="lazyOnload"`, minimal; SRI where static; CSP allow-list per host.
- [ ] Lockfile committed, `npm audit --omit=dev` clean or justified, Dependabot/Renovate, no unmaintained packages, review post-install scripts.
- [ ] Secrets only in the platform secret store; `.env*` ignored [SEC011]; rotate on leak; pre-commit secret scan.

## Logging and abuse
- [ ] Structured server logs with request id; never log tokens/passwords/PII; audit sensitive actions.
- [ ] Rate limits at the edge/WAF + app level for public actions (contact forms, newsletter, search); bot protection (honeypot, Turnstile/hCaptcha) with accessible fallbacks.
- [ ] `security.txt`, privacy/cookie consent honoring non-essential scripts (GDPR/ePrivacy).
