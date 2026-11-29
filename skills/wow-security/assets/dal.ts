// lib/dal.ts - server-only Data Access Layer: authenticate, authorize the exact object, return minimal DTOs.
// Every protected read/write goes through here. Pages, layouts, actions and handlers never query the database directly.
import 'server-only'
import { cache } from 'react'
import { cookies } from 'next/headers'
import { redirect } from 'next/navigation'
import { jwtVerify } from 'jose'
import { env } from '@/lib/env'

const key = new TextEncoder().encode(env.SESSION_SECRET)

export type Session = { userId: string; role: 'user' | 'admin' }

/** Verifies the session cookie. Memoised per request. Throws a redirect for pages, an Error for actions/handlers via requireSession(). */
export const getSession = cache(async (): Promise<Session | null> => {
  const token = (await cookies()).get('__Host-session')?.value
  if (!token) return null
  try {
    const { payload } = await jwtVerify(token, key, { algorithms: ['HS256'] })
    if (typeof payload.sub !== 'string' || (payload.role !== 'user' && payload.role !== 'admin')) return null
    return { userId: payload.sub, role: payload.role }
  } catch {
    return null
  }
})

export async function requireSession(): Promise<Session> {
  const session = await getSession()
  if (!session) throw new AuthError('unauthenticated')
  return session
}

export async function requirePageSession(): Promise<Session> {
  const session = await getSession()
  if (!session) redirect('/login')
  return session
}

export async function requireRole(role: Session['role']): Promise<Session> {
  const session = await requireSession()
  if (session.role !== role && session.role !== 'admin') throw new AuthError('forbidden')
  return session
}

export class AuthError extends Error {
  constructor(public code: 'unauthenticated' | 'forbidden') {
    super(code)
  }
}

// ---- Example: object-level authorization lives IN the query, results are DTOs ----
// import { db } from '@/lib/db'
// export type ProjectDTO = { id: string; name: string }
// export async function getProject(id: string): Promise<ProjectDTO | null> {
//   const { userId } = await requireSession()
//   const row = await db.project.findFirst({ where: { id, ownerId: userId }, select: { id: true, name: true } })
//   return row ?? null          // 404 for "not yours" as well as "not found"
// }
