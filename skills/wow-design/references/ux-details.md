# UX details and the polish checklist

The gap between "pretty" and "professional" lives here. Nothing below is optional for a release.

## Interaction states (every interactive element)
default, hover, focus-visible (>= 3:1, 2 px, offset), active/pressed, disabled (with reason), loading (inline spinner/skeleton, button keeps width), success, error (message tied with `aria-describedby`), selected/expanded (`aria-expanded/aria-current`), drag/over where relevant. Touch targets >= 44x44 CSS px (WCAG 2.2 AA minimum 24x24 with spacing).

## Forms
Visible labels (not placeholder-only); correct `type`, `autocomplete`, `inputmode`; inline validation on blur and on submit with an error summary focused on submit; preserve input on error; show password toggle; disable double-submit; progress for long uploads; confirm destructive actions (undo preferred); accessible date/select patterns; keyboard Enter submits; success message and next step. Honeypot + rate limit for public forms (see `wow-security`).

## Navigation and flow
Skip-to-content link; logical focus order; focus moves into dialogs and returns on close; `Esc` closes overlays; breadcrumbs for depth; back button never trapped; deep links work; preserve scroll position on back; loading indicators for route changes; prefetch likely routes; anchor targets offset by the sticky header.

## Feedback and resilience
Optimistic updates with rollback; toasts that don't block and are announced (`role="status"`); offline/slow-network message; retry buttons; timeouts surfaced; idempotent actions; skeletons matching final layout; no layout shift when data arrives.

## Edge content
Long names, long words (`overflow-wrap`), very large/small numbers, zero/one/many pluralisation, RTL, emoji, missing image, slow image, 200% zoom, text-only mode, high-contrast/forced-colors, print, no JavaScript (core content still readable where feasible), `prefers-reduced-motion`, `prefers-color-scheme`, `prefers-contrast`.

## Pages everyone forgets
404 (helpful, on-brand), 500/error boundary (apology + retry + support link + request id), maintenance, empty dashboards, first-run onboarding, email templates, terms/privacy/cookies (real), `robots.txt`, `sitemap.xml`, `manifest`, favicon set, OG images, `humans/security.txt`.

## Performance as UX
LCP image prioritised; fonts preloaded by `next/font`; no render-blocking third parties; JS per route minimal; interactions < 200 ms (INP); skeletons not spinners; image/video lazy-load below the fold; measure on a throttled mid-range phone profile.

## Accessibility pass (WCAG 2.2 AA, minimum)
Keyboard-only walkthrough of every flow; visible focus; heading outline (one h1); landmarks; names for icon buttons; form labels; contrast; reduced motion; zoom to 400% without loss; target size; no keyboard traps; error identification; consistent help; `lang` set; captions/transcripts; screen-reader spot checks (VoiceOver/NVDA) of the main flow; automated axe scan with zero serious/critical violations.

## Release checklist
- [ ] DESIGN_BRIEF decisions visible in the result (not default fonts/colors)
- [ ] Every route/state screenshotted at 360/768/1280/1920 and critiqued
- [ ] Human-feel rubric >= 4/5 on every line by a fresh critic
- [ ] Scanner: design/a11y/security/perf categories clean; no placeholders
- [ ] Every interaction implemented and exercised in a real browser (including the smallest: copy buttons, theme toggle, menu, forms, empty/error states)
- [ ] Lighthouse/CWV budgets met on throttled mobile; axe zero serious
- [ ] Security headers/CSP verified on the running app; actions/handlers attacked directly
