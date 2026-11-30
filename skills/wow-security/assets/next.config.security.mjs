// next.config.mjs fragment: security-relevant configuration. Merge into your config.
// Treat this file as security code (OWASP Next.js cheat sheet): hosts/origins from an allow-list, fail closed.
const isDev = process.env.NODE_ENV === 'development'

// Static (non-nonce) CSP: use ONLY if you do not use proxy.ts nonces. Stronger: assets/proxy.ts.
const staticCsp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${isDev ? " 'unsafe-eval'" : ''}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' blob: data:",
  "font-src 'self'",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  'upgrade-insecure-requests',
].join('; ')

const securityHeaders = [
  { key: 'X-Content-Type-Options', value: 'nosniff' },
  { key: 'X-Frame-Options', value: 'DENY' },
  { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
  { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains' }, // add '; preload' only when ready
  { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=(), payment=(), usb=()' },
  { key: 'Cross-Origin-Opener-Policy', value: 'same-origin' },
  // { key: 'Content-Security-Policy', value: staticCsp },   // enable when NOT using the nonce proxy
]

const allowedOrigins = (process.env.ALLOWED_ORIGINS ?? '').split(',').map((s) => s.trim()).filter(Boolean)
if (!isDev && allowedOrigins.length === 0) {
  // fail closed in production when the public origin is not configured
  console.warn('ALLOWED_ORIGINS is empty: Server Actions will accept only the same origin')
}

/** @type {import('next').NextConfig} */
const nextConfig = {
  distDir: process.env.NEXT_DIST_DIR || '.next', // parallel agents/builds use separate dirs (concurrent builds in one dir lock/corrupt each other)
  poweredByHeader: false,
  productionBrowserSourceMaps: false,        // do not publish original sources
  reactStrictMode: true,
  async headers() {
    return [{ source: '/:path*', headers: securityHeaders }]
  },
  images: {
    // explicit hosts only; never '**' and never dangerouslyAllowLocalIP
    remotePatterns: [
      // { protocol: 'https', hostname: 'images.example.org', pathname: '/team/**' },
    ],
    dangerouslyAllowLocalIP: false,
  },
  experimental: {
    serverActions: {
      // only trusted application/proxy origins; the same-origin case needs no entry
      allowedOrigins,
      bodySizeLimit: '8kb',                 // body parsing happens BEFORE any limiter: keep it tiny (a 100 KB multipart with hundreds of fields stalled the event loop); raise only for upload actions, deliberately
    },
  },
}

export default nextConfig
