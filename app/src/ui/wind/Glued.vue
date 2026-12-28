<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue';
import { t } from '../../core/i18n';
import type { Is } from '../../core/wind';
import Icon from '../Icon.vue';
import paper from '../../assets/paper.webp';
import { bring } from './stuff';
import type { Page } from './page';
import { painted, Scissors } from './paper';
/** The page as it was left: its pieces glued, and its gaps. Whatever is touched, sounds. */
const props = defineProps<{
  /** the page for a width in pixels, with its staffs from line to line as big as is asked */ lay: (
    px: number,
    least: number,
  ) => Promise<Page>;
  is: Is[];
  /** the piece that sounds; −1, none */ now: number;
}>();
defineEmits<{ play: [i: number] }>();
const el = ref<HTMLElement>(),
  page = shallowRef<Page>();
let alive = true,
  wide = 0,
  turn = 0;
const share = (x: number) => `${x * 100}%`;
async function draw() {
  const box = el.value;
  if (!box || box.clientWidth === wide) return;
  wide = box.clientWidth;
  const n = ++turn,
    x = await props.lay(wide, Math.min(6.5, Math.max(4.4, wide / 130)));
  if (!alive || n !== turn) return;
  page.value = x;
  await nextTick();
  const dpr = Math.min(2, devicePixelRatio || 1),
    f = wide / x.w,
    s = new Scissors(x, f, dpr),
    tile = document
      .createElement('canvas')
      .getContext('2d')!
      .createPattern(await bring(paper), 'repeat')!;
  const put = async (name: string, cut: ReturnType<Scissors['piece']>) => {
    const c = await cut,
      to = box.querySelector<HTMLCanvasElement>(`canvas[data-of="${name}"]`);
    if (!alive || n !== turn || !to) return;
    const p = painted(c, tile);
    to.width = p.width;
    to.height = p.height;
    to.getContext('2d')!.drawImage(p, 0, 0);
    const m = (-c.pad / c.w) * 100;
    Object.assign(to.style, {
      left: `${m}%`,
      top: share(-c.pad / c.h),
      width: `${100 - 2 * m}%`,
      height: share(1 + (2 * c.pad) / c.h),
    });
  };
  for (let r = 0; r < x.rows.length && alive && n === turn; r++) {
    await put(`s${r}`, s.strip(r));
    await Promise.all(
      x.parts.flatMap((p, i) =>
        p.row === r && (props.is[i] === 'glued' || props.is[i] === 'given') ? put(`${i}`, s.piece(i)) : [],
      ),
    );
  }
}
const ro = new ResizeObserver(() => void draw());
onMounted(() => ro.observe(el.value!));
onBeforeUnmount(() => {
  alive = false;
  ro.disconnect();
});
watch(
  () => props.now,
  async (n) => {
    await nextTick();
    if (n >= 0) el.value?.querySelector('.on')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  },
);
</script>
<template>
  <div
    ref="el"
    class="pg"
    :style="{ paddingTop: page ? share(page.h / page.w) : '40%' }"
    role="group"
    :aria-label="t('The page')"
  >
    <template v-if="page">
      <span
        v-for="(r, i) in page.rows"
        :key="`s${i}`"
        class="st"
        aria-hidden="true"
        :style="{
          left: 0,
          top: share(r.y / page.h),
          width: share(r.strip / page.w),
          height: share(r.h / page.h),
        }"
        ><canvas :data-of="`s${i}`" width="1" height="1"
      /></span>
      <button
        v-for="(p, i) in page.parts"
        :key="i"
        :class="{ gap: is[i] === 'lost' || is[i] === 'coming', on: now === i }"
        :aria-label="
          is[i] === 'lost' || is[i] === 'coming'
            ? t('Listen from the gap {0}', i + 1)
            : t('Listen from the piece {0}', i + 1)
        "
        :style="{
          left: share(p.x / page.w),
          top: share(p.y / page.h),
          width: share(p.w / page.w),
          height: share(p.h / page.h),
        }"
        @click="$emit('play', i)"
      >
        <canvas v-if="is[i] === 'glued' || is[i] === 'given'" :data-of="i" width="1" height="1" /><Icon
          v-else
          name="play"
          :size="26"
        />
      </button>
    </template>
  </div>
</template>
<style scoped>
.pg {
  position: relative;
}
.pg > * {
  position: absolute;
}
canvas {
  position: absolute;
  filter: drop-shadow(0 1px 1.5px #0008);
  pointer-events: none;
}
.gap {
  display: grid;
  place-items: center;
  color: #e2eeec;
}
.gap::before {
  content: '';
  position: absolute;
  inset: 5px;
  border: 1.5px dashed #e2eeec80;
  border-radius: 3px;
}
.on::after {
  content: '';
  position: absolute;
  inset: auto 6px 5px;
  height: 3px;
  border-radius: 2px;
  background: #c22a17;
}
.on.gap::before {
  border-color: #ffb454;
}
button {
  z-index: 1;
}
</style>
