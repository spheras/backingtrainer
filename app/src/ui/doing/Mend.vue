<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { drawnLine, mended, namesOf, soundLine, systems, wrongIn } from '../../core/doing';
import { t, tone } from '../../core/i18n';
import { nameOf } from '../../core/snippet';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import { player } from '../player';
import { useTool } from '../tool';
import { tones } from '../tones';
import Count from './Count.vue';
/** Which notes have a sharp or a flat? They are touched on the stave. Without a signature, it sounds wrong until they are all mended. */
const p = defineProps<{ of: NonNullable<Page['mend']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  tool = useTool(),
  play = player(),
  key = tones(),
  names = namesOf(p.of),
  goals = wrongIn(p.of, !!p.of.key),
  wrong = goals.flat(),
  got = ref<number[]>([]),
  many = computed(() => goals.filter((g) => got.value.includes(g[0])).length),
  /** only one that is not it */ no = ref(-1),
  at = ref(-1),
  gathered = ref(false),
  over = computed(() => got.value.length === wrong.length),
  // With its signature, everything is written as it should be: what is asked is to know it
  now = computed(() =>
    p.of.key ? p.of : mended(p.of, gathered.value ? wrong : got.value, gathered.value ? p.of.gather : 0),
  ),
  rows = computed(() => systems(drawnLine(now.value), narrow ? 2 : 4)),
  heard = computed(() => soundLine(now.value, tool.value.instrument.transpose ?? 0));
let timers: number[] = [];
const still = () => {
  timers.forEach(clearTimeout);
  timers = [];
  play.stop();
  at.value = -1;
};
const after = (ms: number, f: () => void) => timers.push(window.setTimeout(f, Math.max(0, ms)));
async function hear() {
  still();
  const x = await play.play(heard.value).catch(() => null);
  if (!x) return;
  heard.value.notes.forEach(([a], i) =>
    after(x.from + (a * 60000) / heard.value.bpm - performance.now(), () => (at.value = i)),
  );
  after(x.to - performance.now(), () => (at.value = -1));
}
function tap(i: number) {
  if (over.value || got.value.includes(i)) return;
  still();
  const x = names[i];
  void key.touch(heard.value.notes[i][2] + (wrong.includes(i) && !p.of.key ? x.alter : 0));
  if (!wrong.includes(i)) {
    no.value = i;
    return emit(
      'say',
      p.of.key
        ? t('The signature says nothing about {0}. Look at which sign it is.', tone(nameOf(x)))
        : t('That {0} was right. Listen again, and follow it with your finger.', tone(nameOf(x))),
    );
  }
  no.value = -1;
  got.value = [...got.value, ...goals.find((g) => g.includes(i))!];
  if (!over.value) return emit('say', t('That is one of them: {0}.', tone(nameOf(x))), true);
  emit('say', p.of.key ? t('You have them all.') : t('Mended! Now it sounds as it should.'), true);
  if (p.of.gather === undefined) emit('done');
  after(900, () => void hear());
}
function gather() {
  still();
  gathered.value = true;
  emit(
    'say',
    t(
      'Look: the signs have gone to the beginning, all in one. It sounds the same, and there is less to read.',
    ),
    true,
  );
  emit('done');
  after(900, () => void hear());
}
onMounted(() => p.of.key || after(900, () => void hear()));
onBeforeUnmount(still);
</script>
<template>
  <div class="dg">
    <Count :at="many" :of="goals.length" />
    <Leaf
      :rows="rows"
      :size="narrow ? 52 : 56"
      :at="at"
      :light="gathered ? undefined : got"
      :how="no < 0 ? undefined : names.map((_, k) => (k === no ? 'no' : ''))"
      :sign="gathered ? 'key' : undefined"
      :touch="!over"
      @tap="tap"
    />
    <div class="acts">
      <button class="btn soft" @click="hear"><Icon name="volume" />{{ t('Hear it') }}</button
      ><button v-if="over && of.gather !== undefined && !gathered" class="btn main" @click="gather">
        {{ t('Write them only once') }}
      </button>
    </div>
  </div>
</template>
