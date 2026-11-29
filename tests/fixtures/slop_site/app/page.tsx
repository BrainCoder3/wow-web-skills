'use client'
import moment from 'moment'
import { useEffect, useState } from 'react'
export default function Home() {
  const [data, setData] = useState<any>(null)
  useEffect(() => { fetch('/api/data').then(r => r.json()).then(setData) }, [])
  console.log('render')
  return (
    <main className="bg-gradient-to-r from-indigo-500 to-purple-600">
      <h1 className="bg-clip-text text-transparent bg-gradient-to-r from-blue-500 to-purple-500">Build the future of work</h1>
      <p>Our seamless, robust, cutting-edge platform lets you unlock the full potential of your team. In today's fast-paced world, you need an all-in-one platform.</p>
      <h2>🚀 Supercharge your workflow</h2>
      <div className="grid md:grid-cols-3 gap-6">
        <Card title="Feature One" />
        <Card title="Feature Two" />
        <Card title="Feature Three" />
      </div>
      <img src="https://picsum.photos/400" />
      <div onClick={() => alert('hi')}>Click me</div>
      <a href="http://example-site.com" target="_blank">Visit</a>
      <div dangerouslySetInnerHTML={{ __html: data?.html }} />
      <button><svg viewBox="0 0 1 1"></svg></button>
      <p>Lorem ipsum dolor sit amet — consectetur — adipiscing — elit — sed do — eiusmod.</p>
      <span>{moment().format()}</span>
    </main>
  )
}
function Card({ title }: { title: string }) { return <div className="rounded-2xl shadow-lg">{title}</div> }
