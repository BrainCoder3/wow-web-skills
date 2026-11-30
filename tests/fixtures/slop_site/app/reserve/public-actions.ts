'use server'
import { z } from 'zod'
import { headers } from 'next/headers'
const schema = z.strictObject({ email: z.string().email() })
export async function joinList(formData: FormData) {
  const ip = (await headers()).get('x-forwarded-for')?.split(',')[0] ?? 'unknown'
  const raw = Object.fromEntries(formData)
  return { ip, ok: schema.safeParse(raw).success }
}
