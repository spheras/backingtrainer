<script setup lang="ts">
import { computed, ref } from 'vue';
import { drawnLine, isFine, lightsOf } from '../../core/doing';
import { t } from '../../core/i18n';
import type { Page } from '../../core/teachers';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import Lights from './Lights.vue';
import { sounding } from './sounding';
import Todo from './Todo.vue';
/** Two things that are nearly the same, one under the other: each one is heard, as often as one likes, and what changes is seen */
const p = defineProps<{ of: NonNullable<Page['versus']> }>();
const emit = defineEmits<{ done: []; say: [text: string, well?: boolean] }>();
const s = sounding(),
  got = ref(new Set<number>()),
  ways = computed(() =>
    p.of.map((v) => ({ v, music: drawnLine(v), lights: lightsOf(v.meter ?? [4, 4], isFine(v), v.groups) })),
  );
async function hear(i: number) {
  if (s.on.value === `w${i}`) return s.still();
  emit('say', p.of[i].says);
  if (!(await s.line(p.of[i], true, `w${i}`))) return;
  got.value = new Set([...got.value, i]);
  if (got.value.size === p.of.length) emit('done');
}
</script>
<template>
  <div class="dg">
    <Todo
      :text="t('Hear one, and then the other, as many times as you like, and look at the large lights.')"
    />
    <article v-for="(w, i) in ways" :key="i" :class="{ on: s.on.value === `w${i}` }">
      <header>
        <h3>{{ w.v.name }}</h3>
        <button class="btn" :class="got.has(i) || s.on.value ? 'soft' : 'main'" @click="hear(i)">
          <Icon :name="s.on.value === `w${i}` ? 'pause' : 'volume'" />{{
            s.on.value === `w${i}` ? t('Stop') : t('Hear it')
          }}
        </button>
      </header>
      <Music :of="w.music" :size="44" :at="s.on.value === `w${i}` ? s.note.value : -1" />
      <Lights
        :of="(s.on.value === `w${i}` && s.lights.value) || w.lights"
        :at="s.on.value === `w${i}` ? s.light.value : -1"
      />
    </article>
  </div>
</template>
<style scoped>
article {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 10px;
  padding: 12px;
  border-radius: 22px;
  box-shadow: inset 0 0 0 2px var(--line);
}
.on {
  box-shadow: inset 0 0 0 2px var(--amber);
}
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
h3 {
  font: 800 26px/1.1 var(--display);
}
</style>
