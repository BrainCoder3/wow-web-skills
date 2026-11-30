// lib/rate-limit.ts - bounded fixed-window limiter. In-memory = per instance (dev/single node); use Redis/Upstash in production and ALSO enforce
// limits at the edge/WAF (body size, request rate, field count): parsing happens BEFORE any application limiter runs.
import 'server-only'

type Entry = { count: number; resetAt: number }
const MAX_KEYS = 5_000
const memory = new Map<string, Entry>() // insertion-ordered: the oldest key is evicted first (LRU-ish), memory stays bounded
let lastSweep = 0

function sweep(now: number) {
  if (now - lastSweep < 30_000) return // timer-like sweep: O(n) at most every 30 s, never per request
  lastSweep = now
  for (const [k, v] of memory) if (v.resetAt <= now) memory.delete(k)
}

export async function rateLimit(key: string, max: number, windowSec: number): Promise<{ ok: boolean; remaining: number; resetAt: number }> {
  const now = Date.now()
  sweep(now)
  const entry = memory.get(key)
  if (!entry || entry.resetAt <= now) {
    if (memory.size >= MAX_KEYS) memory.delete(memory.keys().next().value as string) // evict the oldest: attacker-chosen keys cannot grow memory
    const fresh = { count: 1, resetAt: now + windowSec * 1000 }
    memory.set(key, fresh)
    return { ok: true, remaining: max - 1, resetAt: fresh.resetAt }
  }
  entry.count += 1
  return { ok: entry.count <= max, remaining: Math.max(0, max - entry.count), resetAt: entry.resetAt }
}
// Key by (action + verified client IP) and add a low GLOBAL ceiling per action for when the IP is unknown. Per (account, ip) for logins so an attacker
// cannot lock a victim out. Test: 50k distinct keys keep memory.size <= MAX_KEYS and per-call time flat.
