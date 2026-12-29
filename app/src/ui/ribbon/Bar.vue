<script setup lang="ts">
import { computed } from 'vue';
import type { Rhythm } from '../../core/rhythm';
import { parse, signature } from '../../core/snippet';
import { GLYPHS } from './glyphs';
/** A bar with each note as far from the one before as it is late: so the ribbon goes at one speed, and what is far is long. On one line, in the
 *  middle of its height, if it is only rhythm; on a stave, if its notes matter (`of.on`). `unit`: pixels of a quarter. `how`: what became of each note. */
const p = defineProps<{
  of: Rhythm;
  unit: number;
  high: number;
  how: string[];
  /** pixels of a space of the staff */ space?: number;
  /** where its middle line is */ mid?: number;
  /** the signature, which is not written in each bar */ fifths?: number;
}>();
const stave = computed(() => !!p.of.on),
  /** pixels of a space of the staff */ s = computed(
    () => p.space ?? Math.min(11, stave.value ? p.high / 14 : p.unit * 0.086),
  ),
  glyph = computed(() => s.value / 250),
  y = computed(() => p.mid ?? p.high / 2 + (stave.value ? 0 : s.value * 0.9)),
  close = (a: number, b: number) => Math.abs(a - b) < 1e-3;
interface Drawn {
  at: number;
  x: number;
  d: number;
  rest: boolean;
  trip: boolean;
  tie: boolean;
  /** which of those that are struck; of one that is tied, that of the one before */ i: number;
  /** places above the middle line */ row: number;
  sign: '' | 'sharp' | 'flat' | 'natural';
  y: number;
  /** where its stem ends */ tip: number;
  up: boolean;
}
/** The B of the middle line */
const MIDDLE = 4 * 7 + 6;
/** what is written: without the dot, and a triplet as what it looks like */
const base = (n: Drawn) => {
    const d = n.trip ? n.d * 1.5 : n.d;
    return [4, 2, 1, 0.5, 0.25].find((b) => d >= b - 1e-3) ?? 0.25;
  },
  dot = (n: Drawn) => !n.trip && close(n.d, base(n) * 1.5);
/** Those that are joined: shorter than a quarter, one after another, inside a beat */
function grouped(all: Drawn[]): Drawn[][] {
  const out: Drawn[][] = [];
  let l: Drawn[] = [];
  const end = () => {
    if (l.length > 1) out.push(l);
    l = [];
  };
  for (const n of all) {
    const beat = Math.floor(n.at / p.of.beat + 1e-6);
    if (l.length && Math.floor(l[0].at / p.of.beat + 1e-6) !== beat) end();
    if (n.rest || base(n) >= 1) end();
    else l.push(n);
  }
  end();
  return out;
}
const all = computed(() => {
    let at = 0,
      i = -1,
      tied = false;
    /** what each place has had in this bar */ const said = new Map<number, number>();
    const l = p.of.bars[0].map((b): Drawn => {
      const from = at;
      at += b.d;
      if (!b.rest && !tied) i++;
      const on = !b.rest && p.of.on?.[i] ? parse(p.of.on[i]) : undefined,
        row = on ? on.octave * 7 + on.step - MIDDLE : 0,
        now = on ? (said.get(row) ?? signature(p.fifths ?? 0, on.step)) : 0,
        sign = !on || on.alter === now ? '' : on.alter > 0 ? 'sharp' : on.alter < 0 ? 'flat' : 'natural',
        up = !on || row < 0,
        here = y.value - (row * s.value) / 2;
      if (on) said.set(row, on.alter);
      tied = !!b.tie;
      return {
        at: from,
        x: from * p.unit,
        d: b.d,
        rest: !!b.rest,
        trip: !!b.trip,
        tie: !!b.tie,
        i,
        row,
        sign,
        y: here,
        up,
        tip: here + (on ? (up ? -3.3 : 3.3) : -3.6) * s.value,
      };
    });
    // Those that are joined go to the same side, and end in the same place
    if (stave.value)
      for (const g of grouped(l)) {
        const up = g.reduce((a, n) => a + n.row, 0) < 0,
          tips = g.map((n) => n.y + (up ? -3 : 3) * s.value),
          tip = up ? Math.min(...tips) : Math.max(...tips);
        for (const n of g) Object.assign(n, { up, tip });
      }
    return l;
  }),
  long = computed(() => all.value.reduce((a, b) => a + b.d, 0) * p.unit),
  beams = computed(() => grouped(all.value)),
  joined = computed(() => new Set(beams.value.flat())),
  stem = computed(() => s.value * 0.58),
  thick = computed(() => s.value * 0.17),
  /** the left side of its stem */ side = (n: Drawn) =>
    n.x + (n.up ? stem.value - thick.value : -s.value * 0.6),
  /** the beams, one over another towards the heads; `by`: how many before it */ beam = (
    n: Drawn,
    by: number,
  ) => n.tip + (n.up ? by * 0.76 : -by * 0.76 - 0.5) * s.value,
  second = computed(() =>
    beams.value.flatMap((l) =>
      l.flatMap((n, i): { n: Drawn; a: number; b: number }[] => {
        const short = (x?: Drawn) => !!x && base(x) <= 0.25,
          a = side(n);
        if (!short(n)) return [];
        if (short(l[i + 1])) return [{ n, a, b: side(l[i + 1]) }];
        if (short(l[i - 1])) return [];
        // One on its own points to the side where the rest of its beat is
        return [i ? { n, a: a - s.value * 1.3, b: a } : { n, a, b: a + s.value * 1.3 }];
      }),
    ),
  ),
  threes = computed(() => {
    const out: { a: number; b: number; y: number; joined: boolean }[] = [];
    let l: Drawn[] = [];
    for (const n of all.value) {
      if (!n.trip) continue;
      l.push(n);
      const d = l.reduce((a, x) => a + x.d, 0);
      if (l.length > 1 && close(d, Math.round(d))) {
        out.push({
          a: l[0].x,
          b: l[l.length - 1].x,
          y: Math.min(...l.map((x) => Math.min(x.tip, x.y - s.value * 0.6))),
          joined: l.every((x) => joined.value.has(x)),
        });
        l = [];
      }
    }
    return out;
  });
/** The short lines of what is out of the stave */
const ledgers = (n: Drawn) =>
  stave.value && !n.rest
    ? Array.from(
        { length: Math.max(0, Math.floor((Math.abs(n.row) - 4) / 2)) },
        (_, k) => y.value - Math.sign(n.row) * (3 + k) * s.value,
      )
    : [];
</script>
<template>
  <svg class="bar" :width="long" :height="high" aria-hidden="true">
    <line
      v-for="k in stave ? [-2, -1, 0, 1, 2] : [0]"
      :key="k"
      :x1="-unit * 0.13"
      :x2="long - unit * 0.13 + 1"
      :y1="y + k * s"
      :y2="y + k * s"
      class="ln"
    />
    <line :x1="-unit * 0.13" :x2="-unit * 0.13" :y1="y - s * 2" :y2="y + s * 2" class="bl" />
    <template v-for="(n, k) in all" :key="k">
      <path
        v-if="n.rest"
        :d="GLYPHS[n.d >= 1 ? 'crotchet' : n.d >= 0.5 ? 'quaver' : 'semiquaver']"
        :transform="`translate(${n.x - s * 0.5} ${y}) scale(${glyph} ${-glyph})`"
      />
      <g v-else :class="how[n.i]">
        <line
          v-for="l in ledgers(n)"
          :key="l"
          :x1="n.x - s"
          :x2="n.x + s * (base(n) >= 4 ? 1.4 : 1.05)"
          :y1="l"
          :y2="l"
          class="ln"
        />
        <path
          v-if="n.sign"
          :d="GLYPHS[n.sign]"
          :transform="`translate(${n.x - s * 1.85} ${n.y}) scale(${glyph} ${-glyph})`"
        />
        <path
          :d="GLYPHS[base(n) >= 4 ? 'whole' : base(n) >= 2 ? 'half' : 'black']"
          :transform="`translate(${n.x - s * 0.62} ${n.y}) scale(${glyph} ${-glyph})`"
        />
        <rect
          v-if="base(n) < 4"
          :x="side(n)"
          :y="n.up ? n.tip : n.y + s * 0.15"
          :width="thick"
          :height="Math.abs(n.tip - n.y) - s * 0.15"
        />
        <path
          v-if="base(n) < 1 && !joined.has(n)"
          :d="GLYPHS[base(n) >= 0.5 ? 'flag' : 'flags']"
          :transform="`translate(${side(n)} ${n.tip}) scale(${glyph} ${n.up ? -glyph : glyph})`"
        />
        <circle v-if="dot(n)" :cx="n.x + s * 1.15" :cy="n.y - (n.row % 2 ? 0 : s * 0.5)" :r="s * 0.22" />
      </g>
      <path
        v-if="n.tie && all[k + 1]"
        class="tie"
        :d="`M${n.x + s * 0.3} ${n.y + (n.up ? 0.9 : -0.9) * s} Q${(n.x + all[k + 1].x) / 2} ${n.y + (n.up ? 2.1 : -2.1) * s} ${all[k + 1].x - s * 0.3} ${n.y + (n.up ? 0.9 : -0.9) * s}`"
      />
    </template>
    <rect
      v-for="l in beams"
      :key="l[0].x"
      :x="side(l[0])"
      :y="beam(l[0], 0)"
      :width="side(l[l.length - 1]) - side(l[0]) + thick"
      :height="s * 0.5"
    />
    <rect
      v-for="x in second"
      :key="`s${x.a}`"
      :x="x.a"
      :y="beam(x.n, 1)"
      :width="x.b - x.a + thick"
      :height="s * 0.5"
    />
    <g v-for="g in threes" :key="`t${g.a}`">
      <path
        v-if="!g.joined"
        class="tie"
        :d="`M${g.a} ${g.y - s * 0.4} V${g.y - s * 0.9} H${g.b + s} V${g.y - s * 0.4}`"
      />
      <text :x="(g.a + g.b) / 2 + stem" :y="g.y - s * (g.joined ? 0.5 : 1.1)" :font-size="s * 1.6">3</text>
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
