'use server'
import { z } from 'zod'
import { verifySession } from '@/lib/dal'
const schema = z.object({ id: z.string().uuid() })
export async function archiveItem(input: unknown) {
  const session = await verifySession()
  const { id } = schema.parse(input)
  return { ok: true, id, by: session.userId }
}
