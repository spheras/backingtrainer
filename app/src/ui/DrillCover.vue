<script setup lang="ts">
import { computed } from 'vue';
import type { PieceCard } from '../core/types';
import { read, type Art } from '../core/drills';
/** The cover of an exercise is the exercise: its first notes, with their slurs and dots, on five strings that sway */
const p = defineProps<{ card: PieceCard; wide?: boolean }>();
const STEP = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6],
  height = (m: number) => Math.floor(m / 12) * 7 + STEP[m % 12];
/** Which notes of a group go under a slur, and which have a dot */
const TOUCH: Partial<Record<Art, { of: number; arcs?: [number, number][]; dots?: number[] }>> = {
  legato: { of: 99, arcs: [[0, 99]] },
  slur2: { of: 2, arcs: [[0, 1]] },
  slur3: { of: 3, arcs: [[0, 2]] },
  three1: { of: 4, arcs: [[0, 2]], dots: [3] },
  one3: { of: 4, arcs: [[1, 3]], dots: [0] },
  two2: { of: 4, arcs: [[0, 1]], dots: [2, 3] },
  two1: { of: 3, arcs: [[0, 1]], dots: [2] },
  one2: { of: 3, arcs: [[1, 2]], dots: [0] },
  off: { of: 2, arcs: [[1, 2]] },
  staccato: { of: 1, dots: [0] },
};
const id = computed(() => 'd' + p.card.id.replace(/\W/g, '') + (p.wide ? 'w' : '')),
  W = computed(() => (p.wide ? 640 : 300));
const art = computed(() => {
  const r = read(p.card.id), // a study of the training has none (core/studies.ts)
    held = r?.kind === 'long' || r?.kind === 'swell',
    w = W.value,
    edge = p.wide ? 0.13 : 0.09,
    n = Math.min(p.card.contour.length, held ? 5 : p.wide ? 16 : 8),
    hs = p.card.contour.slice(0, n).map(height),
    lo = Math.min(...hs),
    hi = Math.max(...hs),
    gap = Math.min(11, 130 / Math.max(8, hi - lo)), // from one line to its neighbour there are two steps
    // the strings breathe in and out: closer on the left, wider on the right
    open = (x: number) => 0.72 + (0.5 * x) / w,
    sway = (x: number) => 14 * Math.sin((x / w) * Math.PI * (p.wide ? 2.4 : 1.5) + 0.7),
    mid = Math.round((lo + hi) / 2),
    y = (h: number, x: number) => 162 + sway(x) - (h - mid) * gap * open(x);
  const string = (k: number) => {
    const l = Array.from({ length: 33 }, (_, i) => (w * i) / 32);
    return l.map((x, i) => `${i ? 'L' : 'M'}${x.toFixed(1)} ${y(mid + k * 2 - 4, x).toFixed(1)}`).join('');
  };
  const notes = hs.map((h, i) => {
    const x = w * (edge + ((1 - 2 * edge) * (i + 0.5)) / n);
    return { x, y: y(h, x), r: gap * open(x) * 0.98 };
  });
  const touch = r && TOUCH[r.art],
    arcs = held
      ? []
      : (touch?.arcs ?? []).flatMap(([a, b]) =>
          Array.from({ length: Math.ceil(n / touch!.of) }, (_, k) => {
            const f = notes[k * touch!.of + a],
              l = notes[Math.min(n - 1, k * touch!.of + b)];
            if (!f || !l || f.x >= l.x) return '';
            const inside = notes.filter((q) => q.x >= f.x && q.x <= l.x),
              top = Math.min(...inside.map((q) => q.y - q.r)) - 12;
            return `M${f.x} ${f.y - f.r - 5}Q${(f.x + l.x) / 2} ${2 * top - (f.y + l.y - f.r - l.r) / 2 - 2} ${l.x} ${l.y - l.r - 5}`;
          }),
        );
  return {
    held,
    swell: r?.kind === 'swell',
    strings: [0, 1, 2, 3, 4].map(string),
    notes: notes.map((q, i) => ({ ...q, dot: !!touch?.dots?.includes(i % touch.of) })),
    arcs: arcs.filter(Boolean),
    long: ((1 - 2 * edge) * w) / n / 2 - 3,
  };
});
</script>
<template>
  <svg :viewBox="`0 0 ${W} 300`" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
    <defs>
      <linearGradient :id="id" x1="0" y1="0" x2="0.35" y2="1">
        <stop offset="0" :stop-color="card.palette[0]" />
        <stop offset="1" :stop-color="card.palette[1]" />
      </linearGradient>
      <radialGradient :id="id + 's'">
        <stop offset="0" :stop-color="card.palette[2]" stop-opacity=".5" />
        <stop offset="1" :stop-color="card.palette[2]" stop-opacity="0" />
      </radialGradient>
    </defs>
    <rect :width="W" height="300" :fill="`url(#${id})`" />
    <circle :cx="W * 0.8" cy="86" r="190" :fill="`url(#${id}s)`" />
    <circle :cx="W * 0.8" cy="86" r="44" :fill="card.palette[2]" opacity=".9" />
    <path
      v-for="(d, i) in art.strings"
      :key="i"
      :d="d"
      fill="none"
      stroke="#fff"
      :stroke-opacity="0.34 + i * 0.04"
      stroke-width="1.6"
    />
    <path
      v-for="(d, i) in art.arcs"
      :key="'a' + i"
      :d="d"
      fill="none"
      :stroke="card.palette[2]"
      stroke-width="3.4"
      stroke-linecap="round"
    />
    <template v-for="(n, i) in art.notes" :key="'n' + i">
      <path
        v-if="art.swell"
        :d="`M${n.x - art.long} ${n.y}Q${n.x} ${n.y - n.r * 2.3} ${n.x + art.long} ${n.y}Q${n.x} ${n.y + n.r * 2.3} ${n.x - art.long} ${n.y}Z`"
        fill="#fff"
      />
      <rect
        v-else-if="art.held"
        :x="n.x - art.long"
        :y="n.y - n.r * 0.8"
        :width="art.long * 2"
        :height="n.r * 1.6"
        :rx="n.r * 0.8"
        fill="#fff"
      />
      <ellipse
        v-else
        :cx="n.x"
        :cy="n.y"
        :rx="n.r * 1.28"
        :ry="n.r * 0.92"
        :transform="`rotate(-20 ${n.x} ${n.y})`"
        fill="#fff"
      />
      <circle v-if="n.dot" :cx="n.x" :cy="n.y + n.r + 9" r="3" :fill="card.palette[2]" />
    </template>
  </svg>
</template>
<style scoped>
svg {
  display: block;
  width: 100%;
  height: 100%;
}
</style>
