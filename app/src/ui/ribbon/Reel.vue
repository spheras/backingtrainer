<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import paper from '../../assets/paper.webp';
import { t } from '../../core/i18n';
import type { Bar } from '../../core/ribbon';
import Drum from '../Drum.vue';
import Icon from '../Icon.vue';
import RibbonBar from './Bar.vue';
import type { Reel } from './reel';
/** The ribbon with music, the phrase that comes next, and the drum (reel.ts) */
const props = defineProps<{
  of: Reel;
  /** what is said over a bar, if there is something to say */ flag?: (b: Bar) => string;
  /** inside a lesson, where there is less room: without what comes next */ tight?: boolean;
}>();
const { is, game, cur, n } = props.of,
  drum = ref<InstanceType<typeof Drum>>(),
  band = ref<HTMLElement>(),
  belt = ref<HTMLElement>(),
  wide = ref(360),
  short = ref(innerHeight < 460),
  high = computed(() => (short.value ? 112 : props.tight ? 128 : 156)),
  unit = computed(() => Math.max(84, Math.min(140, wide.value / 7))),
  /** where each note is struck */ mark = computed(() => Math.max(88, wide.value * 0.2)),
  here = computed(() => game.value.bar(cur.value)),
  next = computed(() => (is.value === 'over' ? null : game.value.after(cur.value))),
  size = (b: Bar) => (b.of.meter[0] * 4) / b.of.meter[1];
/** of a quarter, in the phrase that comes next */
const narrow = computed(() => !short.value && wide.value < 560),
  small = computed(() => {
    const l = (next.value ?? []).map((r) => (r.meter[0] * 4) / r.meter[1]);
    if (narrow.value) return Math.min(84, (wide.value - 24) / Math.max(4, ...l));
    return Math.min(
      short.value ? 58 : 84,
      (wide.value - (short.value ? 170 : 24)) / Math.max(4, l.length * (l[0] ?? 0)),
    );
  });
/** Where each bar begins, in quarters */
let starts: number[] = [0],
  whose = game.value;
const start = (k: number) => {
  if (whose !== game.value) {
    whose = game.value;
    starts = [0];
  }
  while (starts.length <= k) {
    const i = starts.length;
    starts.push(starts[i - 1] + size(game.value.bar(i - 1)));
  }
  return starts[k];
};
const seen = computed(() => {
  const g = game.value,
    l: Bar[] = [];
  for (
    let k = Math.max(0, cur.value - 1);
    k <= cur.value || start(k) - start(cur.value) < wide.value / unit.value + 1;
    k++
  )
    l.push(g.bar(k));
  return l;
});
/** The ribbon, with that moment under the mark */
function roll(at: number) {
  const b = game.value.bar(cur.value),
    q = start(cur.value) + (at - b.from) / b.quarter;
  if (belt.value)
    belt.value.style.transform = `translate3d(${(mark.value - q * unit.value).toFixed(2)}px,0,0)`;
}
props.of.rolls(roll);
watch(drum, (d) => props.of.drums(d ?? undefined), { flush: 'post' });
let room: ResizeObserver | undefined;
onMounted(() => {
  room = new ResizeObserver(() => {
    if (!band.value?.clientWidth) return;
    wide.value = band.value.clientWidth;
    short.value = innerHeight < 460;
    if (is.value === 'ready') roll(0);
  });
  room.observe(band.value!);
});
onBeforeUnmount(() => {
  room?.disconnect();
  props.of.drums();
});
</script>
<template>
  <div class="re" :class="{ tight }">
    <div ref="band" class="band" :style="{ height: `${high}px`, backgroundImage: `url(${paper})` }">
      <div ref="belt" class="belt">
        <div
          v-for="b in seen"
          :key="b.n"
          class="one"
          :class="b.won"
          :style="{ left: `${start(b.n) * unit}px`, width: `${size(b) * unit}px` }"
        >
          <span v-if="b.back && b.run" class="fl"><Icon name="undo" :size="14" />{{ t('Again') }}</span>
          <span v-else-if="!b.back && flag?.(b)" class="fl lv">{{ flag(b) }}</span>
          <RibbonBar :of="b.of" :unit="unit" :high="high" :how="b.notes.map((x) => x.how)" />
        </div>
      </div>
      <b class="mt num" aria-hidden="true"
        ><span>{{ here.of.meter[0] }}</span
        ><span>{{ here.of.meter[1] }}</span></b
      >
      <i class="nd" :style="{ left: `${mark}px` }" />
    </div>
    <p v-if="!tight && (is === 'on' || is === 'count')" class="nx" :class="{ narrow }">
      <span class="dim">{{ next ? t('What comes next') : t('A new level') }}</span>
      <span class="ph"
        ><RibbonBar
          v-for="(x, k) in next ?? []"
          :key="k"
          :of="x"
          :unit="small"
          :high="short ? 50 : narrow ? 52 : 64"
          :how="[]"
      /></span>
    </p>
    <button v-if="is === 'paused'" class="btn main big" @click="props.of.begin(cur)">
      <Icon name="play" />{{ t('Go on') }}
    </button>
    <Drum
      :is="is"
      v-if="is !== 'paused' && is !== 'over'"
      ref="drum"
      class="dr"
      :n="n"
      @press="props.of.press"
      @lift="props.of.lift"
    />
  </div>
</template>
<style scoped>
.re {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
}
.band {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
  background: #f6eeda;
  background-size: 420px;
  color: #17130f;
  box-shadow:
    inset 26px 0 22px -18px #5a3d1a66,
    inset -26px 0 22px -18px #5a3d1a66;
}
.belt {
  position: absolute;
  inset: 0;
  will-change: transform;
}
.one {
  position: absolute;
  top: 0;
  height: 100%;
}
.one::before {
  content: '';
  position: absolute;
  inset: 34px 14px 14px -10px;
  border-radius: 14px;
  opacity: 0;
  transition: opacity 0.3s;
}
.one.all::before {
  opacity: 0.3;
  background: #ffb02e;
}
.one.nearly::before {
  opacity: 0.22;
  background: #35c3a4;
}
.one.no::before {
  opacity: 0.22;
  background: #e0563f;
}
.one :deep(svg.bar) {
  position: relative;
}
.fl {
  position: absolute;
  z-index: 1;
  left: -8px;
  top: 8px;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 10px;
  border-radius: 10px;
  background: #8f1d1d;
  color: #fff6e2;
  font: 700 14px/1.4 var(--display);
  white-space: nowrap;
}
.fl.lv {
  background: #24504a;
}
/* The time of the bar that is going by */
.mt {
  position: absolute;
  inset: 0 auto 0 0;
  display: grid;
  align-content: center;
  justify-items: center;
  width: 62px;
  padding-right: 10px;
  background: linear-gradient(90deg, #f6eeda 70%, #f6eeda00);
  font:
    800 40px/0.86 Georgia,
    serif;
}
.nd {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  margin-left: -2px;
  background: #e08700;
  opacity: 0.75;
}
.nd::before {
  content: '';
  position: absolute;
  left: 50%;
  top: calc(50% + 9px);
  box-sizing: border-box;
  width: 40px;
  height: 40px;
  margin: -20px;
  border: 4px solid #e08700;
  border-radius: 50%;
}
/* The phrase that comes after the one that is being played */
.nx {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
  height: 92px;
  margin: 0;
  overflow: hidden;
}
.ph {
  display: flex;
}
.nx.narrow {
  height: 126px;
}
.narrow .ph {
  flex-direction: column;
}
.nx :deep(svg.bar) {
  flex: none;
  color: inherit;
  fill: currentColor;
}
.nx :deep(line),
.nx :deep(.tie) {
  stroke: currentColor;
}
.dr {
  height: clamp(180px, 38vh, 420px);
}
/* The ribbon and the drum are seen together, over the buttons of the page */
.tight .dr {
  height: clamp(150px, 100vh - 420px, 340px);
}
@media (max-height: 460px) {
  .re {
    gap: 4px;
  }
  .nx {
    flex-direction: row;
    justify-content: center;
    gap: 18px;
    height: 50px;
  }
  .dr,
  .tight .dr {
    height: 42vh;
  }
}
</style>
