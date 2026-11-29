import 'server-only'
import { cookies } from 'next/headers'
export async function verifySession() {
  const token = (await cookies()).get('session')?.value
  if (!token) throw new Error('unauthenticated')
  return { userId: token.slice(0, 8) }
}
