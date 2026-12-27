<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import { drawnLine, soundLine, systems } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Beat, Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Leaf from '../Leaf.vue';
import { player } from '../player';
import { useTool } from '../tool';
/** Music on the wall, and a teacher who explains it without hurry: the music stays, what is spoken of lights up, and one goes on when one likes */
const p = defineProps<{ of: NonNullable<Page['tell']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const narrow = matchMedia('(max-width: 520px)').matches,
  tool = useTool(),
  play = player(),
  /** 0 is what the page itself says */ n = ref(0),
  at = ref(-1),
  beat = computed<Partial<Beat>>(() => p.of.beats[n.value - 1] ?? { hear: p.of.hear }),
  last = computed(() => n.value === p.of.beats.length),
  rows = computed(() => systems(drawnLine(p.of), narrow ? 2 : 4)),
  /** where one has to look */ row = computed(() => {
    const i = at.value >= 0 ? at.value : (beat.value.notes?.[0] ?? 0);
    return rows.value.findIndex((s) => i < s.to);
  }),
  heard = computed(() => soundLine(p.of, tool.value.instrument.transpose ?? 0));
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
function go(k: number) {
  still();
  n.value = k;
  emit('say', beat.value.says ?? '');
  if (beat.value.hear) after(700, () => void hear());
  if (last.value) emit('done');
}
onMounted(() => go(0));
onBeforeUnmount(still);
</script>
<template>
  <div class="dg">
    <figure>
      <Leaf
        :rows="rows"
        :size="narrow ? 48 : 52"
        :room="narrow ? 3 : undefined"
        :row="row"
        :at="at"
        :light="beat.notes"
        :sign="beat.sign"
      />
      <figcaption v-if="of.by">{{ of.by }}</figcaption>
    </figure>
    <div class="acts">
      <button v-if="n" class="btn soft" @click="go(n - 1)">{{ t('Say that again') }}</button><button
        class="btn soft"
        @click="hear"
      >
        <Icon name="volume" />{{ t('Hear it') }}</button
      ><button v-if="!last" class="btn main" @click="go(n + 1)">{{ t('Go on') }}</button>
    </div>
    <p class="pt" role="img" :aria-label="t('{0} of {1}', n + 1, of.beats.length + 1)">
      <i v-for="i in of.beats.length + 1" :key="i" :class="{ on: i <= n + 1 }" />
    </p>
  </div>
</template>
<style scoped>
figure {
  display: grid;
  gap: 8px;
  margin: 0;
}
figcaption {
  text-align: center;
  color: var(--dim);
  font-size: 16px;
}
.pt {
  display: flex;
  justify-content: center;
  gap: 8px;
}
.pt i {
  width: 9px;
  height: 9px;
  border-radius: 50%;
  background: var(--line);
}
.pt .on {
  background: var(--amber);
}
</style>
