<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import music from '../assets/welcome.svg?raw';
import tile from '../assets/paper.webp';
/** What the app does, seen instead of told: a page of music, and the mark that goes along with it. Without sound. tools/bt/welcome.py engraves it. */
const LINE = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5, 0.5, 2],
  BEATS = [...LINE, ...LINE],
  BEAT = 560;
const sheet = ref<HTMLElement>(),
  frame = ref({ left: '0', top: '0', width: '0', height: '0' });
let timer = 0,
  at = -1;
onMounted(() => {
  const el = sheet.value!,
    notes = [...el.querySelectorAll('g.note')],
    staves = [...el.querySelectorAll('g.staff')];
  function step() {
    if (at >= 0) notes[at].classList.remove('on');
    at = (at + 1) % notes.length;
    const n = notes[at];
    n.classList.add('on');
    // In parts of the page, so that turning the device does not matter
    const P = el.getBoundingClientRect(),
      h = (n.querySelector('.notehead') ?? n).getBoundingClientRect(),
      s = staves
        .map((x) => x.getBoundingClientRect())
        .find((r) => r.top < h.bottom + 9 && r.bottom > h.top - 9),
      pc = (x: number, of: number) => `${((x / of) * 100).toFixed(2)}%`;
    if (s && P.width) {
      const w = h.width * 2;
      frame.value = {
        left: pc(h.left + h.width / 2 - w / 2 - P.left, P.width),
        top: pc(s.top - s.height * 0.28 - P.top, P.height),
        width: pc(w, P.width),
        height: pc(s.height * 1.56, P.height),
      };
    }
    timer = window.setTimeout(step, BEATS[at] * BEAT);
  }
  step();
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) clearTimeout(timer);
});
onBeforeUnmount(() => clearTimeout(timer));
</script>
<template>
  <div class="demo" :style="{ backgroundImage: `url(${tile})` }" aria-hidden="true">
    <div ref="sheet" class="sh">
      <i class="fr" :style="frame" />
      <!-- eslint-disable-next-line vue/no-v-html -- ours, engraved beforehand -->
      <div v-html="music" />
    </div>
    <span class="band"><i v-for="n in 4" :key="n" />{{ t('Piano, strings, band…') }}</span>
  </div>
</template>
<style scoped>
.demo {
  position: relative;
  padding: 14px 16px 20px;
  border-radius: 22px;
  background: #f2e9d5 0 0/520px;
  color: #1d1815;
  box-shadow: 0 18px 44px #0007;
  transform: rotate(-1.2deg);
}
.sh {
  position: relative;
}
.sh :deep(svg) {
  display: block;
  width: 100%;
  height: auto;
}
.sh :deep(g.on) {
  color: #d81e0c;
  fill: #d81e0c;
  stroke: #d81e0c;
}
.fr {
  position: absolute;
  border-radius: 7px;
  background: rgb(216 30 12 / 22%);
  box-shadow: inset 0 0 0 2px rgb(216 30 12 / 85%);
}
.band {
  position: absolute;
  right: 14px;
  bottom: -17px;
  display: flex;
  align-items: flex-end;
  gap: 3px;
  padding: 9px 15px 9px 12px;
  border-radius: 18px;
  background: var(--coral);
  color: var(--on);
  font-weight: 600;
  font-size: 14px;
  line-height: 16px;
  box-shadow: 0 6px 16px #0005;
}
.band i {
  width: 3px;
  height: 14px;
  border-radius: 2px;
  background: currentcolor;
  transform-origin: bottom;
  transform: scaleY(0.4);
}
.band i:nth-child(4) {
  margin-right: 6px;
}
@media (prefers-reduced-motion: no-preference) {
  .band i {
    animation: eq 0.56s ease-in-out infinite alternate;
  }
  .band i:nth-child(2) {
    animation-duration: 0.42s;
  }
  .band i:nth-child(3) {
    animation-duration: 0.7s;
  }
  .band i:nth-child(4) {
    animation-duration: 0.49s;
  }
}
@keyframes eq {
  to {
    transform: none;
  }
}
</style>
