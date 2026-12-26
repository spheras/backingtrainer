<script setup lang="ts">
import { computed, ref } from 'vue';
import type { PieceCard } from '../core/types';
import { figure } from '../core/portraits';
import { useNear } from './near';
/** Every cover is drawn from its own piece: the hills are the melody, and its first notes hang in the sky. The picture made for it, or whoever wrote it if there is a portrait, stands before the sun, in the colours of the piece. */
const p = defineProps<{
  card: PieceCard;
  wide?: boolean;
  /** to be drawn at once: it is in sight from the beginning */ now?: boolean;
}>();
const blank = ref<HTMLElement>(),
  near = useNear(blank, p.now || p.wide);
const id = computed(() => 'c' + p.card.id.replace(/\W/g, '') + (p.wide ? 'w' : ''));
const W = computed(() => (p.wide ? 640 : 300));
const who = computed(() => figure(p.card));
/** From black to white, through the colours of the piece: one table for each channel */
const tint = computed(() => {
  const c = p.card.palette.map((h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255)),
    mix = (a: number, b: number, k: number) => a + (b - a) * k;
  return [0, 1, 2].map((i) =>
    [c[0][i] * 0.55, mix(c[0][i], c[1][i], 0.62), mix(c[1][i], c[2][i], 0.62), mix(c[2][i], 1, 0.45)]
      .map((x) => x.toFixed(3))
      .join(' '),
  );
});
function rng(s: string) {
  let h = 2166136261;
  for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619);
  return () => {
    h = Math.imul(h ^ (h >>> 15), 2246822507);
    h = Math.imul(h ^ (h >>> 13), 3266489909);
    h ^= h >>> 16;
    return (h >>> 0) / 4294967296;
  };
}
const art = computed(() => {
  const c = p.card,
    r = rng(c.id),
    w = W.value,
    raw = c.contour.length > 3 ? c.contour : [60, 64, 67, 64, 60],
    lo = Math.min(...raw),
    hi = Math.max(...raw),
    k = raw.map((x) => (x - lo) / Math.max(1, hi - lo));
  const at = (a: number[], x: number) => {
    const f = (((x % 1) + 1) % 1) * (a.length - 1),
      i = Math.floor(f);
    const t = f - i,
      e = t * t * (3 - 2 * t);
    return a[i] + (a[Math.min(a.length - 1, i + 1)] - a[i]) * e;
  };
  const hill = (base: number, amp: number, from: number, span: number) => {
    const n = p.wide ? 22 : 12;
    let d = `M0 300V${(base - amp * at(k, from)).toFixed(1)}`;
    let px = 0,
      py = base - amp * at(k, from);
    for (let i = 1; i <= n; i++) {
      const x = (w * i) / n,
        y = base - amp * at(k, from + (span * i) / n);
      d += `C${(px + x) / 2} ${py.toFixed(1)} ${(px + x) / 2} ${y.toFixed(1)} ${x} ${y.toFixed(1)}`;
      px = x;
      py = y;
    }
    return d + 'V300Z';
  };
  const man = !!who.value,
    n = p.wide ? (man ? 9 : 16) : 9,
    notes = k.slice(0, n).map((y, i) => ({
      x: w * (0.1 + ((man && p.wide ? 0.42 : 0.8) * i) / (n - 1)),
      y: man && !p.wide ? 286 - y * 26 : p.wide ? 132 - y * 48 : 118 - y * 66,
      r: 3.2 + 2.6 * ((i * 7) % 3 === 0 ? 1 : 0),
    }));
  const night = ['stars', 'snow', 'fireflies'].includes(c.ambience);
  const dots = Array.from({ length: night ? (p.wide ? 60 : 34) : p.wide ? 26 : 14 }, () => ({
    x: r() * w,
    y: r() * (night ? 210 : 280),
    r: 0.7 + r() * (c.ambience === 'bubbles' ? 5 : c.ambience === 'snow' ? 2.4 : 1.6),
    o: 0.25 + r() * 0.6,
  }));
  const size = p.wide ? 236 : 300,
    x = p.wide ? 372 : -8 + 16 * r(),
    y = p.wide ? 62 : 4; // the wide one loses its top and its bottom on most screens
  return {
    x,
    y,
    size,
    hills: [
      hill(212, 58, 0.55, 0.45),
      hill(246, 60, 0.25, 0.5),
      man && !p.wide ? hill(292, 40, 0, 0.42) : hill(man ? 290 : 286, man ? 30 : 66, 0, 0.42),
    ],
    notes,
    dots,
    sun: man
      ? { x: x + size / 2, y: y + size * 0.4 - 60, r: size * 0.35 }
      : { x: w * (0.22 + 0.56 * r()), y: 74 + r() * 50, r: 30 + r() * 20 },
    line: notes.map((n, i) => `${i ? 'L' : 'M'}${n.x.toFixed(1)} ${n.y.toFixed(1)}`).join(''),
  };
});
</script>
<template>
  <i
    v-if="!near"
    ref="blank"
    class="blank"
    :style="{
      background: `linear-gradient(${card.palette[0]}, ${card.palette[1]} 78%, ${card.palette[2]})`,
    }"
  /><svg
    v-else
    :viewBox="`0 0 ${W} 300`"
    :preserveAspectRatio="wide && who ? 'xMaxYMid slice' : 'xMidYMid slice'"
    aria-hidden="true"
  >
    <defs>
      <linearGradient :id="id" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" :stop-color="card.palette[0]" />
        <stop offset=".78" :stop-color="card.palette[1]" />
        <stop offset="1" :stop-color="card.palette[2]" />
      </linearGradient>
      <radialGradient :id="id + 's'">
        <stop offset="0" :stop-color="card.palette[2]" stop-opacity=".65" />
        <stop offset="1" :stop-color="card.palette[2]" stop-opacity="0" />
      </radialGradient>
      <filter v-if="who" :id="id + 't'" color-interpolation-filters="sRGB" x="0" y="0" width="1" height="1">
        <feComponentTransfer>
          <feFuncR type="table" :tableValues="tint[0]" />
          <feFuncG type="table" :tableValues="tint[1]" />
          <feFuncB type="table" :tableValues="tint[2]" />
        </feComponentTransfer>
      </filter>
    </defs>
    <rect :width="W" height="300" :fill="`url(#${id})`" />
    <circle :cx="art.sun.x" :cy="art.sun.y + 60" :r="art.sun.r * (who ? 2 : 3.4)" :fill="`url(#${id}s)`" />
    <circle
      :cx="art.sun.x"
      :cy="art.sun.y + 60"
      :r="art.sun.r"
      :fill="card.palette[2]"
      :opacity="who ? 0.55 : 1"
    />
    <circle v-for="(d, i) in art.dots" :key="i" :cx="d.x" :cy="d.y" :r="d.r" fill="#fff" :opacity="d.o" />
    <path :d="art.hills[0]" :fill="card.palette[1]" />
    <path :d="art.hills[0]" :fill="card.palette[0]" opacity=".42" />
    <path :d="art.hills[1]" :fill="card.palette[1]" />
    <path :d="art.hills[1]" :fill="card.palette[0]" opacity=".7" />
    <image
      v-if="who"
      :href="who"
      :x="art.x"
      :y="art.y"
      :width="art.size"
      :height="art.size"
      :filter="`url(#${id}t)`"
    />
    <path :d="art.hills[2]" :fill="card.palette[0]" />
    <path :d="art.line" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2" />
    <circle v-for="(n, i) in art.notes" :key="'n' + i" :cx="n.x" :cy="n.y" :r="n.r" fill="#fff" />
  </svg>
</template>
<style scoped>
svg {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
