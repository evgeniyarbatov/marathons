import { readFileSync } from 'node:fs'
import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

const coverageText = () => {
  const file = new URL('./public/coverage.json', import.meta.url)
  const coverage = JSON.parse(readFileSync(file, 'utf8'))
  const refreshed = new Intl.DateTimeFormat('en-GB', { dateStyle: 'long', timeZone: 'UTC' })
  return {
    results: coverage.Results.toLocaleString('en'),
    firstYear: coverage['First Year'],
    men: coverage.Slowest.Men,
    women: coverage.Slowest.Women,
    refreshed: refreshed.format(new Date(coverage.Refreshed)),
    refreshedIso: coverage.Refreshed,
  }
}

const fillPlaceholders = (template, file) => {
  const text = coverageText()
  return template.replace(/\{\{(\w+)\}\}/g, (_, key) => {
    if (!(key in text)) throw new Error(`Unknown placeholder in ${file}: ${key}`)
    return text[key]
  })
}

const fillCoverage = {
  name: 'fill-coverage',
  transformIndexHtml(html) {
    return fillPlaceholders(html, 'index.html')
  },
  generateBundle() {
    const template = readFileSync(new URL('./sitemap.xml', import.meta.url), 'utf8')
    this.emitFile({
      type: 'asset',
      fileName: 'sitemap.xml',
      source: fillPlaceholders(template, 'sitemap.xml'),
    })
  },
}

// https://vite.dev/config/
export default defineConfig({
  base: '/marathons/',
  plugins: [
    vue(),
    vueDevTools(),
    fillCoverage,
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
})
