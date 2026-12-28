<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import paper from '../../assets/paper.webp';
import walnut from '../../assets/walnut.webp';
import type { Gem, Run } from '../../core/hero';
import { t } from '../../core/i18n';
import type { Line } from './line';
import { ink } from './road';
/** The score of what is being tapped, on a roll of paper that goes from one wooden roller to the other, as in a player piano. What sounds is always under the needle, and each note has the colour that it has on the road. */
const p = defineProps<{
  line: Line;
  /** the notes of the page, and its phrases */ run: Pick<Run, 'tune'> & {
    phrases: { from: number; won: boolean }[];
  };
  sec: (q: number) => number;
}>();
const el = ref<HTMLElement>(),
  belt = ref<HTMLElement>(),
  mark = ref<HTMLElement>(),
  k = ref(0.05),
  high = ref(0),
  staff = ref(0),
  /** the clef and the key in sight, which do not move */ now = ref(0),
  seen = shallowRef<[number, number]>([0, 1]),
  /** where the phrases are that were played whole, on the roll */ won = ref<number[]>([]);
let W = 0,
  needle = 0,
  way: [sec: number, x: number][] = [],
  notes = new Map<Gem, HTMLElement[]>(),
  was = new Map<Gem, string>(),
  heads: { at: number; x: number; y: number }[] = [];
const head = () => {
  const c = p.line.stretches[now.value];
  return (c.from - c.lead) * k.value + 12;
};
function size() {
  const e = el.value;
  if (!e) return;
  W = e.clientWidth;
  high.value = e.clientHeight;
  const { over, under } = p.line,
    // From one line of the staff to the next, no more than these pixels
    most = high.value > 100 ? 9.5 : 8;
  k.value = Math.min(most / 180, (high.value - 8) / (over + under));
  staff.value = (high.value - (over + under) * k.value) / 2 + over * k.value;
  needle = head() + 14 + (W - head()) * 0.2;
  last = NaN;
}
const ro = new ResizeObserver(size);
onMounted(async () => {
  way = p.line.way.map(([q, x]) => [p.sec(q), x]);
  heads = p.line.heads.map((h) => ({ at: p.sec(h.q), x: h.x, y: h.y }));
  size();
  ro.observe(el.value!);
  await nextTick();
  let i = 0;
  for (const g of p.run.tune) {
    while (i < heads.length - 1 && heads[i].at < g.at - 0.004) i++;
    if (Math.abs((heads[i]?.at ?? -9) - g.at) > 0.03) continue;
    const id = p.line.heads[i].id,
      l = [...belt.value!.querySelectorAll<HTMLElement>(`[id="${id}"]`)];
    for (const n of l) n.style.setProperty('--c', ink(g.midi));
    notes.set(g, l);
  }
});
onBeforeUnmount(() => ro.disconnect());
/** Where a moment is on the roll */
function place(s: number): number {
  if (way.length < 2) return 0;
  let a = 0,
    b = way.length - 1;
  while (b - a > 1) {
    const m = (a + b) >> 1;
    if (way[m][0] <= s) a = m;
    else b = m;
  }
  const [t0, x0] = way[a],
    [t1, x1] = way[b];
  // Before the first note it is already coming
  if (s < t0) return x0 + Math.max(-9000, (s - t0) * PACE);
  return Math.min(p.line.long, x0 + ((x1 - x0) * (s - t0)) / Math.max(0.01, t1 - t0));
}
/** units in a second, before the music */
const PACE = 1500,
  /** the roll never jerks: it goes where the music is, on the average, around each moment */ AROUND = 0.42;
let last = NaN;
function move(s: number) {
  if (!belt.value || !W) return;
  let x = 0;
  for (let i = -4; i <= 4; i++) x += place(s + (i / 4) * AROUND);
  x = (x / 9) * k.value;
  const to = needle - x;
  if (Math.abs(to - last) > 0.05 || last !== last) {
    last = to;
    belt.value.style.transform = `translate3d(${to.toFixed(2)}px,0,0)`;
    const l = p.line.stretches,
      from = Math.max(
        0,
        l.findLastIndex((c) => c.at * k.value + to <= 0),
      ),
      till = Math.max(
        from,
        l.findLastIndex((c) => c.at * k.value + to < W),
      );
    if (from !== seen.value[0] || till !== seen.value[1]) seen.value = [from, till];
    if (from !== now.value) now.value = from;
  }
  if (p.run.phrases.filter((x) => x.won).length !== won.value.length)
    won.value = p.run.phrases.flatMap((x, i, l) =>
      x.won ? [(place(x.from) + (l[i + 1] ? place(l[i + 1].from) : p.line.long)) / 2] : [],
    );
  const h = heads.findLast((n) => n.at <= s + 0.02);
  if (mark.value) {
    mark.value.style.opacity = h ? '1' : '0';
    if (h)
      mark.value.style.transform = `translate(${h.x * k.value}px,${staff.value + h.y * k.value}px) translate(-50%,-50%)`;
  }
  for (const [g, l] of notes) {
    if (g.at > s + 1) break;
    if (g.is === was.get(g)) continue;
    was.set(g, g.is);
    for (const n of l) {
      n.classList.toggle('ok', g.is === 'hit');
      n.classList.toggle('no', g.is === 'missed');
    }
  }
}
defineExpose({ move });
const at = (c: Line['stretches'][number]) => ({
    left: `${c.at * k.value}px`,
    width: `${(c.to - c.from) * k.value}px`,
  }),
  drawn = (c: Line['stretches'][number], left: number) => ({
    left: `${-left * k.value}px`,
    top: `${staff.value - c.staff * k.value}px`,
    width: `${c.w * k.value}px`,
    height: `${c.h * k.value}px`,
  });
</script>
<template>
  <div class="roll" role="img" :aria-label="t('The score')">
    <i class="rod" :style="{ backgroundImage: `url(${walnut})` }" /><i
      class="rod end"
      :style="{ backgroundImage: `url(${walnut})` }"
    />
    <div ref="el" class="win">
      <div ref="belt" class="belt" :style="{ width: `${line.long * k + 4000}px` }">
        <b class="pp" :style="{ backgroundImage: `url(${paper})` }" />
        <!-- eslint-disable vue/no-v-html -- engraved here (score/client.ts), and checked -->
        <div
          v-for="(c, i) in line.stretches"
          v-show="i >= seen[0] - 1 && i <= seen[1] + 1"
          :key="i"
          class="st"
          :style="at(c)"
        >
          <div class="sv" :style="drawn(c, c.from)" v-html="c.svg" />
        </div>
        <svg
          v-for="x in won"
          :key="x"
          class="sr"
          viewBox="0 0 24 24"
          :style="{ left: `${x * k}px` }"
          aria-hidden="true"
        >
          <path
            d="M12 2.600l2.700 6 6.500.700-4.900 4.400 1.400 6.400L12 16.800l-5.700 3.300 1.400-6.400L2.800 9.300l6.500-.700z"
          />
        </svg>
        <i ref="mark" class="mk" :style="{ width: `${560 * k}px`, height: `${560 * k}px` }" />
      </div>
      <div class="cl" :style="{ width: `${head()}px`, backgroundImage: `url(${paper})` }">
        <div
          class="sv"
          :style="drawn(line.stretches[now], line.stretches[now].lead - 12 / k)"
          v-html="line.stretches[now].svg"
        />
      </div>
      <!-- eslint-enable vue/no-v-html -->
      <i class="nd" :style="{ left: `calc(${head() + 14}px + (100% - ${head()}px) * 0.2)` }" />
      <i class="sh" />
    </div>
  </div>
</template>
<style scoped>
.roll {
  position: relative;
  display: flex;
  border-radius: 5px;
  /* not a filter: it would be worked out again in each picture */
  box-shadow: 0 10px 14px #0009;
}
.win {
  position: relative;
  flex: 1;
  min-width: 0;
  margin: 0 9px;
  overflow: hidden;
  background: #efe5cf;
  color: #1d1815;
}
.belt {
  position: absolute;
  inset: 0 auto 0 0;
  will-change: transform;
}
.pp {
  position: absolute;
  inset: 0 0 0 -2000px;
  background-size: 420px;
}
.st {
  position: absolute;
  top: 0;
  bottom: 0;
  overflow: hidden;
}
.sv {
  position: absolute;
}
.sv :deep(svg) {
  display: block;
  width: 100%;
  height: 100%;
}
.sv :deep(.staff ~ .staff),
.sv :deep(.mNum) {
  display: none;
}
.sv :deep(.note) {
  color: var(--c, #6d6254);
  fill: var(--c, #6d6254);
}
.sv :deep(.note.ok) {
  opacity: 0.55;
}
.sv :deep(.note.no) {
  color: #b9ad98;
  fill: #b9ad98;
}
.cl {
  position: absolute;
  inset: 0 auto 0 0;
  overflow: hidden;
  background-size: 420px;
  box-shadow: 5px 0 8px -4px #4a36204d;
}
/* A gold star stuck over a phrase that was played whole */
.sr {
  position: absolute;
  top: 3px;
  width: 24px;
  height: 24px;
  margin-left: -12px;
  fill: #e9a520;
  stroke: #a86c0a;
  stroke-width: 1.2;
  stroke-linejoin: round;
  filter: drop-shadow(0 1px 1px #0005);
  animation: stick 0.45s cubic-bezier(0.2, 1.7, 0.4, 1);
}
@keyframes stick {
  from {
    transform: scale(2.4) rotate(-50deg);
    opacity: 0;
  }
}
/* What sounds */
.mk {
  position: absolute;
  left: 0;
  top: 0;
  will-change: transform;
  border-radius: 50%;
  background: radial-gradient(#ff9d1c00 52%, #ff9d1c 58%, #ff9d1c 66%, #ff9d1c00 72%);
}
.nd {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  margin-left: -1px;
  background: linear-gradient(#b98427, #e9b95a 50%, #b98427);
  opacity: 0.75;
}
.nd::before {
  content: '';
  position: absolute;
  top: 0;
  left: -5px;
  border: 6px solid;
  border-width: 8px 6px 0;
  border-color: #c08c2e #0000 #0000;
}
/* The paper bends on its rollers */
.sh {
  position: absolute;
  inset: 0;
  pointer-events: none;
  background:
    linear-gradient(90deg, #3a240a99, #3a240a00 18px, #3a240a00 calc(100% - 26px), #3a240a99),
    linear-gradient(#fff6, #fff0 14%, #3a240a00 82%, #3a240a2e);
}
.rod {
  position: absolute;
  top: -5px;
  bottom: -5px;
  left: 0;
  width: 13px;
  border-radius: 5px;
  background-size: 160px;
  box-shadow:
    inset 0 5px 0 #e3b359,
    inset 0 -5px 0 #b17f2c,
    inset 4px 0 4px -1px #ffffff4d,
    inset -5px 0 5px #000a;
  z-index: 1;
}
.end {
  left: auto;
  right: 0;
}
</style>
