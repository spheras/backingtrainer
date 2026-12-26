<script setup lang="ts">
import { lang, t } from '../core/i18n';
import { computed, ref } from 'vue';
import { LEVELS, day, hardest, monday, perDay } from '../core/practice';
import { kids, pieces, profile, sessions, states } from '../core/state';
import { go, tab } from '../core/nav';
import Icon from '../ui/Icon.vue';
import Stars from '../ui/Stars.vue';
const DAYS = 28,
  days = computed(() => perDay(sessions.value, DAYS)),
  sel = ref(DAYS - 1),
  top = computed(() => Math.max(10, ...days.value.map((d) => d.minutes)));
const line = computed(() => [15, 30, 60, 120, 240].find((x) => x >= top.value * 0.6) ?? 240);
const scale = computed(() => Math.max(top.value, line.value) * 1.08);
const week = computed(() => {
  const m = monday(Date.now()).getTime(),
    s = sessions.value.filter((x) => x.at >= m);
  return { min: s.reduce((a, x) => a + x.seconds / 60, 0), days: new Set(s.map((x) => day(x.at))).size };
});
const total = computed(() => sessions.value.reduce((a, s) => a + s.seconds, 0) / 60);
const hm = (m: number) =>
  m > 0 && m < 1
    ? '<1 min'
    : m < 60
      ? `${Math.round(m)} min`
      : `${Math.floor(m / 60)} h ${Math.round(m % 60)} min`;
const list = computed(() =>
  Object.values(states)
    .filter((s) => s.plays)
    .sort((a, b) => b.last - a.last)
    .map((s) => ({ s, p: pieces.value.find((p) => p.id === s.piece) }))
    .map((x) => ({ ...x, title: x.p?.title ?? lost(x.s.piece) }))
    .filter((x) => x.title)
    .slice(0, 12),
);
/** What a piece was called, if its library is off or gone: what was practised is still there */
const lost = (id: string) =>
  id.includes(':') ? sessions.value.findLast((s) => s.piece === id)?.title : undefined;
const levels = computed(() =>
  [1, 2, 3, 4, 5]
    .map((n) => {
      const l = pieces.value.filter((p) => p.level === n);
      return { n, all: l.length, done: l.filter((p) => states[p.id]?.completed).length };
    })
    .filter((x) => x.all),
);
const hard = computed(() =>
  list.value
    .map((x) => ({ ...x, h: hardest(x.s.heat, 9999) }))
    .filter((x) => x.h && x.p)
    .slice(0, 4),
);
const name = (d: Date) => {
  const k = Math.round((new Date().setHours(12, 0, 0, 0) - d.getTime()) / 864e5);
  return k === 0
    ? t('Today')
    : k === 1
      ? t('Yesterday')
      : d.toLocaleDateString(lang.value, { weekday: 'long', day: 'numeric', month: 'long' });
};
const starred = computed(() => Object.values(states).reduce((a, s) => a + s.stars, 0));
</script>
<template>
  <div class="screen">
    <div class="wide">
      <h1>{{ kids ? t('My prizes') : t('Your progress') }}</h1>
      <div v-if="!sessions.length" class="panel empty">
        <Icon name="music" :size="44" />
        <h2>{{ t('What you play will show up here') }}</h2>
        <p class="dim">{{ t('Minutes, speed and the bars that put up a fight.') }}</p>
        <button class="btn main" @click="tab('library')">{{ t('Choose a piece') }}</button>
      </div>
      <template v-else>
        <div class="tiles">
          <div class="panel">
            <strong class="num">{{ hm(week.min) }}</strong><span>{{ t('this week') }}</span>
            <div
              v-if="profile?.goal"
              class="goal"
              role="img"
              :aria-label="t('{0} of {1} minutes', Math.round(week.min), profile.goal)"
            >
              <i :style="{ width: Math.min(100, (week.min / profile.goal) * 100) + '%' }" />
            </div>
          </div>
          <div class="panel">
            <strong class="num">{{ t('{0} of 7', week.days) }}</strong><span>{{ t('days with music') }}</span>
          </div>
          <div class="panel">
            <strong class="num">{{ kids ? starred : hm(total) }}</strong><span>{{
              kids ? t('stars') : t('in total')
            }}</span>
          </div>
        </div>
        <section class="panel">
          <div class="row">
            <h2 class="grow">{{ t('Minutes a day') }}</h2>
            <output
              ><b class="num">{{ hm(days[sel].minutes) }}</b> {{ name(days[sel].date) }}</output
            >
          </div>
          <div class="chart">
            <div class="ref" :style="{ bottom: (line / scale) * 100 + '%' }">
              <span class="num">{{ t('{0} min', line) }}</span>
            </div>
            <button
              v-for="(d, i) in days"
              :key="d.day"
              :class="{ on: i === sel }"
              :aria-label="`${name(d.date)}: ${hm(d.minutes)}`"
              @click="sel = i"
              @pointerenter="sel = i"
            >
              <i :style="{ height: d.minutes ? Math.max(2, (d.minutes / scale) * 100) + '%' : '0' }" />
            </button>
          </div>
          <div class="row ax dim small">
            <span class="grow">{{ t('four weeks ago') }}</span><span>{{ t('today') }}</span>
          </div>
        </section>
        <div class="two">
          <section v-if="list.length" class="panel">
            <h2>{{ t('Speed in each piece') }}</h2>
            <ul>
              <li v-for="x in list" :key="x.s.piece">
                <button class="it" :disabled="!x.p" @click="go({ piece: x.s.piece })">
                  <span class="grow"
                    ><b>{{ x.title }}</b
                    ><span v-if="!x.p" class="dim small">{{ t('Its library is off or gone') }}</span
                    ><span v-if="kids"><Stars :n="x.s.stars" :size="18" /></span
                    ><span v-else class="tr"
                      ><i :style="{ width: Math.min(100, (x.s.best / 1.3) * 100) + '%' }" /><em /></span
                    ><span v-if="x.s.acc !== undefined && !kids" class="dim small">{{
                      t('{0}% of the notes last time', Math.round(x.s.acc * 100))
                    }}</span></span
                  ><span class="num v">{{
                    x.s.best ? Math.round(x.s.best * 100) + ' %' : t('unfinished')
                  }}</span>
                </button>
              </li>
            </ul>
            <p v-if="!kids" class="dim small">{{ t('The line marks the original speed.') }}</p>
          </section>
          <div>
            <section v-if="hard.length" class="panel">
              <h2>{{ t('Hard nuts') }}</h2>
              <ul>
                <li v-for="x in hard" :key="x.s.piece">
                  <button class="it" @click="go({ piece: x.s.piece })">
                    <span class="grow"
                      ><b>{{ x.p!.title }}</b
                      ><span class="dim">{{ t('Bars {0}–{1}', x.h![0] + 1, x.h![1] + 1) }}</span></span
                    ><Icon name="loop" />
                  </button>
                </li>
              </ul>
            </section>
            <section class="panel">
              <h2>{{ t('Finished pieces') }}</h2>
              <div v-for="l in levels" :key="l.n" class="lv">
                <span>{{ t(LEVELS[l.n]) }}</span><span
                  class="dots"
                  role="img"
                  :aria-label="t('{0} of {1}', l.done, l.all)"
                  ><i v-for="k in l.all" :key="k" :class="{ on: k <= l.done }" /></span
                ><span class="num dim">{{ l.done }}/{{ l.all }}</span>
              </div>
            </section>
          </div>
        </div>
      </template>
    </div>
  </div>
</template>
<style scoped>
h1 {
  font-size: clamp(28px, 5vw, 40px);
  margin-bottom: 20px;
}
h2 {
  font-size: 21px;
  margin-bottom: 12px;
}
.empty {
  display: grid;
  justify-items: center;
  text-align: center;
  gap: 12px;
  padding: 56px 24px;
  color: var(--ink);
}
.empty h2 {
  margin: 0;
  font-size: 26px;
}
.tiles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}
.tiles strong {
  display: block;
  font: 800 30px/1.1 var(--display);
}
.tiles span {
  color: var(--dim);
}
.goal {
  height: 8px;
  border-radius: 4px;
  background: #ffffff1f;
  margin-top: 10px;
  overflow: hidden;
}
.goal i {
  display: block;
  height: 100%;
  background: var(--teal);
  border-radius: 4px;
}
section {
  margin-bottom: 12px;
}
output {
  color: var(--dim);
  text-align: right;
}
output b {
  color: var(--ink);
}
.chart {
  position: relative;
  height: 170px;
  display: flex;
  align-items: flex-end;
  gap: 2px;
  border-bottom: 1px solid var(--line);
}
.chart button {
  flex: 1;
  height: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
  min-width: 0;
}
.chart i {
  width: min(100%, 24px);
  background: var(--teal);
  opacity: 0.72;
  border-radius: 4px 4px 0 0;
  transition: opacity 0.15s;
}
.chart .on i {
  opacity: 1;
}
.chart .on {
  background: #ffffff0d;
  border-radius: 6px 6px 0 0;
}
.ref {
  position: absolute;
  inset-inline: 0;
  border-top: 1px solid var(--line);
  pointer-events: none;
}
.ref span {
  position: absolute;
  left: 0;
  top: -23px;
  font-size: 14px;
  color: var(--dim);
}
.ax {
  margin-top: 8px;
}
.two {
  display: grid;
  gap: 12px;
}
@media (min-width: 820px) {
  .two {
    grid-template-columns: 3fr 2fr;
    align-items: start;
  }
}
ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
.it {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  text-align: left;
  min-height: 56px;
}
.it b {
  display: block;
  font-weight: 600;
}
.v {
  min-width: 66px;
  text-align: right;
  color: var(--dim);
}
.tr {
  position: relative;
  display: block;
  height: 8px;
  border-radius: 4px;
  background: #ffffff1a;
  margin-top: 6px;
}
.tr i {
  display: block;
  height: 100%;
  border-radius: 4px;
  background: var(--amber);
}
.tr em {
  position: absolute;
  left: 76.92%;
  top: -3px;
  width: 2px;
  height: 14px;
  background: var(--ink);
}
.lv {
  display: grid;
  grid-template-columns: 120px 1fr auto;
  gap: 10px;
  align-items: center;
  min-height: 36px;
}
.dots {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.dots i {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  background: #ffffff24;
}
.dots .on {
  background: var(--teal);
}
</style>
