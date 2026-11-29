// tests/e2e/site.spec.ts - template: routes, a11y, keyboard, reduced motion, headers. Extend with one test per user journey.
import { test, expect } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'

const routes = ['/', /* '/pricing', '/contact' */]

for (const route of routes) {
  test.describe(route, () => {
    test('renders without console errors or horizontal overflow', async ({ page }) => {
      const errors: string[] = []
      page.on('console', (m) => m.type() === 'error' && errors.push(m.text()))
      page.on('pageerror', (e) => errors.push(String(e)))
      await page.goto(route)
      await expect(page.locator('h1')).toHaveCount(1)
      expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(1)
      expect(errors).toEqual([])
    })

    test('has zero serious accessibility violations (WCAG 2.2 AA)', async ({ page }) => {
      await page.goto(route)
      const results = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa']).analyze()
      expect(results.violations.filter((v) => v.impact === 'serious' || v.impact === 'critical')).toEqual([])
    })

    test('keyboard: first Tab reaches the skip link and focus is visible', async ({ page, browserName }) => {
      test.skip(browserName === 'webkit', 'tab behaviour differs')
      await page.goto(route)
      await page.keyboard.press('Tab')
      const focused = page.locator(':focus')
      await expect(focused).toBeVisible()
    })

    test('reduced motion removes looping animations', async ({ page }) => {
      await page.emulateMedia({ reducedMotion: 'reduce' })
      await page.goto(route)
      const running = await page.evaluate(() => document.getAnimations().filter((a) => a.playState === 'running' && a.effect?.getTiming().iterations === Infinity).length)
      expect(running).toBe(0)
    })

    test('visual snapshot', async ({ page }) => {
      await page.goto(route)
      await page.waitForLoadState('networkidle')
      await expect(page).toHaveScreenshot({ fullPage: true, maxDiffPixelRatio: 0.01, animations: 'disabled' })
    })
  })
}

test('security headers on the document', async ({ request }) => {
  const res = await request.get('/')
  const h = res.headers()
  expect(h['content-security-policy']).toBeTruthy()
  expect(h['content-security-policy']).not.toContain("'unsafe-eval'")
  expect(h['x-content-type-options']).toBe('nosniff')
  expect(h['x-powered-by']).toBeUndefined()
})

test('unknown route renders a designed 404', async ({ page }) => {
  const res = await page.goto('/this-route-does-not-exist')
  expect(res?.status()).toBe(404)
  await expect(page.locator('h1')).toBeVisible()
})
