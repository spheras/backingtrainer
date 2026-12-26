<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { plural, t } from '../core/i18n';
import type { Session } from '../core/types';
import { cardOf, dated, datedDay, hm, past } from '../core/coach';
import { dayNo } from '../core/tutor';
import { pieces, sessions, stateOf } from '../core/state';
import { pieceInfo } from '../core/content';
import { fastest, resists, trail } from '../core/stats';
import { go } from '../core/nav';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
import SessionRow from './SessionRow.vue';
import Strip from './charts/Strip.vue';
import Trail from './charts/Trail.vue';
/** All that is known of one work: how its speed goes, where it resists, and each time it was played */
const p = defineProps<{ piece: string }>();
const emit = defineEmits<{ close: []; session: [Session] }>();
const card = computed(() => cardOf(p.piece)),
  here = computed(() => pieces.value.find((x) => x.id === p.piece)),
  st = computed(() => stateOf(p.piece)),
  life = computed(() => past.value.lives[p.piece]),
  mine = computed(() => sessions.value.filter((s) => s.piece === p.piece).sort((a, b) => b.at - a.at)),
  whole = computed(() => trail(sessions.value, p.piece)),
  dots = computed(() => whole.value.slice(-30)),
  dot = ref(dots.value.length - 1),
  bars = ref(0),
  strip = computed(() => (bars.value ? resists(sessions.value, p.piece, bars.value) : null)),
  some = ref<[number, number] | null>(null),
  all = ref(false);
onMounted(async () => {
  if (here.value) bars.value = (await pieceInfo(here.value).catch(() => null))?.bars ?? 0;
});
const how = computed(() => {
  const l = life.value;
  if (!l) return '';
  if (l.now === 'learnt') {
    const next = dayNo(l.last) + Math.round(l.every);
    return (
      t('You learnt it on {0}.', dated(l.learnt!, true)) +
      ' ' +
      (next > dayNo(Date.now())
        ? t('I will bring it back around {0}.', datedDay(next))
        : t('It is time to play it again.'))
    );
  }
  if ((l.until ?? 0) > dayNo(Date.now())) return t('Resting until {0}.', datedDay(l.until!));
  return l.now === 'working' ? t('You are working on it.') : t('You have tried it.');
});
const open = (loop: [number, number] | null = null) => {
  emit('close');
  void go(loop ? { piece: p.piece, stand: true, loop, suite: false, flowing: false } : { piece: p.piece });
};
const mistakes = computed(() =>
  some.value && strip.value
    ? strip.value.bad.slice(some.value[0], some.value[1] + 1).reduce((a, x) => a + x, 0)
    : 0,
);
</script>
<template>
  <Sheet :title="card?.title ?? piece" @close="emit('close')">
    <p class="dim">
      {{ how
      }}<template v-if="!here && piece.includes(':')"> {{ t('Its library is off or gone') }}.</template>
    </p>
    <dl>
      <div>
        <dt>{{ t('Practised') }}</dt>
        <dd class="num">{{ hm(st.seconds / 60) }}</dd>
      </div>
      <div>
        <dt>{{ t('To the end') }}</dt>
        <dd class="num">{{ plural(st.completed, 'time', 'times') }}</dd>
      </div>
      <div v-if="whole.length">
        <dt>{{ t('Your best speed') }}</dt>
        <dd class="num">
          {{ Math.round(fastest(whole) * 100) }} %{{ whole.some((d) => d.clean) ? ' ' + t('clean') : '' }}
        </dd>
      </div>
    </dl>
    <template v-if="dots.length">
      <h3>{{ t('Your speed, day by day') }}</h3>
      <Trail v-model="dot" :dots="dots" :label="t('Your speed, day by day')" />
      <div v-if="dots.length > 1" class="ends dim small">
        <span>{{ dated(dots[0].at) }}</span><span>{{ dated(dots.at(-1)!.at) }}</span>
      </div>
      <p v-if="dots[dot]" class="say">
        <b>{{ dated(dots[dot].at) }}</b> · {{ Math.round(dots[dot].rate * 100) }} % ·
        {{ dots[dot].clean ? t('clean') : t('not clean yet') }}
      </p>
      <p class="key dim small">
        <span><i class="c" />{{ t('clean') }}</span
        ><span><i />{{ t('not clean yet') }}</span>
      </p>
    </template>
    <template v-if="strip?.heard">
      <h3>{{ t('Where it resists') }}</h3>
      <Strip v-model="some" :bad="strip.bad" />
      <div v-if="some" class="row at">
        <p class="grow">
          <b>{{ t('Bars {0}–{1}', some[0] + 1, some[1] + 1) }}</b> ·
          {{ plural(mistakes, 'mistake heard', 'mistakes heard') }}
        </p>
        <button class="btn soft" @click="open(some)"><Icon name="loop" />{{ t('Practise') }}</button>
      </div>
      <p v-else class="dim small at">
        {{ t('The brighter, the more mistakes the microphone heard. Touch a passage to practise it.') }}
      </p>
    </template>
    <h3>{{ t('Each time') }}</h3>
    <SessionRow
      v-for="s in all ? mine : mine.slice(0, 5)"
      :key="s.id"
      :session="s"
      dated
      @open="emit('session', s)"
    />
    <button v-if="!all && mine.length > 5" class="lnk" @click="all = true">
      {{ t('See all {0} times', mine.length) }}
    </button>
    <button v-if="here" class="btn main op" @click="open()">{{ t('Open the piece') }}</button>
  </Sheet>
</template>
<style scoped>
dl {
  display: flex;
  flex-wrap: wrap;
  gap: 12px 28px;
  margin: 16px 0 0;
}
dt {
  color: var(--dim);
  font-size: 15px;
}
dd {
  margin: 0;
  font: 700 20px var(--display);
}
h3 {
  font-size: 19px;
  margin: 24px 0 10px;
}
.tr {
  --card: var(--bg2);
}
.ends {
  display: flex;
  justify-content: space-between;
}
.say {
  margin-top: 6px;
}
.key {
  display: flex;
  gap: 18px;
  margin-top: 4px;
}
.key span {
  display: inline-flex;
  align-items: center;
  gap: 7px;
}
.key i {
  width: 11px;
  height: 11px;
  border-radius: 50%;
  border: 2.5px solid var(--amber);
}
.key .c {
  background: var(--amber);
}
.at {
  margin-top: 10px;
}
.op {
  width: 100%;
  margin-top: 18px;
}
.lnk {
  color: var(--amber);
  font-weight: 600;
  min-height: 44px;
}
</style>
