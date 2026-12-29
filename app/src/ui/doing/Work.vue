<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { drawnLine, isFine, lightsOf, systems } from '../../core/doing';
import { t } from '../../core/i18n';
import { judge, Live, tappedWell } from '../../core/rhythm';
import type { Line, Page } from '../../core/teachers';
import Drum from '../Drum.vue';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import Lights from './Lights.vue';
import Named from './Named.vue';
import { sounding, workOf } from './sounding';
import Todo from './Todo.vue';
/** A work of the catalogue, as it is recorded: it is listened to, with its score and the lights of its bar, or its beats are tapped on the drum */
const p = defineProps<{ of: NonNullable<Page['work']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  card = computed(() => workOf(p.of.id)),
  lights = computed(() => lightsOf(p.of.meter, isFine(p.of), p.of.groups)),
  rows = computed(() => (p.of.music ? systems(drawnLine(p.of as Line), narrow ? 2 : 4) : [])),
  row = computed(() => (s.note.value < 0 ? row0.value : rows.value.findIndex((x) => s.note.value < x.to))),
  row0 = ref(0),
  failed = ref(false),
  drum = ref<InstanceType<typeof Drum>>(),
  is = ref<'ready' | 'count' | 'on'>('ready');
/** the first ones are to find it */
const FREE = 3;
let live: Live | null = null,
  zero = 0,
  taps: number[] = [],
  want: number[] = [],
  frame = 0;
async function hear() {
  if (s.on.value) return s.still();
  if (!card.value) return;
  failed.value = !(await s.work(card.value, p.of));
  if (!failed.value) emit('done');
}
function watchOver() {
  frame = requestAnimationFrame(watchOver);
  const now = (performance.now() - zero) / 1000;
  if (is.value === 'count' && now > want[0] - 0.3) is.value = 'on';
  if (live?.pass(now).length) drum.value?.missed();
}
async function press(at: number) {
  if (is.value !== 'ready') {
    const x = (at - zero) / 1000;
    if (!live || x < want[0] - 0.3) return;
    taps.push(x);
    drum.value?.hit(live.down(x), live.streak);
    return;
  }
  if (!card.value) return;
  is.value = 'count';
  taps = [];
  live = null;
  want = [];
  const ok = await s.work(card.value, p.of, (l) => {
    zero = l[0];
    want = l.slice(FREE).map((x) => (x - zero) / 1000);
    live = new Live(
      want.map((x) => [x, 0.2]),
      0.15,
    );
    frame = requestAnimationFrame(watchOver);
  });
  cancelAnimationFrame(frame);
  is.value = 'ready';
  failed.value = !ok;
  if (!ok || !want.length || !taps.length) return;
  const x = judge(want, taps, 0.15);
  if (tappedWell(x)) {
    emit('say', t('That is it! You have carried the beat of the whole work.'), true);
    emit('done');
  } else
    emit(
      'say',
      x.extra > want.length / 2
        ? t('You touched more often than there are beats. Only the large lights: let the small ones go by.')
        : t('Nearly! Listen to it once without touching, and move your foot. Once more.'),
    );
}
onBeforeUnmount(() => cancelAnimationFrame(frame));
</script>
<template>
  <div class="dg">
    <Todo
      v-if="of.tap"
      :text="
        t(
          'Touch the drum, and the music begins. Let three beats go by, and then touch it on each large light.',
        )
      "
    />
    <div v-if="card" class="wk">
      <Named :of="card" />
      <button v-if="!of.tap" class="btn" :class="s.on.value ? 'soft' : 'main'" @click="hear">
        <Icon :name="s.on.value ? 'pause' : 'volume'" />{{ s.on.value ? t('Stop') : t('Hear it') }}
      </button>
    </div>
    <Leaf
      v-if="rows.length"
      :rows="rows"
      :size="narrow ? 44 : 50"
      :room="narrow ? 2 : 3"
      :row="row"
      :at="s.note.value"
    />
    <Lights :of="lights" :at="s.light.value" />
    <Drum :is="is" v-if="of.tap" ref="drum" class="dr" @press="press" />
    <p v-if="failed" class="er">
      {{ t('This recording could not be brought: there is no connection. You can go on.') }}
    </p>
  </div>
</template>
<style scoped>
.wk {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px 22px;
}
@media (max-width: 520px) {
  .wk:has(.btn) {
    justify-content: space-between;
  }
}
.dr :deep(.pad) {
  height: clamp(110px, 19vh, 190px);
}
</style>
