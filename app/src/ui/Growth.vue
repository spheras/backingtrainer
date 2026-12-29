<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import {
  because,
  goBack,
  itIsNot,
  itIsThere,
  leaveIt,
  lines,
  looking,
  lookAfter,
  proposals,
  setGoals,
  setLooks,
  wantsGoals,
  wantsLooks,
} from '../core/goals';
import { G } from '../core/growth';
import { t } from '../core/i18n';
import { album, openAlbum } from '../core/looks';
import { canRecord } from '../audio/hark';
import { exerciseOf, goals } from '../core/teacher';
import { playAlone } from './alone';
import Icon from './Icon.vue';
import LookBack from './LookBack.vue';
import Toggle from './Toggle.vue';
/** Progress of one's own: what is looked after these weeks, what the teacher proposes, whether a step is there already, and where one is on each
 *  thread (docs/design/growth.md). */
const ripe = computed(() => lines.value.filter((x) => x.ripe && x.goal)),
  mine = computed(() => lines.value.filter((x) => x.goal)),
  full = computed(() => goals.value.length >= G.goals);
/** The thread that is open, to see all of it */
const open = ref('');
/** The look back of the month, or those there have been */
const looks = ref<'' | 'now' | 'past'>('');
onMounted(openAlbum);
function play(step: (typeof goals.value)[number]['step'] | null) {
  const piece = step && exerciseOf(step);
  if (piece) playAlone(piece);
}
</script>
<template>
  <LookBack v-if="looks" :past="looks === 'past'" @done="looks = ''" />
  <div v-else class="gr">
    <section v-if="looking" class="ask">
      <h3>{{ t('Shall we look back?') }}</h3>
      <p>{{ t('Three things recorded, to hear how you play now and how you played before.') }}</p>
      <div class="acts">
        <button class="btn main" @click="looks = 'now'"><Icon name="mic" />{{ t('Let us do it') }}</button>
      </div>
    </section>
    <section v-for="x in ripe" :key="x.thread.id" class="ask">
      <p class="kick">{{ x.thread.title }}</p>
      <h3>{{ t('Is it there already?') }}</h3>
      <p>{{ x.step!.sign }}</p>
      <div class="acts">
        <button class="btn main" @click="itIsThere(x.thread, x.step!)">
          <Icon name="check" />{{ t('Yes, it is there') }}</button
        ><button class="btn soft" @click="itIsNot(x.thread, x.step!)">{{ t('Not yet') }}</button>
      </div>
    </section>
    <section v-if="mine.length">
      <h3>{{ t('What we work on these weeks') }}</h3>
      <div v-for="x in mine" :key="x.thread.id" class="card">
        <p class="kick">{{ x.thread.title }}</p>
        <b>{{ x.step!.title }}</b>
        <p>{{ x.step!.aim }}</p>
        <p class="dots" role="img" :aria-label="t('{0} days of {1}', x.days, G.days)">
          <i v-for="n in G.days" :key="n" :class="{ on: n <= x.days }" />
        </p>
        <div class="acts">
          <button class="btn main" @click="play(x.step)"><Icon name="play" />{{ t('Play') }}</button
          ><button class="btn soft" @click="leaveIt(x.thread)">{{ t('Leave it for now') }}</button>
        </div>
      </div>
    </section>
    <section v-if="proposals.length && !full">
      <h3>{{ mine.length ? t('And also, if you like') : t('What I propose') }}</h3>
      <div v-for="x in proposals" :key="x.thread.id" class="card">
        <p class="kick">{{ x.thread.title }}</p>
        <b>{{ x.step.title }}</b>
        <p>{{ x.step.aim }}</p>
        <p class="dim">{{ because(x.because) }}</p>
        <div class="acts">
          <button class="btn main" @click="lookAfter(x.thread)">{{ t('Let us work on it') }}</button><button
            class="btn soft"
            @click="leaveIt(x.thread)"
          >
            {{ t('Another one') }}
          </button>
        </div>
      </div>
    </section>
    <section>
      <h3>{{ t('What is never finished') }}</h3>
      <p class="dim">
        {{
          t(
            'The course goes on by itself. This is worked on for years, a little every day, and in each thing you are where you are.',
          )
        }}
      </p>
      <div v-for="x in lines" :key="x.thread.id" class="line">
        <button
          class="row"
          :aria-expanded="open === x.thread.id"
          @click="open = open === x.thread.id ? '' : x.thread.id"
        >
          <span class="grow"
            ><b>{{ x.thread.title }}</b
            ><small>{{
              x.over
                ? t('You have all of it')
                : x.step
                  ? `${x.n}/${x.of} · ${x.step.title}`
                  : t('When the course gets to its notes')
            }}</small></span
          ><Icon name="next" :size="20" />
        </button>
        <div v-if="open === x.thread.id" class="in">
          <p>{{ x.thread.why }}</p>
          <template v-if="x.step">
            <p>{{ x.step.aim }}</p>
            <p class="dim">{{ t('How to know: {0}', x.step.sign) }}</p>
            <div class="acts">
              <button class="btn soft" @click="play(x.step)"><Icon name="play" />{{ t('Play') }}</button
              ><button v-if="!x.goal && wantsGoals" class="btn soft" @click="lookAfter(x.thread)">
                {{ t('Let us work on it') }}</button
              ><button v-if="!x.closed" class="btn soft" @click="itIsThere(x.thread, x.step!)">
                {{ t('I can do it already') }}</button
              ><button v-if="x.n > 1" class="btn soft" @click="goBack(x.thread, x.step!)">
                {{ t('Back one step') }}
              </button>
            </div>
          </template>
        </div>
      </div>
    </section>
    <button v-if="album.length" class="row" @click="looks = 'past'">
      <Icon name="ear" /><span class="grow"
        ><b>{{ t('Yourself, before') }}</b
        ><small>{{ t('What we have recorded each month') }}</small></span
      ><Icon name="next" :size="20" />
    </button>
    <Toggle
      v-if="canRecord()"
      :model-value="wantsLooks"
      :label="t('A look back each month')"
      :note="t('Three things recorded, that never leave this device')"
      @update:model-value="setLooks"
    />
    <Toggle
      :model-value="wantsGoals"
      :label="t('Goals beside the course')"
      :note="t('Without them, the class has only what the course says')"
      @update:model-value="setGoals"
    />
  </div>
</template>
<style scoped>
.gr {
  display: grid;
  gap: 24px;
}
section {
  display: grid;
  gap: 10px;
}
h3 {
  font: 700 20px/1.25 var(--display);
}
.card,
.ask {
  display: grid;
  gap: 6px;
  padding: 16px;
  border-radius: 22px;
  background: var(--card2);
}
.card > b {
  font: 700 18px/1.3 var(--display);
}
.kick {
  color: var(--dim);
  font-size: 14px;
}
.dots {
  display: flex;
  gap: 6px;
  margin: 4px 0;
}
.dots i {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  box-shadow: inset 0 0 0 2px var(--line);
}
.dots .on {
  background: var(--teal);
  box-shadow: none;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 6px;
}
.line .row {
  width: 100%;
  text-align: left;
}
.row small {
  display: block;
  color: var(--dim);
}
.in {
  display: grid;
  gap: 8px;
  padding: 4px 4px 12px;
}
</style>
