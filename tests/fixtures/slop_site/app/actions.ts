'use server'
import { cookies } from 'next/headers'
export async function deleteAccount(id: string) {
  const c = await cookies()
  c.set('x', id)
  localStorage.setItem('token', id)
  eval('1+1')
}
