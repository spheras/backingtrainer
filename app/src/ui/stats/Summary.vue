<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { lang, plural, t } from '../../core/i18n';
import type { Session } from '../../core/types';
import { day, monday } from '../../core/practice';
import { bars, FIGURES, minutes, month, type Span } from '../../core/stats';
import { hm, past } from '../../core/coach';
import { profile, sessions } from '../../core/state';
import Icon from '../Icon.vue';
import LevelPanel from '../LevelPanel.vue';
import SessionRow from '../SessionRow.vue';
import Bars from '../charts/Bars.vue';
import Figure from '../charts/Figure.vue';
import MonthScore from '../charts/MonthScore.vue';
/** Am I playing enough, for me? The week, the month as music, the time and the level */
const emit = defineEmits<{ session: [Session] }>();
const said = (d: Date, o: Intl.DateTimeFormatOptions) => d.toLocaleDateString(lang.value, o),
  big = (s: string) => s[0].toUpperCase() + s.slice(1);

const week = computed(() => {
  const from = monday(Date.now()).getTime(),
    l = sessions.value.filter((s) => s.at >= from);
  return { min: minutes(l), days: new Set(l.map((s) => day(s.at))).size };
});
const learnt = computed(() => Object.values(past.value.lives).filter((l) => l.now === 'learnt').length);

/* The month */
const today = new Date(),
  shown = ref(new Date(today.getFullYear(), today.getMonth(), 1)),
  weeks = computed(() => month(sessions.value, shown.value.getFullYear(), shown.value.getMonth())),
  days = computed(() => weeks.value.flat().filter((d) => !d.out)),
  sel = ref(day(today)),
  chosen = computed(() => days.value.find((d) => d.key === sel.value)),
  first = computed(() => Math.min(Date.now(), ...sessions.value.map((s) => s.at))),
  older = computed(() => shown.value.getTime() > first.value),
  newer = computed(() => shown.value < new Date(today.getFullYear(), today.getMonth(), 1)),
  all = computed(() => days.value.reduce((a, d) => a + d.minutes, 0));
const turn = (n: number) => {
  shown.value = new Date(shown.value.getFullYear(), shown.value.getMonth() + n, 1);
};
watch(shown, () => {
  sel.value = (days.value.findLast((d) => d.minutes) ?? days.value[0]).key;
});
const key = computed(() =>
  FIGURES.map(([name, top], i) => ({
    name,
    text: !i ? `<${top}` : top === Infinity ? `${FIGURES[i - 1][1]}+ min` : `${FIGURES[i - 1][1]}–${top}`,
  })),
);

/* The time */
const SPANS: [Span, string][] = [
    ['days', '7 days'],
    ['weeks', '5 weeks'],
    ['months', '12 months'],
  ],
  span = ref<Span>('weeks'),
  list = computed(() => bars(sessions.value, span.value)),
  at = ref(4);
watch(span, () => {
  at.value = list.value.length - 1;
});
const items = computed(() =>
  list.value.map((b) => ({
    key: String(b.from.getTime()),
    value: b.minutes,
    name:
      span.value === 'days'
        ? said(b.from, { weekday: 'long', day: 'numeric', month: 'long' })
        : span.value === 'months'
          ? said(b.from, { month: 'long', year: 'numeric' })
          : t(
              'From {0} to {1}',
              said(b.from, { day: 'numeric', month: 'short' }),
              said(b.to, { day: 'numeric', month: 'short' }),
            ),
    short:
      span.value === 'days'
        ? said(b.from, { weekday: 'short' }).slice(0, 3)
        : span.value === 'months'
          ? said(b.from, { month: 'narrow' })
          : said(b.from, { day: 'numeric', month: 'short' }),
  })),
);
const bar = computed(() => list.value[at.value]),
  goal = computed(() => (span.value === 'weeks' && profile.value?.goal) || undefined);
</script>
<template>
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
      <strong class="num">{{ learnt }}</strong><span>{{
        t(learnt === 1 ? 'work learnt' : 'works learnt')
      }}</span>
    </div>
    <div class="panel">
      <strong class="num">{{ hm(minutes(sessions)) }}</strong><span>{{ t('in total') }}</span>
    </div>
  </div>
  <div class="two">
    <section class="panel">
      <div class="row hd">
        <button class="btn soft round" :aria-label="t('Month before')" :disabled="!older" @click="turn(-1)">
          <Icon name="back" />
        </button>
        <div class="grow mid">
          <h2>{{ big(said(shown, { month: 'long', year: 'numeric' })) }}</h2>
          <span class="dim small num">{{ all ? hm(all) : t('no music') }}</span>
        </div>
        <button class="btn soft round" :aria-label="t('Month after')" :disabled="!newer" @click="turn(1)">
          <Icon name="next" />
        </button>
      </div>
      <MonthScore v-model="sel" :weeks="weeks" :say="hm" />
      <ul class="key dim" :aria-label="t('Minutes of each figure')">
        <li v-for="k in key" :key="k.name">
          <Figure :name="k.name" /><span class="num">{{ k.text }}</span>
        </li>
      </ul>
      <div v-if="chosen" class="day" aria-live="polite">
        <p>
          <b>{{ big(said(chosen.date, { weekday: 'long', day: 'numeric', month: 'long' })) }}</b> ·
          {{ chosen.minutes ? hm(chosen.minutes) : t('no music') }}
        </p>
        <SessionRow
          v-for="s in [...chosen.list].sort((a, b) => a.at - b.at)"
          :key="s.id"
          :session="s"
          @open="emit('session', s)"
        />
      </div>
    </section>
    <div>
      <section class="panel">
        <h2>{{ t('Time playing') }}</h2>
        <div class="seg" role="group" :aria-label="t('Time playing')">
          <button v-for="[id, name] in SPANS" :key="id" :aria-pressed="span === id" @click="span = id">
            {{ t(name) }}
          </button>
        </div>
        <Bars
          v-model="at"
          :items="items"
          :say="hm"
          :goal="goal"
          :goal-name="t('your goal')"
          :label="t('Time playing')"
        />
        <p v-if="bar" class="line" aria-live="polite">
          <b>{{ big(items[at].name) }}</b><span class="dim">{{
            bar.minutes
              ? [
                  hm(bar.minutes),
                  span !== 'days' && plural(bar.days, 'day', 'days'),
                  bar.works && plural(bar.works, 'work', 'works'),
                ]
                  .filter(Boolean)
                  .join(' · ')
              : t('no music')
          }}</span>
        </p>
      </section>
      <section class="panel">
        <h2>{{ t('Your level') }}</h2>
        <LevelPanel />
      </section>
    </div>
  </div>
</template>
<style scoped>
.tiles {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}
.tiles .panel {
  padding: 16px 18px;
}
.tiles strong {
  display: block;
  font: 800 clamp(24px, 6.4vw, 30px) / 1.15 var(--display);
}
.tiles span {
  color: var(--dim);
}
.goal {
  height: 8px;
  border-radius: 4px;
  background: color-mix(in srgb, var(--ink) 14%, #0000);
  margin-top: 8px;
  overflow: hidden;
}
.goal i {
  display: block;
  height: 100%;
  background: var(--teal);
  border-radius: 4px;
}
h2 {
  font-size: 21px;
}
section {
  margin-bottom: 12px;
}
section > h2 {
  margin-bottom: 12px;
}
.hd {
  margin-bottom: 10px;
}
.mid {
  text-align: center;
}
.hd :disabled {
  opacity: 0.3;
}
.key {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 2px 10px;
  margin: 4px 0 0;
  padding: 0;
  font-size: 14px;
}
.key li {
  display: flex;
  align-items: center;
}
.key :deep(svg) {
  width: 27px;
  height: 30px;
  margin-right: 1px;
}
.day {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}
.seg {
  margin-bottom: 14px;
}
.line {
  margin-top: 10px;
}
.line span {
  display: block;
}
@media (min-width: 760px) {
  .tiles {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
@media (min-width: 900px) {
  .two {
    display: grid;
    gap: 12px;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    align-items: start;
  }
}
@media (max-width: 480px) {
  /* seven columns that a finger can hit need the room */
  section.panel {
    padding-inline: 12px;
  }
}
</style>
