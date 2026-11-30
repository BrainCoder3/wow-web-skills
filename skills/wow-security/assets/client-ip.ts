// lib/client-ip.ts - the client address for rate limiting and audit. NEVER trust the leftmost x-forwarded-for value: the client controls it
// (a spoofed header both bypasses limits and lets an attacker burn a victim's budget). Take the address from the platform header, or the
// right-most TRUSTED hop of x-forwarded-for (the entry appended by YOUR proxy), and never share an 'unknown' bucket.
import 'server-only'
import { headers } from 'next/headers'

const TRUSTED_PROXY_COUNT = Number(process.env.TRUSTED_PROXY_COUNT ?? '0') // proxies you control in front of Next.js (0 = none: ignore forwarded headers)

/** Platform headers set by the edge itself (not client-controllable when the app is only reachable through that edge). */
const PLATFORM_HEADERS = ['x-vercel-forwarded-for', 'cf-connecting-ip', 'fly-client-ip', 'x-real-ip'] as const

export async function clientIp(): Promise<string | null> {
  const h = await headers()
  if (TRUSTED_PROXY_COUNT > 0) {
    for (const name of PLATFORM_HEADERS) {
      const value = h.get(name)?.trim()
      if (value) return value
    }
    const hops = (h.get('x-forwarded-for') ?? '').split(',').map((s) => s.trim()).filter(Boolean)
    if (hops.length >= TRUSTED_PROXY_COUNT) return hops[hops.length - TRUSTED_PROXY_COUNT] ?? null // right-most trusted hop
  }
  return null // unknown: the caller must fail closed or key on something else, never on a shared literal 'unknown'
}
// Usage: const ip = await clientIp(); const key = ip ? `reserve:${ip}` : 'reserve:global'  (a low GLOBAL ceiling protects when the IP is unknown)
// Test: 6 valid calls with 6 different spoofed x-forwarded-for values must NOT all succeed when TRUSTED_PROXY_COUNT=0.
