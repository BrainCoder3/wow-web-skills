// app/layout.tsx - root layout (Server Component): fonts via next/font, tokens, skip link, landmarks, metadata, theme without flash.
import type { Metadata, Viewport } from 'next'
import { Fraunces, Instrument_Sans } from 'next/font/google'   // EXAMPLE pairing: choose from the art direction, not by default
import { headers } from 'next/headers'
import './globals.css'

const display = Fraunces({ subsets: ['latin'], variable: '--font-display-face', display: 'swap' })
const body = Instrument_Sans({ subsets: ['latin'], variable: '--font-body-face', display: 'swap' })

export const metadata: Metadata = {
  metadataBase: new URL(process.env.APP_ORIGIN ?? 'http://localhost:3000'),
  title: { default: 'REPLACE: specific page title', template: '%s | REPLACE brand' },
  description: 'REPLACE: one concrete sentence about what this is and for whom.',
  openGraph: { type: 'website', siteName: 'REPLACE brand' },
  twitter: { card: 'summary_large_image' },
  alternates: { canonical: '/' },
}
export const viewport: Viewport = { themeColor: [{ media: '(prefers-color-scheme: light)', color: '#ffffff' }, { media: '(prefers-color-scheme: dark)', color: '#111111' }], colorScheme: 'light dark' }

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const nonce = (await headers()).get('x-nonce') ?? undefined   // present when proxy.ts nonce CSP is used
  return (
    <html lang="en" className={`${display.variable} ${body.variable}`} suppressHydrationWarning>
      <head>
        {/* theme before paint: reads the stored preference, falls back to the system; carries the CSP nonce */}
        <script nonce={nonce} dangerouslySetInnerHTML={{ __html: `try{var t=localStorage.getItem('theme');if(t==='dark'||t==='light')document.documentElement.dataset.theme=t}catch(e){}` }} />
      </head>
      <body>
        <a href="#main" className="visually-hidden">Skip to content</a>
        {/* <Header /> */}
        <main id="main">{children}</main>
        {/* <Footer /> */}
      </body>
    </html>
  )
}
