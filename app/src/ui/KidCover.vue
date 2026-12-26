<script setup lang="ts">
import { computed } from 'vue';
import type { PieceCard } from '../core/types';
import { friend, seed } from '../core/friends';
/** The cover of a song in the children's mode: its friend in a meadow, with the first notes of the song in the air */
const p = defineProps<{ card: PieceCard; wide?: boolean }>();
const SKIES = [
    ['#8fd8ff', '#d8f5ff'],
    ['#ffd0a6', '#fff0c9'],
    ['#c9b8ff', '#ffe0f2'],
    ['#9be8d2', '#e8fbd9'],
    ['#ffb9cf', '#ffe9d6'],
    ['#a9c8ff', '#e6edff'],
  ],
  HILLS = [
    ['#8fd36a', '#6bbf55'],
    ['#a5da63', '#7cc24e'],
    ['#7fd49a', '#58bb80'],
  ],
  NIGHT = ['#2f3f8f', '#7f7fd8'],
  SNOW = ['#e9f4ff', '#cfe4fb'],
  TONES = ['#ff5d5d', '#ff9b38', '#ffd23f', '#5cc46a', '#3fa9f5', '#9b6bf2'];
const art = computed(() => {
  const c = p.card,
    h = seed(c.id),
    w = p.wide ? 640 : 300,
    raw = c.contour.length > 3 ? c.contour : [60, 64, 67, 64, 60],
    lo = Math.min(...raw),
    up = Math.max(1, Math.max(...raw) - lo),
    n = p.wide ? 10 : 7,
    snow = c.ambience === 'snow',
    night = c.ambience === 'stars';
  return {
    w,
    sky: night ? NIGHT : snow ? ['#9ccdf7', '#e3f3ff'] : SKIES[h % SKIES.length],
    hill: snow ? SNOW : HILLS[(h >>> 4) % HILLS.length],
    id: 'k' + c.id.replace(/\W/g, '') + (p.wide ? 'w' : ''),
    snow,
    night,
    notes: raw.slice(0, n).map((x, i) => ({
      x: p.wide
        ? w * (0.07 + 0.055 * i + (i > 4 ? 0.37 : 0))
        : w * (0.09 + (0.82 * i) / (Math.min(n, raw.length) - 1 || 1)),
      y: (p.wide ? 152 : 62) - ((x - lo) / up) * 34,
      c: TONES[(x + h) % TONES.length],
    })),
    dots: Array.from({ length: snow || night ? 22 : 9 }, (_, i) => {
      const a = seed(c.id + i);
      return {
        x: a % w,
        y: snow || night ? (a >>> 9) % 210 : 236 + ((a >>> 9) % 56),
        r: 2 + (a % 3),
        c: snow || night ? '#fff' : ['#fff', '#ffe14d', '#ff9ec4'][a % 3],
      };
    }),
  };
});
</script>
<template>
  <span class="kc" :class="{ wide }">
    <svg :viewBox="`0 0 ${art.w} 300`" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <defs>
        <linearGradient :id="art.id" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" :stop-color="art.sky[0]" />
          <stop offset=".8" :stop-color="art.sky[1]" />
        </linearGradient>
      </defs>
      <rect :width="art.w" height="300" :fill="`url(#${art.id})`" />
      <g fill="#fff" :opacity="art.night ? 0.16 : 0.75">
        <path
          :transform="`translate(${art.w * 0.04} 118)`"
          d="M12 34a14 14 0 0 1 2-28 20 20 0 0 1 37-3 16 16 0 0 1 17 31z"
        />
        <path
          :transform="`translate(${art.w * 0.74} 142) scale(.8)`"
          d="M12 34a14 14 0 0 1 2-28 20 20 0 0 1 37-3 16 16 0 0 1 17 31z"
        />
      </g>
      <path :fill="art.hill[0]" :d="`M0 300V226Q${art.w * 0.22} 176 ${art.w * 0.5} 220T${art.w} 212V300z`" />
      <path :fill="art.hill[1]" :d="`M0 300V262Q${art.w * 0.3} 226 ${art.w * 0.62} 254T${art.w} 246V300z`" />
      <circle v-for="(d, i) in art.dots" :key="i" :cx="d.x" :cy="d.y" :r="d.r" :fill="d.c" />
      <g
        v-for="(n, i) in art.notes"
        :key="'n' + i"
        :fill="n.c"
        stroke="#fff"
        stroke-width="3"
        paint-order="stroke"
      >
        <path :d="`M${n.x + 5} ${n.y - 2}v-24l10 6v6l-6-3.600v16z`" />
        <ellipse :cx="n.x" :cy="n.y" rx="9" ry="7" :transform="`rotate(-20 ${n.x} ${n.y})`" />
      </g>
      <ellipse :cx="art.w / 2" cy="268" rx="66" ry="11" fill="#1b3a2a" opacity=".22" />
    </svg>
    <img :src="friend(card.id)" alt="" width="208" height="208" draggable="false" />
  </span>
</template>
<style scoped>
.kc {
  position: relative;
  display: block;
  width: 100%;
  height: 100%;
  overflow: hidden;
}
svg {
  display: block;
  width: 100%;
  height: 100%;
}
img {
  position: absolute;
  left: 50%;
  bottom: 9%;
  width: 60%;
  height: auto;
  transform: translateX(-50%);
}
.wide img {
  width: auto;
  height: 58%;
  bottom: 11%;
}
</style>
