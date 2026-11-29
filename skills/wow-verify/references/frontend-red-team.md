# Frontend red-team playbook (local, disposable data only)

Target: a production build (`next build && next start`) on localhost with seed users A (user), B (user), Admin, and anonymous. Never attack anything that is not your own local instance.

1. **Recon**: sitemap/routes, `Next-Action` ids in the HTML/JS, API route list, `NEXT_PUBLIC_` values in the bundle, source maps present?, framework version vs known advisories, headers on `/`, an API route, a 404, a static asset.
2. **Server entry points (direct calls)**: for each Server Action and Route Handler - anonymous; user A against B's object ids (IDOR); wrong role; missing/forged/expired cookie; tampered body (extra keys, wrong types, huge, nested, unicode); method override; content-type confusion; replay; parallel duplicates (race).
3. **Proxy/middleware bypass**: odd path forms (`//`, `/./`, encoded, trailing slash, `/_next/data/...`, RSC headers), verify handler/DAL still deny.
4. **Data leakage**: fetch pages as each identity; diff HTML and RSC payload for foreign/private fields; search `.next/static` for secrets; check error pages for stack traces; check `Cache-Control` and cache isolation across identities.
5. **XSS/HTML injection**: payload set in every field and URL param that renders anywhere (profile, comments, search, error pages, metadata, JSON-LD, SVG upload names); stored/reflected/DOM; verify CSP blocks execution and `dangerouslySetInnerHTML` is absent or sanitized.
6. **Redirects/SSRF/URL sinks**: `?next=`, `redirect_uri`, image URLs, webhook URLs, link previews against evil hosts, `//evil`, `/\evil`, private IPs, metadata IP, DNS rebinding notes.
7. **Auth/session**: cookie flags, fixation (session id rotates on login), logout invalidates server-side, brute force/rate limits (per IP and per account), enumeration via timing/messages, password reset token reuse, OAuth state/redirect tampering.
8. **CSRF**: cross-origin POST (curl with foreign `Origin`) to route handlers and actions; SameSite behaviour; custom header requirement.
9. **Uploads**: polyglots, wrong magic bytes, oversize, path traversal names, SVG with script, content-type sniffing on download.
10. **Abuse/DoS-lite**: huge bodies (bodySizeLimit), deeply nested JSON, regex-heavy inputs, expensive search, unbounded lists/pagination, image optimizer abuse (`/_next/image?url=` with remote hosts).
11. **Clickjacking/embedding**: frame the page from another origin (should be blocked), `frame-ancestors`.
12. **Third parties**: list scripts/iframes loaded; what data they get; CSP allow-list exactness; SRI.

Report each success with a minimal reproducing request, the response, impact, and a regression test to add (`wow-security/references/security-tests.md`). List what held.
