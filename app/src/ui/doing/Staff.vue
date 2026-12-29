<script setup lang="ts">
import { computed, onBeforeUnmount, ref } from 'vue';
import { drawnLine, lineNames, soundLine } from '../../core/doing';
import { t, tone } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import { player } from '../player';
import Todo from './Todo.vue';
import { useTool } from '../tool';
import { tones } from '../tones';
/** A line of music to look at. Each note sounds when it is touched, and says its name. */
const p = defineProps<{ of: NonNullable<Page['staff']> }>();
const emit = defineEmits<{ done: [] }>();
const tool = useTool(),
  up = computed(() => tool.value.instrument.transpose ?? 0),
  heard = computed(() => ({ ...soundLine(p.of, up.value), exact: true })),
  notes = computed(() => heard.value.notes.map((n) => n[2])),
  names = computed(() => lineNames(p.of)),
  line = computed(() => drawnLine(p.of)),
  key = tones(),
  play = player(),
  at = ref(-1),
  seen = ref(new Set<number>());
let timers: number[] = [];
const still = () => {
  timers.forEach(clearTimeout);
  timers = [];
  play.stop();
};
function tap(i: number) {
  still();
  at.value = i;
  void key.touch(notes.value[i]);
  seen.value = new Set([...seen.value, i]);
  if (seen.value.size >= Math.ceil(notes.value.length / 2)) emit('done');
}
async function hear() {
  still();
  const x = await play.play(heard.value).catch(() => null);
  if (!x) return;
  const after = (ms: number, f: () => void) =>
    timers.push(window.setTimeout(f, Math.max(0, ms - performance.now())));
  heard.value.notes.forEach(([a], i) => after(x.from + (a * 60000) / heard.value.bpm, () => (at.value = i)));
  after(x.to, () => {
    at.value = -1;
    emit('done');
  });
}
onBeforeUnmount(still);
</script>
<template>
  <div class="dg">
    <Todo
      :text="t('Touch the notes, one by one, to hear them. Or hear all of them with the button below.')"
    />
    <Music :of="line" :at="at" :size="60" touch @tap="tap" />
    <div class="ns">
      <button
        v-for="(_, i) in notes"
        :key="i"
        :class="{ now: i === at }"
        :aria-label="t('Note {0}', i + 1)"
        @click="tap(i)"
      >
        {{ of.names || seen.has(i) ? tone(names[i]) : '?' }}
      </button>
    </div>
    <button class="btn soft mid1" @click="hear"><Icon name="volume" />{{ t('Hear all of it') }}</button>
  </div>
</template>
<style scoped>
.ns {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}
.ns button {
  min-width: 50px;
  min-height: 48px;
  padding: 0 8px;
  border-radius: 15px;
  background: var(--card2);
  font: 700 20px/1 var(--display);
}
.ns .now {
  background: var(--amber);
  color: var(--on);
}
</style>
