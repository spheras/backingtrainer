<script setup lang="ts">
import { computed, ref } from 'vue';
import { t, tone } from '../../core/i18n';
import { READING, RHYTHM, rungs, type Ladder } from '../../core/ladder';
import { back, swap } from '../../core/nav';
import { kids } from '../../core/state';
import type { Line } from '../../core/teachers';
import { practice } from '../../core/training';
import Doing from '../Doing.vue';
import Icon from '../Icon.vue';
import Music from '../Music.vue';
import Teacher from '../Teacher.vue';
import { drawnLine, namesOf } from '../../core/doing';
import { nameOf } from '../../core/snippet';
import { hearing } from '../hearing';
import { player } from '../player';
/** What is new in a rung, before its first score: each figure, to be heard, said and tapped, or the new notes with their names */
const p = defineProps<{ ladder: Ladder; rung: number }>();
const rhythm = p.ladder === 'rhythm',
  title = t(rungs(p.ladder)[p.rung - 1].title),
  play = player(),
  ear = hearing();
const cells = rhythm ? RHYTHM[p.rung - 1].cells : [],
  words = rhythm ? RHYTHM[p.rung - 1].words : [],
  sign = (d: number) => {
    const x = Math.abs(d),
      third = Math.abs(x * 8 - Math.round(x * 8)) > 0.01;
    return `${d < 0 ? 'r' : 'B4'}:${third ? `${Math.round(x * 150) / 100}t` : x}`;
  };
/** Each figure as often as it fits in two bars, to be said and tapped */
const samples = cells.map((c, i) => {
  const eight = !!RHYTHM[p.rung - 1].meters,
    meter: [number, number] = eight ? [6, 8] : Math.abs(c[0]) === 3 ? [3, 4] : [4, 4],
    all = eight ? 3 : meter[0],
    size = c.reduce((a, d) => a + Math.abs(d), 0),
    silent = c.every((d) => d < 0),
    // A rest is heard between notes
    group = silent ? [1, ...c, ...(size === 1 ? [] : [1])] : c,
    many = Math.max(1, Math.floor(all / group.reduce((a, d) => a + Math.abs(d), 0))),
    bar = Array.from({ length: many }, () => group.map(sign)).flat(),
    left = all - many * group.reduce((a, d) => a + Math.abs(d), 0),
    text = [...bar, ...(left ? [`B4:${left}`] : [])].join(' ');
  return {
    line: { music: `${text} | ${text}`, meter, bpm: eight ? 75 : 60 } as Line,
    words: silent
      ? undefined
      : Array.from({ length: 2 }, () => [
          ...Array.from({ length: many }, () => words[i]).flat(),
          ...(left ? ['ta'] : []),
        ]).flat(),
  };
});
/** what is said of the figure that was tapped */
const reply = ref('');
const shown = ref(0),
  fresh = rhythm ? undefined : READING[p.rung - 1],
  /** the new notes, with the signature where they live */ seen: Line | undefined = fresh && {
    music: fresh.fresh,
    key: fresh.keys?.[0] ?? 0,
  },
  names = seen ? namesOf(seen).map((x) => tone(nameOf(x))) : [];
function hear() {
  if (!seen) return;
  void play.play({
    bpm: 70,
    notes: namesOf(seen).map((x, i) => [
      i,
      0.95,
      [0, 2, 4, 5, 7, 9, 11][x.step] + x.alter + 12 * (x.octave + 1),
    ]),
  });
}
const says = computed(
  () =>
    reply.value ||
    (rhythm
      ? cells.length
        ? t('This is what is new. Listen to it, say it aloud, and then tap it.')
        : t('A tie joins two notes: the second one is not struck, only held. Look for them before you begin.')
      : t('Look at what is new before you begin. Say the names aloud.')),
);
/** To the stand, with a whole score: coming back from it, one is on the rung */
const on = () => void swap(practice(p.ladder, p.rung, { met: true }));
</script>
<template>
  <div class="screen">
    <div class="mid ss">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <div>
          <p class="kick">{{ rhythm ? t('Rhythm') : t('Reading') }} · {{ t('Rung {0}', rung) }}</p>
          <h1>{{ title }}</h1>
        </div>
      </header>
      <Teacher :text="says" head="book" :size="kids ? 104 : 84" />
      <section v-if="rhythm && cells.length" class="panel">
        <div v-if="samples.length > 1" class="seg" role="group">
          <button v-for="(_, i) in samples" :key="i" :aria-pressed="shown === i" @click="shown = i">
            {{ i + 1 }}
          </button>
        </div>
        <Doing
          :key="shown"
          :ear="ear"
          :page="{ says: '', clap: { ...samples[shown].line, words: samples[shown].words } }"
          @say="(x, well) => (reply = well ? x : '')"
        />
      </section>
      <section v-else-if="seen" class="panel fr">
        <Music :of="{ ...drawnLine(seen), rhythm: false }" :size="54" />
        <p class="ns">
          <b v-for="(x, i) in names" :key="i">{{ x }}</b>
        </p>
        <button class="btn soft" @click="hear"><Icon name="volume" />{{ t('Hear them') }}</button>
      </section>
      <button class="btn main big" @click="on"><Icon name="play" />{{ t('To the score') }}</button>
    </div>
  </div>
</template>
<style scoped>
.ss {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
.kick {
  color: var(--gold);
  font-weight: 600;
}
h1 {
  font-size: clamp(22px, 4.4vw, 32px);
  line-height: 1.12;
}
.panel {
  margin: 0;
}
.fr {
  display: grid;
  gap: 12px;
}
.fr .btn {
  justify-self: center;
}
.ns {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 8px;
}
.ns b {
  min-width: 54px;
  padding: 6px 12px;
  border-radius: 12px;
  background: var(--card2);
  text-align: center;
  font: 700 20px/1.2 var(--display);
}
</style>
