import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import fs from 'node:fs';
import path from 'node:path';
import matter from 'gray-matter';
import { cleanPostHtml } from './src/lib/clean-post-html.mjs';

// Real "last changed" dates for the sitemap, taken from each post's own dates.
// Google ignores lastmod when every page claims to have changed today.
const lastmodByPath = new Map();
for (const section of ['blog', 'insights']) {
  const dir = path.join(process.cwd(), 'src/content', section);
  for (const file of fs.readdirSync(dir).filter((f) => f.endsWith('.md'))) {
    const { data } = matter(fs.readFileSync(path.join(dir, file), 'utf8'));
    const changed = new Date(data.updated_date ?? data.date ?? NaN);
    if (Number.isNaN(changed.getTime())) continue;
    lastmodByPath.set(`/${section}/${data.slug ?? file.replace(/\.md$/, '')}/`, changed.toISOString().split('T')[0]);
  }
}

export default defineConfig({
  site: 'https://hugheyllc.com',
  integrations: [
    sitemap({
      serialize(item) {
        const lastmod = lastmodByPath.get(new URL(item.url).pathname);
        if (lastmod) item.lastmod = lastmod;
        if (item.url === 'https://hugheyllc.com/') {
          item.changefreq = 'weekly';
          item.priority = 1.0;
        } else if (item.url.includes('/blog/') || item.url.includes('/insights/')) {
          item.changefreq = 'monthly';
          item.priority = 0.7;
        } else if (item.url.includes('/services/') || item.url.includes('/florida/')) {
          item.changefreq = 'monthly';
          item.priority = 0.8;
        } else {
          item.changefreq = 'monthly';
          item.priority = 0.6;
        }
        return item;
      },
      filter: (page) => {
        // Exclude utility/redirect/noindex pages from sitemap
        const exclude = [
          'https://hugheyllc.com/search/',
          'https://hugheyllc.com/privacy/',
          'https://hugheyllc.com/admin/',
          'https://hugheyllc.com/admin',
          // noindex pages — should not be in sitemap
          'https://hugheyllc.com/resources/playbook-download/',
          'https://hugheyllc.com/resources/playbook-download-reviewed/',
          // Terms/privacy already have canonical, not high-value for indexing
          'https://hugheyllc.com/terms/',
          'https://hugheyllc.com/privacy-policy/',
          // OAuth utility page — noindex, should not be in sitemap
          'https://hugheyllc.com/oauth/callback/',
          'https://hugheyllc.com/client-requests/',
          'https://hugheyllc.com/admin/client-requests/',
        ];
        return !exclude.includes(page) && !new URL(page).pathname.startsWith('/admin');
      },
    }),
  ],
  markdown: {
    rehypePlugins: [cleanPostHtml],
  },
  output: 'static',
  trailingSlash: 'always',
  build: {
    assets: 'assets',
  },
  image: {
    // Sharp-based image optimization (default)
    // No passthrough — Astro will optimize <Image> components
  },
  hooks: {
    "astro:build:done": async ({ dir }) => {
      // Copy generated sitemaps to public/ for production serving
      const fs = require('fs');
      const path = require('path');
      const distDir = dir.pathname;
      const publicDir = path.join(process.cwd(), 'public');
      
      try {
        const sitemapIndex = path.join(distDir, 'sitemap-index.xml');
        const sitemap0 = path.join(distDir, 'sitemap-0.xml');
        
        if (fs.existsSync(sitemapIndex)) {
          fs.copyFileSync(sitemapIndex, path.join(publicDir, 'sitemap-index.xml'));
          console.log('✓ Copied sitemap-index.xml to public/');
        }
        if (fs.existsSync(sitemap0)) {
          fs.copyFileSync(sitemap0, path.join(publicDir, 'sitemap-0.xml'));
          console.log('✓ Copied sitemap-0.xml to public/');
        }
      } catch (err) {
        console.error('⚠ Sitemap copy failed:', err.message);
      }
    },
  },
});
