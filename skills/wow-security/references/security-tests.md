# Security tests for a Next.js app

Test the controls by **calling entry points directly**, never through the UI. Use Vitest/Jest for unit/integration and Playwright's `request` fixture (or curl) against a locally running production build.

## Per Server Action / Route Handler
1. Anonymous call -> denied (401/redirect), no side effect.
2. Authenticated wrong-role -> denied.
3. Authenticated wrong-owner / wrong-tenant object id -> 404/403, and no data in the body.
4. Valid auth + tampered input (extra keys, wrong types, oversize, unicode, negative numbers) -> 400 with a generic error.
5. Replay/duplicate submit -> idempotent or rejected.
6. Rate limit threshold: Nth ok, N+1 429.
7. Response contains only the DTO fields (assert exact keys).

How to call a Server Action directly: obtain its action id from the rendered form/JS, POST with `Next-Action: <id>` header and the encoded body; or export the inner function and unit-test the wrapped action with a fake session. Test both: the wrapper (auth/validation) and the business logic.

## Rendering and leakage
- Fetch each page as anonymous and as user A; grep HTML and the RSC payload (`RSC: 1` header) for fields that must stay server-only (emails, tokens, internal ids, other users' data).
- Search the built client chunks (`.next/static`) for secrets: `grep -r "sk_live\|SECRET\|BEGIN PRIVATE" .next/static`.
- Check `NEXT_PUBLIC_` list in the build output.

## Proxy bypass
For protected route families, request an unmatched/odd path form (trailing slash, encoded characters, `/_next/data/...`, `RSC` headers) and prove the handler/DAL still denies.

## Headers
Assert CSP/HSTS/nosniff/frame-ancestors on `/`, an API route, a 404 and a static asset; assert nonce differs per request (nonce model); assert no `unsafe-eval` in production build.

## Cache isolation
Request protected route as user A (fills cache), then as user B and as anonymous with the same ids: B/anonymous must never see A's data; repeat after role/tenant change.

## Open redirect / SSRF / injection
- `?next=https://evil.example`, `//evil.example`, `/\evil.example` -> rejected or normalised to a safe path.
- Any URL-taking server feature against `http://169.254.169.254/`, `http://127.0.0.1`, `http://[::1]`, decimal/octal IPs, DNS names resolving to private IPs, redirects to private IPs -> blocked.
- XSS payloads (`"><img src=x onerror=alert(1)>`) in every user-controlled field rendered anywhere -> inert; CSP blocks inline execution.

## Dependencies
`npm audit --omit=dev`, `npm ls`, lockfile integrity; fail CI on high/critical without a written exception.

## Automation
Put these in `tests/security/*.test.ts` and run them in CI against `next build && next start`. Add the scanner (`scan.py --fail-on MEDIUM`) as a CI step.
