import { z } from 'zod'
import { verifySession } from '@/lib/dal'
const schema = z.object({ name: z.string().min(1).max(80) })
export async function POST(req: Request) {
  await verifySession()
  const body = schema.safeParse(await req.json())
  if (!body.success) return Response.json({ error: 'invalid' }, { status: 400 })
  return Response.json({ ok: true })
}
