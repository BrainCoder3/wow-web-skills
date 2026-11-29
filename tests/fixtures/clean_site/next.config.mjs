const isDev = process.env.NODE_ENV === 'development'
const csp = `default-src 'self'; script-src 'self'${isDev ? " 'unsafe-eval'" : ''}; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'`
const nextConfig = {
  async headers() {
    return [{ source: '/(.*)', headers: [
      { key: 'Content-Security-Policy', value: csp },
      { key: 'X-Content-Type-Options', value: 'nosniff' },
      { key: 'Strict-Transport-Security', value: 'max-age=63072000; includeSubDomains' },
    ] }]
  },
  images: { remotePatterns: [{ protocol: 'https', hostname: 'images.example.org', pathname: '/team/**' }] },
}
export default nextConfig
