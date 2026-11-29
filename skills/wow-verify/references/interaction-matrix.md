# Interaction matrix: click, type and break everything

For every route, at 360 px touch emulation AND 1280 px mouse, record pass/fail with a screenshot or console/network excerpt. "I didn't try it" is not a pass.

## Global
- [ ] Logo -> home; every nav/footer link goes where its label says (no 404, no `#`); active state correct; skip link works (Tab first).
- [ ] Mobile menu: opens/closes (button, Esc, outside click, link click), focus trapped inside, scroll locked, focus returns; resize across breakpoints keeps state sane.
- [ ] Theme toggle (light/dark/system): persists across reload, no flash, contrast OK in both.
- [ ] Language switch (if any), cookie banner (decline works and non-essential scripts stay off), newsletter, search (empty, results, no results, special characters), command palette.
- [ ] Scroll: anchor links offset by sticky header; sticky elements don't cover content; back-to-top; smooth scroll respects reduced motion.
- [ ] Browser back/forward, reload on any route, deep link to any state, share URL, open in new tab, 404 route, trailing slash/case variants.
- [ ] Keyboard only: reach every control, logical order, visible focus, Enter/Space activate, Esc closes, arrow keys in tabs/menus, no trap.
- [ ] Zoom 200% and 400%, text-only enlargement, narrow 320 px, landscape phone, high-contrast/forced colors, reduced motion, dark mode.
- [ ] Network: slow 3G (skeletons, no layout shift), offline (friendly message), failed API (error state with retry), long request (pending state, no double fire).
- [ ] Print preview of key pages.

## Components
- **Buttons/links**: hover/focus/active/disabled/loading; double click does not double submit.
- **Forms**: empty submit; invalid each field; boundary lengths; paste; autofill; unicode/emoji/RTL; very long text; double submit; error summary focus; success state; preserved input after error; Enter to submit; mobile keyboard type correct.
- **Dialogs/drawers/popovers/tooltips/toasts**: open/close all ways, focus management, stacking, scroll lock, screen-reader name, toast announcement and timing.
- **Tabs/accordions/carousels**: keyboard model, ARIA state, autoplay pause, swipe on touch, deep link to an item.
- **Tables/lists**: sort, filter, paginate (first/last/out of range), empty, loading, many rows, long cells, row actions by keyboard.
- **Media**: images lazy-load, correct crop per breakpoint, video poster/controls/captions, no autoplay audio.
- **Auth flows**: sign-up, verification, login (wrong password message generic), logout (session really gone: back button), reset, session expiry mid-action, role differences.
- **Payments/destructive**: confirmation, idempotency, undo, receipts, error recovery (use test mode only).
- **Copy/share buttons**: clipboard success/failure feedback.
- **Animations**: signature moment plays once, can be skipped, static fallback with reduced motion, no jank at 4x CPU slowdown.

## Evidence format
`route | viewport | action | expected | observed | pass/fail | screenshot/log`. Failures become ledger items with owner and re-test date.
