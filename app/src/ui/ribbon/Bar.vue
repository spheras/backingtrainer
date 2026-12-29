<script setup lang="ts">
import { computed } from 'vue';
import type { Rhythm } from '../../core/rhythm';
import { GLYPHS } from './glyphs';
/** A bar of rhythm on one line, with each note as far from the one before as it is late: so the ribbon goes at one speed, and what is far is long.
 *  `unit`: pixels of a quarter. `how`: what became of each note. Its line is in the middle of its height. */
const p = defineProps<{ of: Rhythm; unit: number; high: number; how: string[] }>();
/** pixels of a space of the staff */
const s = computed(() => Math.min(11, p.unit * 0.086)),
  glyph = computed(() => s.value / 250),
  y = computed(() => p.high / 2 + s.value * 0.9),
  top = computed(() => y.value - 3.6 * s.value),
  close = (a: number, b: number) => Math.abs(a - b) < 1e-3;
interface Drawn {
  at: number;
  x: number;
  d: number;
  rest: boolean;
  trip: boolean;
  tie: boolean;
  /** which of those that are struck; of one that is tied, that of the one before */ i: number;
}
const all = computed(() => {
    let at = 0,
      i = -1,
      tied = false;
    return p.of.bars[0].map((b): Drawn => {
      const from = at;
      at += b.d;
      if (!b.rest && !tied) i++;
      tied = !!b.tie;
      return { at: from, x: from * p.unit, d: b.d, rest: !!b.rest, trip: !!b.trip, tie: !!b.tie, i };
    });
  }),
  long = computed(() => all.value.reduce((a, b) => a + b.d, 0) * p.unit),
  /** what is written: without the dot, and a triplet as what it looks like */ base = (n: Drawn) => {
    const d = n.trip ? n.d * 1.5 : n.d;
    return [4, 2, 1, 0.5, 0.25].find((b) => d >= b - 1e-3) ?? 0.25;
  },
  dot = (n: Drawn) => !n.trip && close(n.d, base(n) * 1.5);
/** Those that are joined: shorter than a quarter, one after another, inside a beat */
const beams = computed(() => {
    const out: Drawn[][] = [];
    let l: Drawn[] = [];
    const end = () => {
      if (l.length > 1) out.push(l);
      l = [];
    };
    for (const n of all.value) {
      const beat = Math.floor(n.at / p.of.beat + 1e-6);
      if (l.length && Math.floor(l[0].at / p.of.beat + 1e-6) !== beat) end();
      if (n.rest || base(n) >= 1) end();
      else l.push(n);
    }
    end();
    return out;
  }),
  joined = computed(() => new Set(beams.value.flat())),
  second = computed(() =>
    beams.value.flatMap((l) =>
      l.flatMap((n, i): [number, number][] => {
        const short = (x?: Drawn) => !!x && base(x) <= 0.25;
        if (!short(n)) return [];
        if (short(l[i + 1])) return [[n.x, l[i + 1].x]];
        if (short(l[i - 1])) return [];
        // One on its own points to the side where the rest of its beat is
        return [i ? [n.x - s.value * 1.3, n.x] : [n.x, n.x + s.value * 1.3]];
      }),
    ),
  ),
  threes = computed(() => {
    const out: { a: number; b: number; joined: boolean }[] = [];
    let l: Drawn[] = [];
    for (const n of all.value) {
      if (!n.trip) continue;
      l.push(n);
      const d = l.reduce((a, x) => a + x.d, 0);
      if (l.length > 1 && close(d, Math.round(d))) {
        out.push({ a: l[0].x, b: l[l.length - 1].x, joined: l.every((x) => joined.value.has(x)) });
        l = [];
      }
    }
    return out;
  });
const stem = computed(() => s.value * 0.58),
  thick = computed(() => s.value * 0.17);
</script>
<template>
  <svg class="bar" :width="long" :height="high" aria-hidden="true">
    <line :x1="-unit * 0.13" :x2="long - unit * 0.13 + 1" :y1="y" :y2="y" class="ln" />
    <line :x1="-unit * 0.13" :x2="-unit * 0.13" :y1="y - s * 2" :y2="y + s * 2" class="bl" />
    <template v-for="(n, k) in all" :key="k">
      <path
        v-if="n.rest"
        :d="GLYPHS[n.d >= 1 ? 'crotchet' : n.d >= 0.5 ? 'quaver' : 'semiquaver']"
        :transform="`translate(${n.x - s * 0.5} ${y}) scale(${glyph} ${-glyph})`"
      />
      <g v-else :class="how[n.i]">
        <path
          :d="GLYPHS[base(n) >= 4 ? 'whole' : base(n) >= 2 ? 'half' : 'black']"
          :transform="`translate(${n.x - s * 0.62} ${y}) scale(${glyph} ${-glyph})`"
        />
        <rect
          v-if="base(n) < 4"
          :x="n.x + stem - thick"
          :y="top"
          :width="thick"
          :height="y - top - s * 0.15"
        />
        <path
          v-if="base(n) < 1 && !joined.has(n)"
          :d="GLYPHS[base(n) >= 0.5 ? 'flag' : 'flags']"
          :transform="`translate(${n.x + stem - thick} ${top}) scale(${glyph} ${-glyph})`"
        />
        <circle v-if="dot(n)" :cx="n.x + s * 1.15" :cy="y - s * 0.5" :r="s * 0.22" />
      </g>
      <path
        v-if="n.tie && all[k + 1]"
        class="tie"
        :d="`M${n.x + s * 0.3} ${y + s * 0.9} Q${(n.x + all[k + 1].x) / 2} ${y + s * 2.1} ${all[k + 1].x - s * 0.3} ${y + s * 0.9}`"
      />
    </template>
    <rect
      v-for="l in beams"
      :key="l[0].x"
      :x="l[0].x + stem - thick"
      :y="top"
      :width="l[l.length - 1].x - l[0].x + thick"
      :height="s * 0.5"
    />
    <rect
      v-for="[a, b] in second"
      :key="`s${a}`"
      :x="a + stem - thick"
      :y="top + s * 0.76"
      :width="b - a + thick"
      :height="s * 0.5"
    />
    <g v-for="g in threes" :key="`t${g.a}`">
      <path
        v-if="!g.joined"
        class="tie"
        :d="`M${g.a} ${top - s * 0.4} V${top - s * 0.9} H${g.b + s} V${top - s * 0.4}`"
      />
      <text :x="(g.a + g.b) / 2 + stem" :y="top - s * (g.joined ? 0.5 : 1.1)" :font-size="s * 1.6">3</text>
    </g>
  </svg>
</template>
<style scoped>
.bar {
  display: block;
  overflow: visible;
  fill: #17130f;
}
.ln {
  stroke: #17130f;
  stroke-width: 1.3;
}
.bl {
  stroke: #17130f;
  stroke-width: 2;
}
.tie {
  fill: none;
  stroke: #17130f;
  stroke-width: 1.8;
}
text {
  font:
    italic 700 15px Georgia,
    serif;
  text-anchor: middle;
}
.exact {
  fill: #c97700;
}
.good {
  fill: #0f8a74;
}
.off {
  fill: #7446c9;
}
.no {
  fill: #c9402a;
}
</style>
