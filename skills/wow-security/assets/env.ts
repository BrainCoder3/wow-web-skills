// lib/env.ts - validate environment at startup (fail closed). Server secrets never reach the client bundle.
import 'server-only'
import { z } from 'zod'

const serverSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'production']),
  DATABASE_URL: z.string().url(),
  SESSION_SECRET: z.string().min(32, 'SESSION_SECRET must be at least 32 random characters'),
  APP_ORIGIN: z.string().url(),                       // canonical public origin (metadataBase, sitemap, OG, canonical): REQUIRED in production, no localhost fallback
  TRUSTED_PROXY_COUNT: z.coerce.number().int().min(0).default(0), // proxies you control in front of Next.js (see client-ip.ts)
  ALLOWED_ORIGINS: z.string().optional(),
  RATE_LIMIT_REDIS_URL: z.string().url().optional(),  // required in production when running more than one instance
})

const parsed = serverSchema.safeParse(process.env)
if (!parsed.success) {
  // never print values, only which keys are wrong
  const keys = Object.keys(parsed.error.flatten().fieldErrors).join(', ')
  throw new Error(`Invalid environment: ${keys}`)
}
if (parsed.data.NODE_ENV === 'production' && !parsed.data.RATE_LIMIT_REDIS_URL) {
  console.warn('RATE_LIMIT_REDIS_URL missing: in-memory rate limiting is per instance only')
}

export const env = parsed.data

// Public values (safe for the browser) live in a SEPARATE module that only reads NEXT_PUBLIC_* keys.
