<script setup lang="ts">
import { nextTick, ref, watch } from 'vue';
import type { Snippet } from '../core/snippet';
import { draw } from './snippets';
/** A bar or two of music on a piece of paper, as large as it is and no larger */
const p = defineProps<{
  of: Snippet;
  /** height of the staff, in px */ size?: number;
  /** what is said of each note: whether it was right */ each?: boolean[];
  /** how each one went, while it goes on */ how?: string[];
  /** the note that sounds now, and how many are done */ at?: number;
  got?: number;
  /** what is being spoken of: these notes, or one of the signs at the beginning */ light?: number[];
  sign?: 'clef' | 'key' | 'meter';
  /** its notes can be touched; or its bars, or its notes and its rests */ touch?: boolean | 'bar' | 'any';
  /** how some of its bars went */ bars?: Record<number, 'ok' | 'no' | 'light'>;
  /** without its own piece of paper: it is a row of a page (Leaf.vue) */ bare?: boolean;
}>();
const emit = defineEmits<{ tap: [note: number] }>();
const el = ref<HTMLElement>(),
  svg = ref(''),
  failed = ref(false);
/** Verovio counts 180 for each space of the staff */
const STAFF = 720,
  AIR = 90;
function fit() {
  const out = el.value?.querySelector('svg'),
    inner = out?.querySelector<SVGSVGElement>('svg.definition-scale'),
    page = inner?.querySelector<SVGGElement>('.page-margin');
  if (!out || !inner || !page) return;
  // Only the bars: the page has unseen things in its corners
  const l = [...page.querySelectorAll<SVGGElement>('.measure, .ending, .voltaBracket')].map((x) =>
      x.getBBox(),
    ),
    left = Math.min(...l.map((b) => b.x)),
    high = Math.min(...l.map((b) => b.y)),
    m = page.transform.baseVal.consolidate()?.matrix,
    w = Math.max(...l.map((b) => b.x + b.width)) - left + 2 * AIR,
    h = Math.max(...l.map((b) => b.y + b.height)) - high + 2 * AIR,
    k = (p.size ?? 44) / STAFF;
  inner.setAttribute('viewBox', `${left + (m?.e ?? 0) - AIR} ${high + (m?.f ?? 0) - AIR} ${w} ${h}`);
  for (const [n, v] of Object.entries({ x: 0, y: 0, width: w, height: h })) inner.setAttribute(n, String(v));
  out.setAttribute('viewBox', `0 0 ${w} ${h}`);
  out.removeAttribute('height');
  out.setAttribute('width', String(Math.round(w * k)));
}
const ALL = 'g.note, g.rest, g.mRest';
const SIGNS = { clef: 'g.clef', key: 'g.keySig', meter: 'g.meterSig' };
function mark() {
  el.value?.querySelectorAll('g.note').forEach((n, i) => {
    n.classList.toggle('no', (!!p.each && p.each[i] === false) || p.how?.[i] === 'no');
    n.classList.toggle('now', i === p.at);
    n.classList.toggle('ok', i < (p.got ?? 0) || p.how?.[i] === 'good');
    n.classList.toggle('best', p.how?.[i] === 'exact');
    n.classList.toggle('light', !!p.light?.includes(i));
  });
  if (p.bars)
    el.value?.querySelectorAll('g.measure').forEach((n, i) => {
      for (const x of ['ok', 'no', 'light']) n.classList.toggle(x, p.bars![i] === x);
    });
  for (const [x, of] of Object.entries(SIGNS))
    el.value?.querySelectorAll(of).forEach((n) => n.classList.toggle('light', x === p.sign));
}
/** The note nearest to the finger */
function tap(e: PointerEvent) {
  if (!p.touch) return;
  const bar = p.touch === 'bar';
  let best = -1,
    far = bar ? 40 : 60;
  el.value?.querySelectorAll(bar ? 'g.measure' : p.touch === 'any' ? ALL : 'g.note').forEach((n, i) => {
    const b = (n.querySelector('.notehead') ?? n).getBoundingClientRect(),
      d = bar
        ? Math.max(0, b.left - e.clientX, e.clientX - b.right)
        : Math.abs(e.clientX - b.x - b.width / 2);
    if (d < far) [best, far] = [i, d];
  });
  if (best >= 0) emit('tap', best);
}
watch(
  () => p.of,
  async (s) => {
    failed.value = false;
    try {
      const x = await draw(s);
      if (s !== p.of) return;
      svg.value = x;
      await nextTick();
      fit();
      mark();
    } catch {
      failed.value = true;
    }
  },
  { immediate: true },
);
watch(
  () => [p.each, p.at, p.got, p.how, p.light, p.sign, p.bars],
  () => mark(),
);
</script>
<template>
  <span class="mu" :class="{ failed, touch, bare }" @pointerdown="tap">
    <!-- eslint-disable-next-line vue/no-v-html -- engraved here, from what the app has written -->
    <span ref="el" v-html="svg" />
  </span>
</template>
<style scoped>
.mu {
  display: grid;
  place-items: center;
  min-height: 84px;
  padding: 10px 8px;
  border-radius: 18px;
  background: #fbf5e6;
  color: #1b1a17;
}
.mu.bare {
  min-height: 62px;
  padding: 0;
  border-radius: 0;
  background: none;
}
.mu > span {
  max-width: 100%;
  animation: in 0.25s var(--ease);
}
.mu :deep(svg) {
  display: block;
  max-width: 100%;
  height: auto;
}
.touch {
  cursor: pointer;
}
.mu :deep(.ok) {
  fill: #1d7f6d;
  color: #1d7f6d;
}
.mu :deep(.best) {
  fill: #c67a0b;
  color: #c67a0b;
}
.mu :deep(.now) {
  fill: #d8481f;
  color: #d8481f;
}
.mu :deep(.measure.light) {
  stroke-width: 0;
}
.mu :deep(.light) {
  fill: #c4400f;
  color: #c4400f;
  stroke: #ffb02e;
  stroke-width: 34px;
  paint-order: stroke;
}
.mu :deep(.no) {
  fill: #c33a12;
  color: #c33a12;
}
@keyframes in {
  from {
    opacity: 0;
  }
}
</style>
