<script setup lang="ts">
import { computed, shallowRef } from 'vue';
import { cardOf, datedDay, forget, memory, placed, SIDE } from '../core/coach';
import { t } from '../core/i18n';
import { passage, speed, type How, type Place, type Topic } from '../core/memory';
import { go } from '../core/nav';
import { patchState, pieces } from '../core/state';
import { engine } from '../audio/engine';
import Icon from './Icon.vue';
/** What is remembered of the student: what resists, what gets better and what is over. Each place can be played from here, or forgotten. */
const PARTS: [string, How[], string][] = [
  ['It resists you', ['stuck'], 'Nothing resists you now.'],
  ['It is getting better', ['better'], ''],
  ['Overcome', ['over'], ''],
];
const here = computed(() => new Set(pieces.value.map((p) => p.id)));
const parts = computed(() =>
  PARTS.map(([title, how, none]) => ({
    title,
    how: how[0],
    none,
    topics: memory.value.topics.filter((x) => how.includes(x.how === 'good' ? 'over' : x.how)),
    places: memory.value.places.filter((x) => how.includes(x.how) && cardOf(x.piece)),
  })).filter((x) => x.none || x.topics.length || x.places.length),
);
const empty = computed(() => !memory.value.topics.length && !memory.value.places.length);
/** Just forgotten, in case it was not meant */
const gone = shallowRef<{ name: string; back: () => unknown } | null>(null);
function drop(p: Place) {
  gone.value = { name: placed(p), back: forget(p) };
}
function restore() {
  gone.value?.back();
  gone.value = null;
}
const per = (x: number) => Math.round(x * 100);
function play(p: Place) {
  void engine().unlock();
  void patchState(p.piece, { rate: speed(p) });
  void go({ piece: p.piece, stand: true, lesson: false, loop: passage(p), suite: false, flowing: false });
}
const story = (p: Place) =>
  p.how === 'over'
    ? t('It went wrong on {0} days, and since then it comes out', p.days)
    : t('It has gone wrong on {0} days · the last time, {1}', p.days, datedDay(p.last));
const line = (x: Topic) => {
  const n = x.trail.length - 1;
  return x.trail
    .map(
      (v, i) => `${i ? 'L' : 'M'}${(4 + (i / Math.max(1, n)) * 72).toFixed(1)} ${(27 - v * 22).toFixed(1)}`,
    )
    .join('');
};
const where = (x: Topic) =>
  x.at
    .filter((a) => cardOf(a.piece))
    .slice(0, 1)
    .map((a) =>
      t(
        a.bars.length === 1 ? 'Mostly in “{0}”, bar {1}' : 'Mostly in “{0}”, bars {1}',
        cardOf(a.piece)!.title,
        a.bars.map((b) => b + 1).join(', '),
      ),
    )[0] ?? '';
</script>
<template>
  <div class="nb">
    <div v-if="gone" class="row gone" role="status">
      <span class="grow"
        ><b>{{ t('Forgotten') }}</b
        ><small>{{ gone.name }}</small></span
      ><button class="btn soft sm" @click="restore">{{ t('Undo') }}</button>
    </div>
    <div v-if="empty" class="none">
      <Icon name="ear" :size="40" />
      <h3>{{ t('There is nothing to remember yet') }}</h3>
      <p class="dim">
        {{
          t(
            'What goes wrong on several days is written down here, and also what stops going wrong. It helps to let the app listen to you, or to follow you.',
          )
        }}
      </p>
    </div>
    <template v-else>
      <section v-for="s in parts" :key="s.title" :class="s.how">
        <h3>
          <Icon :name="{ stuck: 'loop', better: 'up', over: 'check' }[s.how]" :size="20" />{{ t(s.title) }}
        </h3>
        <p v-if="s.none && !s.topics.length && !s.places.length" class="dim">{{ t(s.none) }}</p>
        <div v-for="x in s.topics" :key="x.id" class="row">
          <span class="grow"
            ><b class="cap">{{ t(SIDE[x.id]) }}</b
            ><small v-if="x.before !== null">{{
              t('{0}% of the notes; before, {1}%', per(x.right), per(x.before))
            }}</small
            ><small v-else>{{ t('{0}% of the notes', per(x.right)) }}</small
            ><small v-if="s.how !== 'over' && where(x)">{{ where(x) }}</small></span
          ><svg v-if="x.trail.length > 2" viewBox="0 0 80 32" width="80" height="32" aria-hidden="true">
            <path :d="line(x)" />
            <circle cx="76" :cy="27 - x.trail.at(-1)! * 22" r="4" />
          </svg>
        </div>
        <div v-for="p in s.places" :key="p.piece + p.bars[0]" class="row">
          <button class="grow pl" :disabled="!here.has(p.piece)" @click="play(p)">
            <b>{{ placed(p) }}</b><small>{{ story(p) }}</small></button
          ><button
            v-if="p.how !== 'over'"
            class="btn soft sm"
            :aria-label="t('Forget {0}', placed(p))"
            @click="drop(p)"
          >
            {{ t('Forget it') }}</button
          ><button
            v-if="here.has(p.piece)"
            class="btn round main"
            :aria-label="t('Play {0}', placed(p))"
            @click="play(p)"
          >
            <Icon name="play" />
          </button>
        </div>
      </section>
      <p class="dim end">
        {{
          t(
            'Only what went wrong on two different days is written down: one slip is nothing. After two days in a row coming out, it is over, and now and then we see whether it stays.',
          )
        }}
      </p>
    </template>
  </div>
</template>
<style scoped>
.nb {
  display: grid;
  gap: 22px;
}
h3 {
  display: flex;
  align-items: center;
  gap: 9px;
  font-size: 20px;
  margin: 0 0 6px;
}
.stuck h3 {
  color: var(--amber);
}
.better h3 {
  color: var(--ink);
}
.over h3 {
  color: var(--teal);
}
.row {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 64px;
  padding: 8px 0;
  border-top: 1px solid rgb(var(--ink-rgb) / 14%);
}
.gone {
  border: 0;
  padding: 8px 16px;
  border-radius: 18px;
  background: rgb(var(--ink-rgb) / 8%);
}
.pl {
  text-align: left;
  min-height: 48px;
}
b {
  display: block;
  font-weight: 600;
}
.cap::first-letter {
  text-transform: uppercase;
}
small {
  display: block;
  color: var(--dim);
  font-size: 15px;
}
.sm {
  padding-inline: 14px;
  min-height: 44px;
  font-size: 15px;
}
svg {
  flex: none;
}
path {
  fill: none;
  stroke: currentcolor;
  stroke-width: 2;
  stroke-linejoin: round;
  opacity: 0.6;
}
circle {
  fill: currentcolor;
}
.none {
  display: grid;
  justify-items: center;
  gap: 10px;
  text-align: center;
  padding: 24px 8px;
}
.none h3 {
  color: var(--ink);
}
.end {
  font-size: 15px;
}
</style>
