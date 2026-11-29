// lib/safe-redirect.ts - never redirect to a user-supplied URL without validation (open redirect).
/** Returns a same-origin RELATIVE path, or the fallback. Rejects absolute URLs, protocol-relative, backslashes and control chars. */
export function safeRedirect(target: string | null | undefined, fallback = '/'): string {
  if (!target) return fallback
  if (!target.startsWith('/') || target.startsWith('//') || target.includes('\\') || /[\u0000-\u001f\u007f]/.test(target)) return fallback
  try {
    const url = new URL(target, 'http://placeholder.invalid')
    if (url.origin !== 'http://placeholder.invalid') return fallback
    return url.pathname + url.search + url.hash
  } catch {
    return fallback
  }
}
// Usage: redirect(safeRedirect(searchParams.next)). For absolute allow-listed destinations compare the parsed host against a fixed Set.
