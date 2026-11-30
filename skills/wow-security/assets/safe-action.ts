// lib/safe-action.ts - every Server Action goes through this wrapper.
// A Server Action is a public POST endpoint: authenticate, validate, rate limit, authorize the object, return minimal data.
import 'server-only'
import { z } from 'zod'
import { requireSession, AuthError, type Session } from '@/lib/dal'
import { rateLimit } from '@/lib/rate-limit'
import { clientIp } from '@/lib/client-ip'
import { formDataToObject } from '@/lib/form-data'

type Ctx<Auth extends boolean> = { session: Auth extends true ? Session : Session | null; ip: string | null }
type Result<T> = { ok: true; data: T } | { ok: false; error: 'invalid' | 'unauthenticated' | 'forbidden' | 'rate_limited' | 'server'; fields?: Record<string, string[] | undefined> }

export function safeAction<S extends z.ZodTypeAny, T, Auth extends boolean = true>(opts: {
  schema: S
  auth?: Auth                                   // default true: public actions must opt out explicitly (auth: false)
  limit?: { key: string; max: number; windowSec: number }
  handler: (input: z.infer<S>, ctx: Ctx<Auth>) => Promise<T>   // must authorize the exact object (ownership/tenant) via the DAL
}) {
  return async (raw: unknown): Promise<Result<T>> => {
    try {
      const ip = await clientIp() // trusted source only (see client-ip.ts): never the leftmost x-forwarded-for
      const session = (opts.auth ?? true) ? await requireSession() : null
      if (opts.limit) {
        const id = `${opts.limit.key}:${session?.userId ?? ip ?? 'global'}` // unknown IP => one LOW global bucket, never a shared 'unknown' of unlimited size
        if (!(await rateLimit(id, opts.limit.max, opts.limit.windowSec)).ok) return { ok: false, error: 'rate_limited' }
      }
      const input = raw instanceof FormData ? formDataToObject(raw) : raw // drops framework $ACTION_* fields before the strict parse
      const parsed = opts.schema.safeParse(input)           // use z.strictObject(...) in schemas to reject unknown keys
      if (!parsed.success) return { ok: false, error: 'invalid', fields: parsed.error.flatten().fieldErrors as Record<string, string[]> }
      const data = await opts.handler(parsed.data, { session, ip } as Ctx<Auth>)
      return { ok: true, data }
    } catch (e) {
      if (e instanceof AuthError) return { ok: false, error: e.code }
      console.error('action failed', e instanceof Error ? e.name : 'unknown')   // never log inputs, tokens or PII
      return { ok: false, error: 'server' }
    }
  }
}

// Usage (actions/projects.ts):
// 'use server'
// export const renameProject = safeAction({
//   schema: z.strictObject({ id: z.string().uuid(), name: z.string().trim().min(1).max(80) }),
//   limit: { key: 'rename', max: 30, windowSec: 60 },
//   handler: async ({ id, name }, { session }) => updateOwnedProject(session.userId, id, name),   // DAL: where { id, ownerId }
// })
