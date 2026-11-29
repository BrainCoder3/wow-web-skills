# Authentication and sessions in Next.js

## Choose
1. **Managed provider** (Auth.js, Clerk, WorkOS, Supabase Auth, Better Auth, Firebase) for most products: fewer ways to get it wrong. Verify the session on the server in the DAL on *every* protected read/write.
2. **Passkeys/WebAuthn** as primary or additional factor where supported.
3. **Own credentials** only with: Argon2id/scrypt/bcrypt hashing, per-account+IP rate limiting, generic errors, secure reset tokens (single-use, short TTL, hashed at rest), email verification, MFA for privileged roles.

## Session cookie recipe
- Opaque random session id (>= 128 bits) stored server-side (DB/Redis) **or** a short-lived signed/encrypted token (JOSE, `jose` library) with rotation; both in an **httpOnly, Secure, SameSite=Lax** cookie (`__Host-` prefix, `Path=/`, no `Domain`).
- TTL: idle 30 min-24 h, absolute 7-30 days depending on risk; refresh by rotation; revoke on logout, password change, role change.
- Never store tokens in `localStorage`/`sessionStorage` [SEC003]; never put them in URLs or client-visible props.
- Set cookies only in Server Actions/Route Handlers with all flags [SEC015]:
```ts
(await cookies()).set('__Host-session', token, { httpOnly: true, secure: true, sameSite: 'lax', path: '/', maxAge: 60 * 60 * 24 * 7 })
```

## Verification pattern (DAL)
`verifySession()` reads the cookie, validates/decrypts, loads the user, `cache()`s per request, and **throws/redirects** when invalid. Every DAL function starts with it (`assets/dal.ts`). Layouts may call it for early redirects but are not trusted for protection.

## CSRF
- **Server Actions**: Next.js compares `Origin` to the host; keep `serverActions.allowedOrigins` narrow; make sure only trusted proxies set `Host/X-Forwarded-Host`.
- **Route Handlers** accepting cookies on unsafe methods: require a custom header or CSRF token + `SameSite=Lax/Strict`; reject cross-origin `Origin`/`Sec-Fetch-Site`.
- Never mutate state on `GET`.

## Authorization
Model roles/permissions explicitly (RBAC/ABAC); check **object ownership/tenant** in the DAL query itself (`where: { id, ownerId: session.userId }`); return 404 rather than 403 to avoid object enumeration where appropriate; deny by default; keep the policy in one module with unit tests.

## Account flows
Rate limit and generic responses for login/reset/signup; verify email before sensitive actions; notify on new device/password change; secure account deletion/export (GDPR); admin actions double-checked (re-auth, audit log).

## OAuth / SSO
Authorization Code + PKCE, `state` and `nonce`, exact redirect URIs, validate `iss/aud/exp`, link accounts only on verified emails, store provider tokens server-side only.
