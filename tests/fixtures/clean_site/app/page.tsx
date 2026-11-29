import Link from 'next/link'
import Image from 'next/image'
export default function Home() {
  return (
    <main>
      <h1>Stoneware that remembers the hand that made it</h1>
      <p>Forty pieces a month, thrown and glazed by Camille in a Lyon studio. When they are gone, they are gone.</p>
      <Link href="/shop">See this month's pieces</Link>
      <Image src="/studio.jpg" alt="Camille trimming a bowl on the wheel" width={1200} height={800} priority />
    </main>
  )
}
