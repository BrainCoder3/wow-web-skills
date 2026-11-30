// lib/form-data.ts - turn FormData into a plain object for a STRICT zod schema.
// Next.js adds hidden framework inputs ($ACTION_REF_*, $ACTION_KEY, $ACTION_ID...) to forms rendered on a HARD page load (typed URL, reload,
// external link). z.strictObject rejects them as unknown keys, so every valid submission fails - while client-navigated forms still work, which
// is why unit tests and click-through demos miss it. Always filter them, and ALWAYS test each form after page.goto() in a real browser.
export function formDataToObject(formData: FormData): Record<string, FormDataEntryValue> {
  const out: Record<string, FormDataEntryValue> = {}
  for (const [key, value] of formData.entries()) {
    if (key.startsWith('$ACTION_') || key.startsWith('$ACTION')) continue // framework fields, never user input
    if (key in out) continue // keep the first value of a duplicated key; reject arrays explicitly in the schema if you need them
    out[key] = value
  }
  return out
}
// Regression test (both layers): (1) POST FormData that INCLUDES '$ACTION_KEY' with valid fields -> ok;
// (2) Playwright: page.goto('/contact'); fill; submit; expect the success message (hard load, no client navigation before).
