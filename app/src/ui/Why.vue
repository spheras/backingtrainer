<script setup lang="ts">
import { computed } from 'vue';
import { t, tone } from '../core/i18n';
import { cardOf, dated, past, reason, speedOf } from '../core/coach';
import { asked, profile, sessions } from '../core/state';
import { signature } from '../core/filter';
import { trail } from '../core/stats';
import { usual, type Proposal } from '../core/tutor';
import type { Skill } from '../core/skills';
import { NOTES } from '../audio/pitch';
import Sheet from './Sheet.vue';
import Track from './charts/Track.vue';
import Trail from './charts/Trail.vue';
/** The figures behind a proposal, so that nobody has to believe it */
const p = defineProps<{ offer: Proposal }>();
defineEmits<{ close: [] }>();
const card = computed(() => cardOf(p.offer.piece)!),
  life = computed(() => past.value.lives[p.offer.piece]),
  dots = computed(() => trail(sessions.value, p.offer.piece).slice(-14)),
  me = computed(() => past.value.student.whole.v);
const rows = computed(() => {
  const m = asked.value[p.offer.piece],
    a = p.offer.gap.asks,
    top = m.hi + (profile.value?.transpose ?? 0),
    n = signature(card.value.keyName) ?? 0,
    signs = !n
      ? t('no sharps or flats')
      : Math.abs(n) === 1
        ? t(n > 0 ? 'one sharp' : 'one flat')
        : t(n > 0 ? '{0} sharps' : '{0} flats', Math.abs(n));
  const side = (s: Skill, name: string, said: string) => ({
    s,
    name,
    said,
    at: a[s],
    tick: usual(me.value, s),
  });
  return [
    { s: 'whole', name: t('As a whole'), said: '', at: a.whole, tick: me.value },
    side('high', t('High notes'), t('up to {0}', tone(NOTES[top % 12]) + (Math.floor(top / 12) - 1))),
    side('keys', t('Key'), m.foreign > 0.05 ? t('{0}, and accidentals', signs) : signs),
    side('fingers', t('Fast notes'), t('up to {0} a second', Math.round(m.nps * speedOf(p.offer)))),
    side('leaps', t('Leaps'), t('{0}% of the notes', Math.round(m.leap * 100))),
    side('stamina', t('Breath'), t('{0} s without a rest', Math.round(m.span / speedOf(p.offer)))),
  ];
});
</script>
<template>
  <Sheet :title="card.title" @close="$emit('close')">
    <p class="r">{{ reason(offer) }}</p>
    <p class="dim">
      {{
        t(
          'At {0}% I expect about {1} of every 100 notes to come out right.',
          Math.round(speedOf(offer) * 100),
          Math.round(offer.chance * 100),
        )
      }}
    </p>
    <template v-if="dots.length > 1">
      <h3>{{ t('Your speed, day by day') }}</h3>
      <div class="tr"><Trail :dots="dots" small :label="t('Your speed, day by day')" /></div>
    </template>
    <p v-if="life?.took" class="dim small">
      {{
        t(
          'Last time, on {0}, at {1}%. Played {2} times.',
          dated(life.last),
          Math.round(life.took.rate * 100),
          life.times,
        )
      }}
    </p>
    <h3>{{ t('What it asks for') }}</h3>
    <ul>
      <li v-for="x in rows" :key="x.s">
        <span
          ><b>{{ x.name }}</b
          ><small v-if="x.said">{{ x.said }}</small></span
        ><Track :at="x.at" :tick="x.tick" :label="t('{0}, on a scale of 5', x.at.toFixed(1))" />
      </li>
    </ul>
    <p class="key dim small">
      <span><i class="dot" />{{ t('this work') }}</span
      ><span><i class="tick" />{{ t('usual at your level') }}</span>
    </p>
  </Sheet>
</template>
<style scoped>
.r {
  font-size: 19px;
  margin-bottom: 8px;
}
h3 {
  font-size: 18px;
  margin: 22px 0 8px;
}
.tr {
  --card: var(--bg2);
  margin: 0 0 8px;
}
ul {
  list-style: none;
  margin: 0;
  padding: 0;
  --on-surface: var(--bg2);
}
li {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 14px;
  align-items: center;
  min-height: 48px;
}
b {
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
.key {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 20px;
  margin-top: 10px;
}
.key span {
  display: inline-flex;
  align-items: center;
  gap: 8px;
}
.dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--amber);
}
.tick {
  width: 3px;
  height: 16px;
  border-radius: 2px;
  background: var(--ink);
}
</style>
