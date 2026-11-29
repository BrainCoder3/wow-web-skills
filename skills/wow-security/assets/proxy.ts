// proxy.ts (Next.js 16+; name it middleware.ts on Next 15). CSP with a per-request nonce + optimistic redirects.
// NOT an authorization layer: every protected operation re-checks in the DAL / handler.
import { NextResponse, type NextRequest } from 'next/server'

const isDev = process.env.NODE_ENV === 'development'

function buildCsp(nonce: string): string {
  const directives = [
    `default-src 'self'`,
    `script-src 'self' 'nonce-${nonce}' 'strict-dynamic'${isDev ? " 'unsafe-eval'" : ''}`, // unsafe-eval ONLY in dev (React debugging)
    `style-src 'self' 'nonce-${nonce}'`,
    `img-src 'self' blob: data:`,                // add exact image hosts here if you use them
    `font-src 'self'`,
    `connect-src 'self'`,                        // add your API / analytics origins explicitly, never '*'
    `object-src 'none'`,
    `base-uri 'self'`,
    `form-action 'self'`,
    `frame-ancestors 'none'`,
    `upgrade-insecure-requests`,
  ]
  return directives.join('; ')
}

export function proxy(request: NextRequest) {
  const nonce = Buffer.from(crypto.randomUUID()).toString('base64')
  const csp = buildCsp(nonce)

  // Optimistic gate only: a cookie's presence is not authentication.
  if (request.nextUrl.pathname.startsWith('/app') && !request.cookies.has('__Host-session')) {
    const url = new URL('/login', request.url)
    url.searchParams.set('next', request.nextUrl.pathname) // validated again with safeRedirect() on the login page
    return NextResponse.redirect(url)
  }

  const requestHeaders = new Headers(request.headers)
  requestHeaders.set('x-nonce', nonce)
  requestHeaders.set('Content-Security-Policy', csp)

  const response = NextResponse.next({ request: { headers: requestHeaders } })
  response.headers.set('Content-Security-Policy', csp)
  return response
}

export const config = {
  matcher: [
    {
      // skip static assets and prefetches that do not need the header
      source: '/((?!api|_next/static|_next/image|favicon.ico|.*\\.(?:png|jpg|jpeg|svg|webp|avif|ico|woff2?)$).*)',
      missing: [
        { type: 'header', key: 'next-router-prefetch' },
        { type: 'header', key: 'purpose', value: 'prefetch' },
      ],
    },
  ],
}
// Nonce CSP requires dynamic rendering: in pages that would otherwise be static add `await connection()` from 'next/server'.
// Static content sites can skip the nonce and use next.config.security.mjs (no 'strict-dynamic', 'unsafe-inline' for scripts is weaker).
