import { defineConfig } from 'vitest/config';
import vue from '@vitejs/plugin-vue';
import ssl from '@vitejs/plugin-basic-ssl';
import { VitePWA } from 'vite-plugin-pwa';
import { traitsOfScores } from './scripts/traits';

export default defineConfig({
  base: './', // works from any folder: GitHub Pages, a USB stick, a sub-path
  plugins: [
    vue(),
    traitsOfScores(),
    // Sound at other speeds and the microphone need https, also inside the home network
    ...(process.env.BT_HTTPS ? [ssl({ name: 'backingtrainer' })] : []),
    VitePWA({
      registerType: 'prompt', // never reloads by itself: somebody may be playing
      injectRegister: false,
      includeAssets: ['icons/*'],
      workbox: {
        globPatterns: ['**/*.{js,mjs,css,html,woff2,svg,png,webp,wasm,mp3}'],
        globIgnores: ['content/**'],
        maximumFileSizeToCacheInBytes: 12_000_000,
      },
      manifest: {
        name: 'BackingTrainer',
        short_name: 'BackingTrainer',
        description: 'Practise reading the score with a real band behind you',
        lang: 'en',
        display: 'fullscreen',
        display_override: ['fullscreen', 'standalone'],
        orientation: 'any',
        start_url: './',
        background_color: '#0c2027',
        theme_color: '#0c2027',
        categories: ['music', 'education'],
        icons: [
          { src: 'icons/icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icons/icon-512.png', sizes: '512x512', type: 'image/png' },
          { src: 'icons/icon-maskable.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
        ],
      },
    }),
  ],
  worker: { format: 'es' },
  build: { target: 'es2022', chunkSizeWarningLimit: 9000 },
  test: { include: ['tests/*.test.ts'] },
});
