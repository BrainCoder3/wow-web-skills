#!/usr/bin/env node
// browser_check.mjs - real-browser verification of a running site (default: your local build). Uses Playwright (Chromium).
//
//   npx playwright install chromium          # once (or set WOW_BROWSER_CHANNEL=chrome to use the installed Chrome)
//   node browser_check.mjs --base-url http://localhost:3000 [--routes /,/pricing] [--crawl 30] [--out .wow/report]
//        [--viewports 360x740,768x1024,1280x800,1920x1080] [--no-axe] [--safe-clicks] [--fail-on serious]
//
// For each route x viewport it records: console errors/warnings, page errors, failed/4xx/5xx requests, horizontal overflow,
// images without alt or broken, links with empty/# href, headings/landmarks, keyboard focus visibility (Tab walk),
// reduced-motion behaviour, LCP/CLS/long tasks, security headers, axe violations, and takes a full-page screenshot.
// It does NOT judge beauty: a design-critic agent must LOOK at the screenshots with the human-feel rubric.
// Exit codes: 0 = no blocking finding | 1 = blocking findings | 2 = usage/environment error.
import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const args = process.argv.slice(2)
const opt = (name, def) => { const i = args.indexOf(`--${name}`); return i >= 0 ? (args[i + 1]?.startsWith('--') || args[i + 1] === undefined ? true : args[i + 1]) : def }
const baseUrl = String(opt('base-url', 'http://localhost:3000')).replace(/\/$/, '')
const out = String(opt('out', '.wow/report'))
const viewports = String(opt('viewports', '360x740,768x1024,1280x800,1920x1080')).split(',').map((v) => { const [w, h] = v.split('x').map(Number); return { w, h } })
const crawlLimit = Number(opt('crawl', 0))
const useAxe = !args.includes('--no-axe')
const safeClicks = args.includes('--safe-clicks')
const failOn = String(opt('fail-on', 'serious'))
const explicitRoutes = opt('routes', '') === true ? '' : String(opt('routes', ''))

let chromium, AxeBuilder
try { ({ chromium } = await import('playwright')) } catch { console.error('Playwright is not installed: npm i -D playwright @axe-core/playwright && npx playwright install chromium'); process.exit(2) }
if (useAxe) { try { ({ default: AxeBuilder } = await import('@axe-core/playwright')) } catch { console.warn('axe-core/playwright missing: accessibility scan skipped (npm i -D @axe-core/playwright)') } }

mkdirSync(join(out, 'screens'), { recursive: true })
// WOW_BROWSER_CHANNEL=chrome|msedge uses the installed browser (no download); default is Playwright's bundled Chromium.
const channel = process.env.WOW_BROWSER_CHANNEL
const browser = await chromium.launch(channel ? { channel } : {})
const findings = []
const add = (severity, route, viewport, kind, detail) => findings.push({ severity, route, viewport, kind, detail })
const slug = (s) => s.replace(/[^a-z0-9]+/gi, '_').replace(/^_|_$/g, '') || 'home'

async function discoverRoutes() {
  const set = new Set(explicitRoutes ? explicitRoutes.split(',').map((r) => r.trim()).filter(Boolean) : ['/'])
  if (crawlLimit > 0) {
    const ctx = await browser.newContext(); const page = await ctx.newPage()
    const queue = [...set]; const seen = new Set()
    while (queue.length && seen.size < crawlLimit) {
      const route = queue.shift(); if (seen.has(route)) continue; seen.add(route)
      try { await page.goto(baseUrl + route, { waitUntil: 'networkidle', timeout: 30000 }) } catch { continue }
      const links = await page.$$eval('a[href]', (as) => as.map((a) => a.getAttribute('href')))
      for (const href of links) {
        if (!href || href.startsWith('#') || /^(mailto|tel|javascript):/i.test(href)) continue
        try { const u = new URL(href, baseUrl + route); if (u.origin === baseUrl && !/\.(png|jpe?g|svg|webp|pdf|zip|ico)$/i.test(u.pathname)) { const p = u.pathname; if (!seen.has(p)) queue.push(p); set.add(p) } } catch { /* ignore */ }
      }
    }
    await ctx.close()
  }
  return [...set].slice(0, Math.max(crawlLimit, set.size))
}

async function checkPage(route, vp, reducedMotion = false) {
  const tag = `${vp.w}x${vp.h}${reducedMotion ? ' reduced-motion' : ''}`
  const ctx = await browser.newContext({ viewport: { width: vp.w, height: vp.h }, reducedMotion: reducedMotion ? 'reduce' : 'no-preference', deviceScaleFactor: vp.w < 500 ? 2 : 1, isMobile: vp.w < 500, hasTouch: vp.w < 800 })
  const page = await ctx.newPage()
  const consoleMsgs = []; const failed = []
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) consoleMsgs.push({ type: m.type(), text: m.text().slice(0, 300) }) })
  page.on('pageerror', (e) => add('serious', route, tag, 'page-error', String(e).slice(0, 300)))
  page.on('requestfailed', (r) => failed.push(`${r.method()} ${r.url().slice(0, 140)} ${r.failure()?.errorText ?? ''}`))
  page.on('response', (r) => { if (r.status() >= 400 && r.url().startsWith(baseUrl)) failed.push(`${r.status()} ${r.url().slice(0, 140)}`) })
  await ctx.addInitScript(() => {
    window.__wow = { cls: 0, lcp: 0, longTasks: 0 }
    try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__wow.cls += e.value }).observe({ type: 'layout-shift', buffered: true }) } catch {}
    try { new PerformanceObserver((l) => { const es = l.getEntries(); window.__wow.lcp = es[es.length - 1].startTime }).observe({ type: 'largest-contentful-paint', buffered: true }) } catch {}
    try { new PerformanceObserver((l) => { window.__wow.longTasks += l.getEntries().length }).observe({ type: 'longtask', buffered: true }) } catch {}
  })
  let response
  try { response = await page.goto(baseUrl + route, { waitUntil: 'networkidle', timeout: 45000 }) } catch (e) { add('critical', route, tag, 'load', String(e).slice(0, 200)); await ctx.close(); return }
  if (!response || response.status() >= 400) add(response?.status() === 404 ? 'moderate' : 'critical', route, tag, 'http-status', String(response?.status()))
  await page.waitForTimeout(600)

  if (!reducedMotion) {
    // headers (first viewport only, to keep the report small)
    if (vp === viewports[0]) {
      const h = response.headers()
      for (const need of ['content-security-policy', 'x-content-type-options', 'referrer-policy']) if (!h[need]) add('moderate', route, tag, 'security-header-missing', need)
      if (baseUrl.startsWith('https') && !h['strict-transport-security']) add('moderate', route, tag, 'security-header-missing', 'strict-transport-security')
      if (!h['content-security-policy'] && !h['content-security-policy-report-only']) add('serious', route, tag, 'no-csp', 'no Content-Security-Policy header')
    }
    const dom = await page.evaluate(() => {
      const doc = document.documentElement
      const overflowX = doc.scrollWidth - doc.clientWidth
      const imgs = [...document.images].map((i) => ({ src: i.currentSrc || i.src, alt: i.getAttribute('alt'), ok: i.complete && i.naturalWidth > 0 }))
      const links = [...document.querySelectorAll('a')].map((a) => ({ href: a.getAttribute('href'), text: (a.textContent || '').trim().slice(0, 40), label: a.getAttribute('aria-label') }))
      const buttons = [...document.querySelectorAll('button')].filter((b) => !(b.textContent || '').trim() && !b.getAttribute('aria-label') && !b.getAttribute('aria-labelledby') && !b.getAttribute('title')).length
      const h1 = document.querySelectorAll('h1').length
      const landmarks = ['main', 'nav', 'header', 'footer'].filter((t) => document.querySelector(t) || document.querySelector(`[role=${t === 'header' ? 'banner' : t === 'footer' ? 'contentinfo' : t === 'nav' ? 'navigation' : t}]`))
      const small = [...document.querySelectorAll('a,button,input,select,textarea,[role=button]')].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (r.width < 24 || r.height < 24) && getComputedStyle(e).display !== 'inline' }).length
      const lang = doc.getAttribute('lang')
      const title = document.title
      const desc = document.querySelector('meta[name=description]')?.getAttribute('content') || ''
      const og = !!document.querySelector('meta[property="og:image"]')
      const fontsLoaded = [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family)
      const textLen = (document.body.innerText || '').trim().length
      const placeholders = /lorem ipsum|your company|john doe|feature one|acme/i.test(document.body.innerText || '')
      const anims = document.getAnimations().filter((a) => a.effect?.getTiming().iterations === Infinity).length
      return { overflowX, imgs, links, buttons, h1, landmarks, small, lang, title, desc, og, fontsLoaded, textLen, placeholders, anims, vw: innerWidth }
    })
    if (dom.overflowX > 1) add('serious', route, tag, 'horizontal-overflow', `${dom.overflowX}px wider than the viewport`)
    for (const i of dom.imgs) { if (!i.ok) add('serious', route, tag, 'broken-image', i.src.slice(0, 120)); if (i.alt === null) add('serious', route, tag, 'img-no-alt', i.src.slice(0, 120)) }
    for (const l of dom.links) { if (!l.href || l.href === '#' || l.href.startsWith('javascript:')) add('moderate', route, tag, 'dead-link', JSON.stringify(l)); if (!l.text && !l.label) add('moderate', route, tag, 'link-no-name', String(l.href)) }
    if (dom.buttons) add('serious', route, tag, 'button-no-name', `${dom.buttons} unnamed button(s)`)
    if (dom.h1 !== 1) add('moderate', route, tag, 'h1-count', `${dom.h1} <h1> elements`)
    if (!dom.landmarks.includes('main')) add('serious', route, tag, 'no-main-landmark', '')
    if (!dom.lang) add('serious', route, tag, 'no-lang', '')
    if (dom.small > 0 && vp.w < 500) add('minor', route, tag, 'small-touch-targets', `${dom.small} targets under 24x24 CSS px`)
    if (!dom.title || /create next app/i.test(dom.title)) add('serious', route, tag, 'bad-title', dom.title)
    if (vp === viewports[0] && (!dom.desc || !dom.og)) add('moderate', route, tag, 'seo-metadata', `description:${!!dom.desc} og:image:${dom.og}`)
    if (dom.placeholders) add('critical', route, tag, 'placeholder-copy', 'lorem/Acme/Your Company text visible')
    if (dom.textLen < 40) add('serious', route, tag, 'empty-page', `${dom.textLen} chars of text`)
    for (const m of consoleMsgs) add(m.type === 'error' ? 'serious' : 'minor', route, tag, `console-${m.type}`, m.text)
    for (const f of failed) add('serious', route, tag, 'failed-request', f)

    // keyboard: Tab walk and focus visibility
    const walk = []
    for (let i = 0; i < 25; i++) {
      await page.keyboard.press('Tab')
      const info = await page.evaluate(() => { const e = document.activeElement; if (!e || e === document.body) return null; const s = getComputedStyle(e); const r = e.getBoundingClientRect(); return { tag: e.tagName, text: (e.textContent || e.getAttribute('aria-label') || '').trim().slice(0, 30), outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0, shadow: s.boxShadow !== 'none', visible: r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight } })
      if (!info) break
      walk.push(info)
    }
    const noFocusStyle = walk.filter((w) => !w.outline && !w.shadow)
    if (walk.length === 0) add('serious', route, tag, 'no-focusable', 'Tab reaches nothing')
    if (noFocusStyle.length) add('serious', route, tag, 'focus-not-visible', `${noFocusStyle.length}/${walk.length} focused elements show no outline/ring, e.g. ${noFocusStyle[0].tag} "${noFocusStyle[0].text}"`)

    if (safeClicks) {
      const toggles = await page.$$('[aria-expanded], [role=tab], summary')
      for (const t of toggles.slice(0, 12)) { try { await t.click({ timeout: 1500 }) } catch { /* not clickable now */ } }
      await page.waitForTimeout(300)
    }

    const perf = await page.evaluate(() => window.__wow)
    if (perf.cls > 0.1) add('serious', route, tag, 'cls', perf.cls.toFixed(3))
    if (perf.lcp > 2500 && vp.w >= 1280) add('moderate', route, tag, 'lcp-slow-local', `${Math.round(perf.lcp)}ms (local, unthrottled: investigate)`)
    if (perf.longTasks > 5) add('minor', route, tag, 'long-tasks', String(perf.longTasks))

    if (AxeBuilder) {
      try {
        const res = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze()
        for (const v of res.violations) add(v.impact || 'moderate', route, tag, `axe:${v.id}`, `${v.help} (${v.nodes.length} node(s)) e.g. ${v.nodes[0]?.target?.join(' ')}`)
      } catch (e) { add('minor', route, tag, 'axe-error', String(e).slice(0, 160)) }
    }
  } else {
    const anims = await page.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect?.getTiming().iterations === Infinity).length)
    if (anims > 0) add('moderate', route, tag, 'motion-not-reduced', `${anims} infinite animation(s) still running under prefers-reduced-motion`)
  }
  await page.screenshot({ path: join(out, 'screens', `${slug(route)}_${vp.w}${reducedMotion ? '_rm' : ''}.png`), fullPage: true })
  await ctx.close()
}

const routes = await discoverRoutes()
console.log(`Checking ${routes.length} route(s) x ${viewports.length} viewport(s) on ${baseUrl}`)
for (const route of routes) {
  for (const vp of viewports) await checkPage(route, vp)
  await checkPage(route, viewports[Math.min(2, viewports.length - 1)], true)
}
await browser.close()

const order = { critical: 4, serious: 3, moderate: 2, minor: 1 }
const dedup = [...new Map(findings.map((f) => [`${f.severity}|${f.route}|${f.kind}|${f.detail}`.slice(0, 260), f])).values()].sort((a, b) => order[b.severity] - order[a.severity])
writeFileSync(join(out, 'report.json'), JSON.stringify({ baseUrl, routes, viewports, findings: dedup }, null, 2))
const counts = Object.fromEntries(['critical', 'serious', 'moderate', 'minor'].map((s) => [s, dedup.filter((f) => f.severity === s).length]))
for (const f of dedup.slice(0, 60)) console.log(`[${f.severity}] ${f.route} (${f.viewport}) ${f.kind}: ${f.detail}`)
console.log(`\nSummary: ${JSON.stringify(counts)}  screenshots: ${join(out, 'screens')}  report: ${join(out, 'report.json')}`)
console.log('Now LOOK at the screenshots with the human-feel rubric: this script cannot judge beauty.')
const threshold = failOn === 'critical' ? 4 : failOn === 'moderate' ? 2 : 3
process.exit(dedup.some((f) => order[f.severity] >= threshold) ? 1 : 0)
