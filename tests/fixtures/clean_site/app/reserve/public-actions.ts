'use server'
import { z } from 'zod'
import { headers } from 'next/headers'
const schema = z.strictObject({ email: z.string().email() })
export async function joinList(formData: FormData) {
  const raw = Object.fromEntries([...formData.entries()].filter(([key]) => !key.startsWith('$ACTION_')))
  const trusted = (await headers()).get('x-real-ip') ?? 'unknown'
  return { trusted, ok: schema.safeParse(raw).success }
}
