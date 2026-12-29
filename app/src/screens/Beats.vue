<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { keepGame } from '../core/games';
import { t } from '../core/i18n';
import { back } from '../core/nav';
import { LIVES, Ribbon, starsFor, type Bar, type Pace } from '../core/ribbon';
import { profile } from '../core/state';
import { dress, teacher } from '../core/teachers';
import Icon from '../ui/Icon.vue';
import Stars from '../ui/Stars.vue';
import Teacher from '../ui/Teacher.vue';
import Reel from '../ui/ribbon/Reel.vue';
import { reel } from '../ui/ribbon/reel';
/** The machine of rhythms: a ribbon with music that does not stop, a drum, and four lives. What is right and what is not is in core/ribbon.ts. */
const news = ref(false),
  best = computed(() => profile.value?.games?.beat?.score ?? 0),
  /** the furthest level, and the one to begin with */ far = computed(
    () => profile.value?.games?.beat?.level ?? 1,
  ),
  origin = ref(1),
  pace = ref<Pace>('steady');
const PACE: [Pace, string][] = [
  ['calm', 'Nice and slow'],
  ['steady', 'At a walk'],
  ['brisk', 'Quickly'],
];
const of = reel(() => new Ribbon(Math.random, pace.value, origin.value), { dead: () => void finish() }),
  { is, game } = of,
  here = computed(() => game.value.bar(of.cur.value));
if (teacher.value) void dress(teacher.value.id);
/** What is seen before beginning is what will be played */
watch([origin, pace], () => is.value === 'ready' && of.renew());
/** What is said over a bar: that a level begins, and with what, and how many times a phrase comes */
const flag = (b: Bar) =>
  !b.n || b.level !== game.value.bar(b.n - 1).level
    ? `${b.level} · ${b.name ? t(b.name) : t('Everything you know')}`
    : b.run > 1
      ? `×${b.run}`
      : '';
async function finish() {
  const { done, best: streak } = game.value,
    { level } = here.value;
  news.value = done > best.value;
  await keepGame('beat', { score: done, hit: 1, streak, stars: starsFor(done), at: Date.now(), level });
  origin.value = level;
}
const ending = computed(() => {
  const { done } = game.value;
  return done === 1
    ? news.value
      ? t('One bar! It is your best time.')
      : t('One bar. Your best time was {0}.', best.value)
    : news.value
      ? t('{0} bars! It is your best time.', done)
      : t('{0} bars. Your best time was {1}.', done, best.value);
});
</script>
<template>
  <div class="screen">
    <div class="mid be">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('The machine of rhythms') }}</h1>
        <span class="num cn">{{ game.done }}</span>
        <button
          v-if="is === 'on' || is === 'count'"
          class="btn round soft"
          :aria-label="t('Pause')"
          @click="of.pause"
        >
          <Icon name="pause" />
        </button>
      </header>
      <p class="hl" role="img" :aria-label="t('{0} lives', Math.max(0, game.lives))">
        <Icon
          v-for="k in LIVES"
          :key="k"
          name="heart"
          :fill="k <= game.lives"
          :class="{ gone: k > game.lives }"
        />
        <span class="grow" />
        <span class="dim"
          >{{ t('Level {0}', here.level) }} · {{ here.of.beat === 1.5 ? '♩.' : '♩' }} = {{ here.speed }}</span
        >
      </p>
      <Reel v-show="is !== 'over'" :of="of" :flag="flag" />
      <template v-if="is === 'over'">
        <Stars :n="starsFor(game.done)" :size="44" pop class="st" />
        <Teacher v-if="teacher" :text="ending" :size="128" :pose="news ? 'clap' : 'mind'" stage />
        <p v-else class="lead">{{ ending }}</p>
        <button class="btn main big" @click="of.begin()"><Icon name="play" />{{ t('Again') }}</button>
      </template>
      <p v-if="is === 'ready'" class="ct">
        {{
          t(
            'The ribbon does not stop. Strike the drum when each note gets to the mark, and look at what is coming.',
          )
        }}
      </p>
      <template v-if="is === 'ready' || is === 'over'">
        <div class="row pc" role="group" :aria-label="t('Speed')">
          <button
            v-for="[p, name] in PACE"
            :key="p"
            class="chip"
            :aria-pressed="pace === p"
            @click="pace = p"
          >
            {{ t(name) }}
          </button>
        </div>
        <div v-if="far > 1" class="row pc" role="group" :aria-label="t('Where to begin')">
          <button
            v-for="k in [...new Set([1, Math.max(1, far - 4), far])]"
            :key="k"
            class="chip"
            :aria-pressed="origin === k"
            @click="origin = k"
          >
            {{ k === 1 ? t('From the beginning') : t('Level {0}', k) }}
          </button>
        </div>
      </template>
    </div>
  </div>
</template>
<style scoped>
.be {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
  align-content: start;
}
header,
.hl {
  display: flex;
  align-items: center;
  gap: 14px;
}
.hl {
  gap: 6px;
  color: var(--flame);
}
.gone {
  opacity: 0.3;
}
h1 {
  flex: 1;
  font-size: clamp(22px, 4.5vw, 36px);
}
.cn {
  font: 800 34px/1 var(--display);
  color: var(--gold);
}
.pc {
  flex-wrap: wrap;
  justify-content: center;
}
.lead {
  font-size: 22px;
  font-weight: 700;
  text-align: center;
}
.ct {
  text-align: center;
}
.st {
  justify-self: center;
}
@media (max-height: 460px) {
  .be {
    gap: 4px;
  }
  h1 {
    font-size: 22px;
  }
}
</style>
