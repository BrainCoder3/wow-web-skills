// lib/safe-fetch.ts - server-side fetch of a URL influenced by users (SSRF defense). Allow-list first; resolve and block private ranges;
// no redirects; timeout; size cap. For high-risk cases ALSO pin the connection to the validated IP (undici Agent with a custom lookup).
import 'server-only'
import { lookup } from 'node:dns/promises'
import { isIP } from 'node:net'

const ALLOWED_HOSTS = new Set<string>([/* 'api.partner.example' */])
const MAX_BYTES = 1_000_000
const TIMEOUT_MS = 5_000

function isPrivate(ip: string): boolean {
  if (ip.includes(':')) {
    const l = ip.toLowerCase()
    return l === '::1' || l === '::' || l.startsWith('fe80') || l.startsWith('fc') || l.startsWith('fd') || l.startsWith('::ffff:') && isPrivate(l.slice(7))
  }
  const [a, b] = ip.split('.').map(Number)
  return a === 10 || a === 127 || a === 0 || (a === 169 && b === 254) || (a === 172 && b >= 16 && b <= 31) || (a === 192 && b === 168) || (a === 100 && b >= 64 && b <= 127) || a >= 224
}

export async function safeFetch(raw: string): Promise<{ status: number; body: Uint8Array }> {
  const url = new URL(raw)
  if (url.protocol !== 'https:') throw new Error('https only')
  if (url.username || url.password) throw new Error('credentials not allowed')
  if (!ALLOWED_HOSTS.has(url.hostname)) throw new Error('host not allowed')
  if (isIP(url.hostname) && isPrivate(url.hostname)) throw new Error('private address')
  const addresses = await lookup(url.hostname, { all: true })
  if (addresses.length === 0 || addresses.some((a) => isPrivate(a.address))) throw new Error('private address')

  const res = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(TIMEOUT_MS), headers: { 'user-agent': 'app-safe-fetch/1.0' } })
  const reader = res.body?.getReader()
  const chunks: Uint8Array[] = []
  let total = 0
  while (reader) {
    const { done, value } = await reader.read()
    if (done) break
    total += value.length
    if (total > MAX_BYTES) throw new Error('response too large')
    chunks.push(value)
  }
  return { status: res.status, body: Buffer.concat(chunks) }
}
// Residual: DNS rebinding between lookup() and fetch(). Pin the IP (custom dispatcher) when the host list is not fully trusted.
