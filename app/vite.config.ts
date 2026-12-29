import type { Plugin } from 'vite';
import { defineConfig } from 'vitest/config';
import vue from '@vitejs/plugin-vue';
import ssl from '@vitejs/plugin-basic-ssl';
import { VitePWA } from 'vite-plugin-pwa';
import { academy } from './scripts/academy';
import { traitsOfScores } from './scripts/traits';

/** What the page may do, as a net under everything else: whatever got in from a score or a library could run nothing nor call anybody.
 *  Libraries can be anywhere, but always on https; http only for whoever tries their own on this computer.
 *  Only in the build: the development server needs to put code of its own in the page. */
const POLICY = {
  'default-src': "'self'",
  'script-src': "'self' 'wasm-unsafe-eval' blob:", // the stretcher brings its worklet in a blob
  'style-src': "'self' 'unsafe-inline'",
  'font-src': "'self' data:", // the music font travels inside the drawings of Verovio
  'img-src': "'self' data: blob:",
  'media-src': "'self' blob:",
  'connect-src': "'self' https: http://localhost:* http://127.0.0.1:*",
  'object-src': "'none'",
  'base-uri': "'none'",
  'form-action': "'none'",
};
const policy: Plugin = {
  name: 'policy',
  apply: 'build',
  transformIndexHtml: () => [
    {
      tag: 'meta',
      attrs: {
        'http-equiv': 'Content-Security-Policy',
        content: Object.entries(POLICY)
          .map((x) => x.join(' '))
          .join('; '),
      },
      injectTo: 'head-prepend',
    },
  ],
};

/** A stylesheet in the head holds back the first drawing. After the splash screen, it only holds back what comes after it: the app. */
const styleLast: Plugin = {
  name: 'style-last',
  apply: 'build',
  enforce: 'post',
  transformIndexHtml: {
    order: 'post',
    handler(html) {
      const links = html.match(/ *<link rel="stylesheet"[^>]*>\n?/g) ?? [];
      return links
        .reduce((s, l) => s.replace(l, ''), html)
        .replace('<div id="app">', `${links.map((l) => l.trim()).join('')}\n    <div id="app">`);
    },
  },
};

export default defineConfig({
  base: './', // works from any folder: GitHub Pages, a USB stick, a sub-path
  plugins: [
    vue(),
    policy,
    styleLast,
    academy(),
    traitsOfScores(),
    // Sound at other speeds and the microphone need https, also inside the home network
    ...(process.env.BT_HTTPS ? [ssl({ name: 'tutti-academy' })] : []),
    VitePWA({
      registerType: 'prompt', // never reloads by itself: somebody may be playing
      injectRegister: false,
      includeAssets: ['icons/*'],
      workbox: {
        globPatterns: ['**/*.{js,mjs,css,html,woff2,svg,png,webp,wasm,mp3,wav,glb}'],
        globIgnores: ['content/**'],
        maximumFileSizeToCacheInBytes: 12_000_000,
        importScripts: ['remind.js'], // what it does when the browser wakes it up
      },
      manifest: {
        name: 'Tutti Academy',
        short_name: 'Tutti Academy',
        description: 'Choose your teacher, read the score, and the band plays with you',
        lang: 'en',
        display: 'fullscreen',
        display_override: ['fullscreen', 'standalone'],
        orientation: 'any',
        start_url: './',
        background_color: '#0f1424',
        theme_color: '#0f1424',
        categories: ['music', 'education'],
        icons: [
          { src: 'icons/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icons/icon-maskable.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
    }),
  ],
  define: { __BUILT__: JSON.stringify(new Date().toISOString()) }, // which version this is, in the settings
  worker: { format: 'es' },
  // Old tablets too: `core/older.ts` brings what is not syntax
  build: { target: ['chrome95', 'edge95', 'firefox114', 'safari15.4'], chunkSizeWarningLimit: 9000 },
  // The ear listens to whole recordings, and a computer with other things to do takes its time
  test: { include: ['tests/*.test.ts'], testTimeout: 30000 },
});
