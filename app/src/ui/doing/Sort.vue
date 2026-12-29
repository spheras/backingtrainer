<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { drawnLine, isFine, lightsOf, systems } from '../../core/doing';
import { bars } from '../../core/exam';
import { t } from '../../core/i18n';
import type { Line, Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import Music from '../Music.vue';
import Count from './Count.vue';
import Fill from './Fill.vue';
import Lights from './Lights.vue';
import Named from './Named.vue';
import { sounding, workOf } from './sounding';
/** The same question about one thing after another, with its reason each time. What went wrong is asked once more at the end. */
const p = defineProps<{ of: NonNullable<Page['sort']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  s = sounding(),
  /** which ones are left, and which one is asked */ left = ref(p.of.of.map((_, i) => i)),
  got = ref(0),
  said = ref<number | null>(null),
  now = computed(() => p.of.of[left.value[0]]),
  card = computed(() => (now.value?.work ? workOf(now.value.work) : undefined)),
  told = computed(() => said.value !== null),
  /** what is heard is not seen until it is answered */ seen = computed(
    () => !!now.value?.music && (told.value || !(now.value.hear || now.value.work)),
  ),
  music = computed(() => now.value?.music && drawnLine(now.value as Line)),
  /** a whole phrase, in rows that can be read */ rows = computed(() =>
    music.value && music.value.bars.length > 2 ? systems(music.value, narrow ? 2 : 4) : null,
  ),
  lights = computed(
    () =>
      s.lights.value ??
      lightsOf(now.value?.meter ?? [4, 4], !!now.value && isFine(now.value), now.value?.groups),
  ),
  /** a bar alone, that is looked at: how much of it is full */ full = computed(() => {
    const x = now.value;
    if (!told.value || !x?.music || !x.meter || x.work || x.hear) return null;
    const l = bars(x.music);
    return l.length === 1 ? l[0].map((b) => (b.n === null ? -b.d : b.d)) : null;
  }),
  /** short answers, that fit in a row */ brief = computed(() => p.of.say.every((x) => x.length < 9)),
  over = ref(false);
async function hear() {
  const x = now.value;
  if (!x) return;
  if (s.on.value) return s.still();
  if (card.value) {
    if (!(await s.work(card.value, x)))
      emit('say', t('This recording could not be brought: there is no connection. You can go on.'));
  } else if (x.music) await s.line({ bpm: 96, ...x } as Line, told.value && !!x.meter);
}
let first = 0;
const begin = () => {
  if (now.value && (now.value.hear || now.value.work)) first = window.setTimeout(() => void hear(), 900);
};
onMounted(begin);
onBeforeUnmount(() => clearTimeout(first));
function pick(i: number) {
  if (told.value) return;
  said.value = i;
  clearTimeout(first);
  const well = i === now.value.is;
  if (well) got.value++;
  emit('say', `${well ? t('Yes, that is right.') : t('No, it is not that.')} ${now.value.why}`, well);
}
function next() {
  s.still();
  const [i, ...rest] = left.value,
    well = said.value === now.value.is;
  said.value = null;
  left.value = well ? rest : [...rest, i];
  if (!left.value.length) {
    over.value = true;
    emit('say', t('That is all of them. Well done!'), true);
    return emit('done');
  }
  emit('say', '');
  begin();
}
</script>
<template>
  <div class="dg">
    <Count :at="got" :of="of.of.length" />
    <template v-if="now && !over">
      <h2>{{ of.ask }}</h2>
      <Named v-if="card && told" :of="card" />
      <Leaf v-if="seen && rows" :rows="rows" :size="narrow ? 40 : 50" :at="s.note.value" />
      <Music v-else-if="seen && music" :of="music" :size="54" :at="s.note.value" />
      <Fill v-if="full" :of="full" v-bind="lights" />
      <Lights v-else-if="told && now.meter" :of="lights" :at="s.light.value" />
      <div class="acts">
        <button v-if="now.work || now.music" class="btn soft" @click="hear">
          <Icon :name="s.on.value ? 'pause' : 'volume'" />{{ s.on.value ? t('Stop') : t('Hear it') }}</button
        ><button v-if="told" class="btn main" @click="next">
          {{ left.length > 1 || said !== now.is ? t('Next one') : t('That was the last one') }}
        </button>
      </div>
      <div class="ops" :class="{ three: brief && of.say.length === 3, two: of.say.length === 2 || brief }">
        <button
          v-for="(o, i) in of.say"
          :key="i"
          :class="{ yes: told && i === now.is, no: told && i !== now.is, mine: said === i && i !== now.is }"
          @click="pick(i)"
        >
          <span>{{ o }}</span><Icon v-if="told && i === now.is" name="check" /><Icon
            v-else-if="said === i"
            name="close"
          />
        </button>
      </div>
    </template>
  </div>
</template>
<style scoped>
h2 {
  font-size: clamp(21px, 4.2vw, 28px);
  line-height: 1.2;
  text-align: center;
  text-wrap: balance;
}
.ops {
  display: grid;
  gap: 10px;
}
.two {
  grid-template-columns: 1fr 1fr;
}
.three {
  grid-template-columns: 1fr 1fr 1fr;
}
.ops button {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 60px;
  padding: 8px 14px;
  border-radius: 20px;
  background: var(--card);
  box-shadow: inset 0 0 0 2px var(--line);
  font-size: 19px;
  font-weight: 600;
  line-height: 1.25;
}
@media (max-width: 420px) {
  .three button {
    gap: 4px;
    padding-inline: 4px;
    font-size: 17px;
  }
  .three svg {
    display: none;
  }
}
.ops .no {
  opacity: 0.45;
}
.ops .mine {
  opacity: 1;
  box-shadow: inset 0 0 0 2px var(--flame);
}
.ops .yes {
  background: var(--teal);
  color: #082019;
}
</style>
