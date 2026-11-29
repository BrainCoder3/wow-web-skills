// lib/rate-limit.ts - fixed-window limiter. In-memory = per instance (fine for dev/single node); use Redis in production
// (RATE_LIMIT_REDIS_URL) or Upstash/Arcjet. Also enforce limits at the edge/WAF; this is the application layer.
import 'server-only'

type Entry = { count: number; resetAt: number }
const memory = new Map<string, Entry>()

export async function rateLimit(key: string, max: number, windowSec: number): Promise<{ ok: boolean; remaining: number; resetAt: number }> {
  const now = Date.now()
  const entry = memory.get(key)
  if (!entry || entry.resetAt <= now) {
    const fresh = { count: 1, resetAt: now + windowSec * 1000 }
    memory.set(key, fresh)
    if (memory.size > 10_000) for (const [k, v] of memory) if (v.resetAt <= now) memory.delete(k) // bound memory
    return { ok: true, remaining: max - 1, resetAt: fresh.resetAt }
  }
  entry.count += 1
  return { ok: entry.count <= max, remaining: Math.max(0, max - entry.count), resetAt: entry.resetAt }
}
// Redis variant: INCR key; if result === 1 then EXPIRE key windowSec; compare with max (atomic via a Lua script or MULTI).
// Key by user id AND ip for login/signup so one attacker cannot lock a victim out (limit per (account, ip) + a high global per-account ceiling).
