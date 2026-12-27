<script lang="ts">
import { ref as keep } from 'vue';
import type { Family } from '../core/drills';
/** Survives going into an exercise and coming back */
const stage = keep(0),
  family = keep<Family | ''>('');
</script>
<script setup lang="ts">
import { computed } from 'vue';
import { t, tone } from '../core/i18n';
import { pieces, profile, settings, stateOf, states } from '../core/state';
import { go } from '../core/nav';
import { lessons } from '../core/notes';
import { instrument } from '../core/teachers';
import { LEVELS } from '../core/practice';
import { FAMILIES, familyOf, noteName, paint, read, write } from '../core/drills';
import { drillCard, FAMILY_NAMES, fit, keyTime, nextStep, sleepy, way } from '../core/exercises';
import Games from '../ui/Games.vue';
import DrillCover from '../ui/DrillCover.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
/** The third shelf of the library: the way that the teacher has chosen, if they have, and the bench for one's own */
defineProps<{ opened: string | null }>();
const SHOWN: Record<Family, string> = {
  sound: 'x.swell.G.major.5.tongued',
  scales: 'x.scale.D.major.1.legato',
  arpeggios: 'x.arpeggio.F.major.2.three1',
  patterns: 'x.thirds.C.major.1.slur2',
  tongue: 'x.turns.G.major.1.two2',
};
const done = (id: string) => !!states[id]?.completed,
  tally = (l: { id: string }[]) => ({ done: l.filter((s) => done(s.id)).length, all: l.length });
const steps = computed(() => way.value.map((s) => ({ ...s, family: familyOf(read(s.id)!) })));
const next = computed(() => drillCard(nextStep(states, profile.value?.level ?? 1))),
  here = computed(() => steps.value.findIndex((s) => s.id === next.value?.id)),
  begun = computed(() => steps.value.some((s) => done(s.id))),
  level = computed(() => stage.value || (steps.value[here.value]?.level ?? 1));
const stages = computed(() =>
    [1, 2, 3, 4, 5].map((n) => ({ n, ...tally(steps.value.filter((s) => s.level === n)) })),
  ),
  families = computed(() =>
    FAMILIES.map((f) => ({ f, ...tally(steps.value.filter((s) => s.family === f)) })),
  );
/** One stage of the path, or all that there is of a family */
const list = computed(() =>
  steps.value
    .filter((s) => (family.value ? s.family === family.value : s.level === level.value))
    .map((s) => ({ ...s, card: drillCard(s.id)! })),
);
const bench = computed(() => read(settings.bench) ?? read(SHOWN.scales)!),
  rare = computed(() =>
    sleepy(keyTime(states, pieces.value), 'major', profile.value?.level ?? 1, bench.value.key),
  );
/** Whoever follows the path comes back to the place where it is */
function onward() {
  stage.value = 0;
  family.value = '';
  void go({ piece: next.value!.id });
}
function toBench(key?: string) {
  if (key) settings.bench = write(fit({ ...bench.value, mode: 'major', key }));
  void go({ bench: true });
}
</script>
<template>
  <div class="ex">
    <div class="own">
      <button v-if="next" class="hero press" @click="onward">
        <span class="art"><DrillCover :card="next" wide /></span
        ><span class="ov"
          ><small>{{
            begun ? t('Next on your path: {0} of {1}', here + 1, steps.length) : t('Your path begins here')
          }}</small
          ><strong>{{ next.title }}</strong
          ><span>{{ next.about }}</span></span
        >
      </button>
      <div class="pair">
        <button class="do press" @click="toBench()">
          <svg viewBox="-26 -26 52 52" width="52" height="52" aria-hidden="true">
            <circle
              v-for="k in 12"
              :key="k"
              :cx="19 * Math.sin((k * Math.PI) / 6)"
              :cy="-19 * Math.cos((k * Math.PI) / 6)"
              :r="k === 2 ? 5.5 : 3.6"
              :fill="k === 2 ? 'var(--amber)' : 'currentColor'"
              :opacity="k === 2 ? 1 : 0.5"
            /></svg
          ><b>{{ t('Make your own') }}</b
          ><small>{{ t('Choose the key, the range and the articulation') }}</small></button
        ><button class="do press" @click="toBench(rare)">
          <strong>{{ tone(noteName(rare)) }}</strong><b>{{ t('A key you hardly play') }}</b
          ><small>{{ t('Take it to the bench') }}</small>
        </button>
      </div>
      <button v-if="lessons.length" class="do press its" @click="go({ learn: '' })">
        <b>{{ instrument.title }}</b><small>{{ t('Its notes, one by one, and the lessons') }}</small>
      </button>
      <button class="do press its" @click="go({ exam: '' })">
        <b>{{ t('Exams') }}</b><small>{{
          t('Reading, rhythm, theory, positions and works, by grades')
        }}</small>
      </button>
      <h2>{{ t('Games') }}</h2>
      <div class="panel ga"><Games answer /></div>
      <h2 v-if="next">{{ t('By family') }}</h2>
      <div v-if="next" class="fams">
        <button
          v-for="x in families"
          :key="x.f"
          class="fa press"
          :aria-pressed="family === x.f"
          @click="family = family === x.f ? '' : x.f"
        >
          <span class="art"><DrillCover :card="drillCard(SHOWN[x.f])!" /></span
          ><b>{{ t(FAMILY_NAMES[x.f]) }}</b
          ><span class="bar"
            ><i :style="{ transform: `scaleX(${x.done / (x.all || 1)})`, background: paint(x.f)[2] }" /></span
          ><small class="num">{{ t('{0} of {1}', x.done, x.all) }}</small>
        </button>
      </div>
    </div>
    <div v-if="next" class="way">
      <h2 class="hd">
        <span>{{ family ? t(FAMILY_NAMES[family]) : t('The path') }}</span><button
          v-if="family"
          @click="family = ''"
        >
          {{ t('See the whole path') }}
        </button>
      </h2>
      <div v-if="!family" class="stages" role="group" :aria-label="t('Level')">
        <button v-for="x in stages" :key="x.n" :aria-pressed="x.n === level" @click="stage = x.n">
          <Level :n="x.n" /><span>{{ t(LEVELS[x.n]) }}</span
          ><span class="bar"><i :style="{ transform: `scaleX(${x.done / (x.all || 1)})` }" /></span>
        </button>
      </div>
      <ol>
        <li v-for="s in list" :key="s.id" :class="{ done: done(s.id), here: s.id === next.id }">
          <button class="st press" :data-id="s.id" @click="go({ piece: s.id })">
            <span class="art" :style="opened === s.id ? { viewTransitionName: 'cover' } : undefined"
              ><DrillCover :card="s.card" /></span
            ><span class="tx"
              ><b>{{ s.card.title }}</b
              ><small>{{ s.card.about }}</small
              ><em v-if="s.id === next.id">{{ t('You are here') }}</em
              ><em v-else-if="done(s.id)" class="num">{{ Math.round(stateOf(s.id).best * 100) }} %</em></span
            ><i v-if="done(s.id)" class="ok"><Icon name="check" :size="17" /></i>
          </button>
        </li>
      </ol>
    </div>
  </div>
</template>
<style scoped>
h2 {
  font-size: 24px;
  margin: 26px 0 10px;
}
small {
  color: var(--dim);
  font-size: 15px;
  line-height: 1.35;
}
.art {
  display: block;
  overflow: hidden;
  contain: paint;
}
.hero {
  position: relative;
  display: block;
  width: 100%;
  border-radius: 28px;
  overflow: hidden;
  text-align: left;
  background: var(--card);
}
.hero .art {
  height: clamp(150px, 24vh, 220px);
}
.ov {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 14px 20px 18px;
}
.ov small {
  color: var(--amber);
  font-size: 16px;
  font-weight: 600;
}
.ov strong {
  font: 800 clamp(25px, 5vw, 34px)/1.05 var(--display);
}
.pair {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-top: 12px;
}
.do {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 3px;
  padding: 16px;
  border-radius: var(--r);
  background: var(--card);
  text-align: left;
}
.do svg,
.do strong {
  height: 52px;
  margin-bottom: 8px;
}
.do strong {
  font: 800 46px/52px var(--display);
  color: var(--amber);
}
.do b,
.fa b {
  font: 700 17px/1.15 var(--display);
}
.its {
  width: 100%;
  margin-top: 12px;
}
.fams {
  display: grid;
  grid-template-columns: repeat(5, 116px);
  gap: 12px;
  overflow-x: auto;
  scrollbar-width: none;
  margin-inline: -20px;
  padding: 4px 20px;
}
.fams::-webkit-scrollbar {
  display: none;
}
.fa {
  display: grid;
  gap: 5px;
  text-align: left;
  align-content: start;
}
.fa .art {
  aspect-ratio: 1;
  border-radius: 18px;
  margin-bottom: 3px;
  transition: box-shadow 0.2s;
}
.fa[aria-pressed='true'] .art {
  box-shadow:
    0 0 0 3px var(--bg),
    0 0 0 6px var(--amber);
  contain: none;
}
.bar {
  display: block;
  height: 5px;
  border-radius: 3px;
  background: #ffffff1f;
  overflow: hidden;
}
.bar i {
  display: block;
  height: 100%;
  background: var(--amber);
  transform-origin: left;
  transition: transform 0.4s var(--ease);
}
.hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.hd button {
  min-height: 44px;
  margin-block: -8px;
  color: var(--amber);
  font: 600 16px var(--body);
}
.stages {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 4px;
  padding: 4px;
  border-radius: 20px;
  background: var(--bg2);
  margin-bottom: 18px;
}
.stages button {
  display: grid;
  justify-items: center;
  align-content: center;
  gap: 5px;
  min-height: 74px;
  padding: 8px 5px;
  border-radius: 16px;
  color: var(--dim);
  font-weight: 600;
  font-size: clamp(11.5px, 3.3vw, 15px);
  line-height: 1.1;
}
.stages .bar {
  width: 100%;
  max-width: 52px;
}
.stages [aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
.stages [aria-pressed='true'] .bar {
  background: #0000002b;
}
.stages [aria-pressed='true'] .bar i {
  background: #c2573a;
}
ol {
  list-style: none;
  margin: 0;
  padding: 0;
}
/* The covers are strung on a line, like beads */
li {
  position: relative;
  padding-bottom: 16px;
  contain-intrinsic-size: auto 104px;
  content-visibility: auto;
}
li:not(:last-child)::before {
  content: '';
  position: absolute;
  left: 37px;
  top: 40px;
  bottom: -6px;
  width: 4px;
  background: #ffffff24;
}
li.done:not(:last-child)::before {
  background: var(--amber);
}
.st {
  position: relative;
  display: grid;
  grid-template-columns: 78px minmax(0, 1fr);
  gap: 15px;
  width: 100%;
  text-align: left;
  align-items: center;
}
.st .art {
  width: 78px;
  height: 78px;
  border-radius: 20px;
}
.here .art {
  box-shadow:
    0 0 0 3px var(--bg),
    0 0 0 6px var(--amber);
  contain: none;
}
li.here {
  content-visibility: visible;
}
.tx {
  display: grid;
  gap: 2px;
}
.tx b {
  font: 700 18px/1.2 var(--display);
}
em {
  font-style: normal;
  font-weight: 600;
  font-size: 15px;
  color: var(--amber);
}
.ok {
  position: absolute;
  left: 57px;
  top: calc(50% - 46px);
  display: grid;
  place-items: center;
  width: 27px;
  height: 27px;
  border-radius: 50%;
  background: var(--amber);
  color: #2a1c04;
  box-shadow: 0 0 0 3px var(--bg);
}
@media (min-width: 640px) {
  .fams {
    grid-template-columns: repeat(5, minmax(0, 1fr));
    margin-inline: 0;
    padding-inline: 0;
    overflow: visible;
  }
}
@media (min-width: 1000px) {
  .ex {
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 48px;
    align-items: start;
  }
  .way h2 {
    margin-top: 4px;
  }
  .fa b {
    font-size: 15px;
  }
}
.ga {
  margin: 0;
}
.ga :deep(.row) {
  width: 100%;
  min-height: 56px;
  text-align: left;
}
</style>
