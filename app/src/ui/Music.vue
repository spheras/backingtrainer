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
  /** its notes can be touched */ touch?: boolean;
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
  const l = [...page.querySelectorAll<SVGGElement>('.measure')].map((x) => x.getBBox()),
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
function mark() {
  el.value?.querySelectorAll('g.note').forEach((n, i) => {
    n.classList.toggle('no', (!!p.each && p.each[i] === false) || p.how?.[i] === 'no');
    n.classList.toggle('now', i === p.at);
    n.classList.toggle('ok', i < (p.got ?? 0) || p.how?.[i] === 'good');
    n.classList.toggle('best', p.how?.[i] === 'exact');
  });
}
/** The note nearest to the finger */
function tap(e: PointerEvent) {
  if (!p.touch) return;
  let best = -1,
    far = 60;
  el.value?.querySelectorAll('g.note').forEach((n, i) => {
    const b = (n.querySelector('.notehead') ?? n).getBoundingClientRect(),
      d = Math.abs(e.clientX - b.x - b.width / 2);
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
  () => [p.each, p.at, p.got, p.how],
  () => mark(),
);
</script>
<template>
  <span class="mu" :class="{ failed, touch }" @pointerdown="tap">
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
