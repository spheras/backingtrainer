<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import type { PieceInfo } from '../core/types';
import { anatomy, rush, shown, traits } from '../core/skills';
import { rungsOf } from '../core/figures';
import { FLUTE, instrument } from '../core/teachers';
import { written } from '../core/filter';
import { facts, SIDES } from './sides';
import Level from './Level.vue';
/** Why a work has its level, side by side: how hard each one is, the hardest first, with the figure that says so */
const p = defineProps<{ of: PieceInfo; /** semitones from what sounds to what is written */ up: number }>();
const rows = computed(() => {
  const { solo, meter, beat, keyName } = p.of,
    midi = solo.map((n) => n[2]),
    { long } = anatomy(p.of),
    m = {
      ...traits(p.of, 0),
      ...rungsOf({ solo, meter, beat, keyName, held: true }),
    },
    // In words, the last note of all, even if it comes only once
    says = facts(
      { ...m, hi: Math.max(...midi), lo: Math.min(...midi) },
      written(p.of.keyName, p.up),
      1,
      p.up,
    ),
    // How hard a high or a low note is depends on the instrument, and what is known is that of the flute
    own = instrument.value.id === FLUTE.id;
  return shown(m, rush(long, p.of.duration))
    .map(([s, n]) => ({
      s,
      name: t(SIDES[s]),
      said: says[s],
      n: own || (s !== 'high' && s !== 'low') ? n : 0,
    }))
    .sort((a, b) => b.n - a.n);
});
</script>
<template>
  <section class="panel ak">
    <h2>{{ t('What it asks for') }}</h2>
    <p class="dim">{{ t('Each thing by itself, at its written speed. The level is that of the whole.') }}</p>
    <ul>
      <li v-for="x in rows" :key="x.s">
        <span class="grow"
          ><b>{{ x.name }}</b
          ><small v-if="x.said">{{ x.said }}</small></span
        ><Level v-if="x.n" :n="x.n" text />
      </li>
    </ul>
  </section>
</template>
<style scoped>
.ak {
  margin: 18px 0;
}
h2 {
  font-size: 21px;
  margin-bottom: 4px;
}
ul {
  list-style: none;
  margin: 10px 0 0;
  padding: 0;
}
li {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 48px;
}
li + li {
  border-top: 1px solid var(--line);
}
li > :last-child {
  flex: none;
}
.grow {
  flex: 1;
  min-width: 0;
  padding: 6px 0;
}
.grow b {
  display: block;
  font-weight: 600;
  line-height: 1.2;
}
small {
  display: block;
  color: var(--dim);
  font-size: 14px;
  line-height: 1.25;
}
</style>
