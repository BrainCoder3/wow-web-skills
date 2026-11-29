import type { Metadata } from 'next'
import { Fraunces, Instrument_Sans } from 'next/font/google'
import './globals.css'
const display = Fraunces({ subsets: ['latin'], variable: '--font-display' })
const body = Instrument_Sans({ subsets: ['latin'], variable: '--font-body' })
export const metadata: Metadata = {
  title: 'Maison Aube | Small-batch ceramics from Lyon',
  description: 'Hand-thrown stoneware, glazed in our Lyon studio. Ships in 5 days.',
  openGraph: { images: ['/og.png'] },
}
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (<html lang="en" className={`${display.variable} ${body.variable}`}><body>{children}</body></html>)
}
