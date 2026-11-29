# CSP and security headers for Next.js

## Pick the model (trade-offs are real)
| Model | How | Costs |
|-------|-----|-------|
| **Nonce-based (strict)** | `proxy.ts` generates a fresh nonce per request, sets `Content-Security-Policy` with `'nonce-...' 'strict-dynamic'`; Next.js applies it to framework scripts/styles/`<Script nonce>` | Every page must render dynamically: no static optimization/ISR, no PPR, no CDN caching of HTML without care. Use for apps with sensitive data/strict compliance. |
| **Hash/SRI (experimental)** | `experimental.sri` adds integrity hashes at build time; CSP `script-src 'self'` | Keeps static generation; experimental. |
| **Static, no nonce** | Header via `next.config` `headers()`: `script-src 'self' 'unsafe-inline'` | Weaker XSS protection (inline allowed) but fast and cacheable. Acceptable for content sites without user-generated HTML; still blocks foreign origins, framing, base-uri/object injection. |
Decide in the plan, record why. Never ship `'unsafe-eval'` in production (React needs it only in dev for debugging).

## Reference policy (nonce model, from the Next.js docs)
```
default-src 'self';
script-src 'self' 'nonce-<nonce>' 'strict-dynamic';
style-src 'self' 'nonce-<nonce>';
img-src 'self' blob: data:;
font-src 'self';
object-src 'none';
base-uri 'self';
form-action 'self';
frame-ancestors 'none';
upgrade-insecure-requests;
```
Add each third-party origin you really use (analytics, fonts, video) to the specific directive (`connect-src`, `img-src`, `frame-src`...), never `*`. Add `report-to`/`report-uri` to collect violations in staging, then enforce.

## Other headers (set in `next.config` `headers()` or the proxy)
- `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload` (preload only when ready)
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()` (enable only what you use)
- `Cross-Origin-Opener-Policy: same-origin`; `Cross-Origin-Resource-Policy: same-site` (if no cross-origin embedding needed)
- `X-Frame-Options: DENY` (legacy mirror of `frame-ancestors 'none'`)
- Remove `X-Powered-By` (`poweredByHeader: false`).

## Third-party scripts
Load with `next/script` (`strategy="afterInteractive"|"lazyOnload"`, `nonce`), only after consent for non-essential ones; prefer self-hosting; SRI for static files; review what each script can read (they run with full page privileges).

## Verify
`curl -sI https://localhost:3000/` (or the production URL) and in the browser console look for CSP violations; the scanner checks the config (SEC007, SEC016); the red-team agent confirms headers on HTML, JSON, error pages and static assets.
