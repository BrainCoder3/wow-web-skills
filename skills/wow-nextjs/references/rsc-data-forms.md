# Server/Client boundaries, data, forms

## When is `'use client'` justified?
State/effects, event handlers, browser APIs (localStorage for non-sensitive prefs, IntersectionObserver, media queries), third-party client libs. Everything else stays server. Keep client islands tiny and pass them serializable DTO props; children can be Server Components passed as `children`.

## Fetching
- Server Components `await` DAL functions directly; parallelize independent calls (`Promise.all`); stream slow parts behind `<Suspense>` with a skeleton that matches the final layout.
- `use cache` / `unstable_cache` / `fetch` cache: classify the audience first (public/user/tenant) - see `wow-security` (cache scoping). Tag and `revalidateTag` after mutations.
- Client fetching only for interactive, user-triggered or real-time data (TanStack Query/SWR) hitting authenticated route handlers.
- Never `useEffect(() => fetch(...))` for first-render data [PERF005].

## Forms and Server Actions
```tsx
'use client'
const [state, formAction, pending] = useActionState(createProject, { ok: false })
<form action={formAction} noValidate>
  <label htmlFor="name">Project name</label>
  <input id="name" name="name" aria-invalid={!!state.fields?.name} aria-describedby="name-err" required />
  <p id="name-err" role="alert">{state.fields?.name?.[0]}</p>
  <button disabled={pending}>{pending ? 'Creating...' : 'Create project'}</button>
</form>
```
- Progressive enhancement: forms work without JS where feasible (`action` + redirect), enhanced with pending/optimistic UI (`useOptimistic`, `useFormStatus`).
- Return typed results (`{ ok, data | error, fields }`), never throw raw errors to the UI; show field-level errors and a summary; keep user input on error.
- Public forms (contact/newsletter): honeypot + rate limit + schema + email validation + consent text; confirm success clearly.
- File uploads: dedicated route/action with size/type limits, magic-byte check, random names, private storage, signed URLs.

## Metadata, SEO, sharing
`generateMetadata` (title template, description, canonical, openGraph, twitter), `sitemap.ts`, `robots.ts`, JSON-LD script via `JSON.stringify` (safe) with nonce, `opengraph-image.tsx` per key route, `alternates.languages` for i18n, `<link rel=preload>` only for the LCP image if needed.

## i18n (if plausible)
`next-intl` or similar; messages in files; locale routing `/[locale]/...`; `lang`/`dir` on `<html>`; no concatenated strings; pluralization via ICU; test long German/short Chinese strings.

## Images, fonts, video
`next/image` with `sizes`; AVIF/WebP; explicit dimensions; `priority` for the LCP image only; `next/font` for all fonts; videos lazy with poster; SVG sprites or an icon library tree-shaken.

## Auth UX
Protected layouts redirect early (UX) while the DAL enforces; login preserves intent via validated `next`; session expiry handled with a graceful re-login dialog; logout clears cookies server-side.
