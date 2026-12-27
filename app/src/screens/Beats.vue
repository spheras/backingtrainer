<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue';
import type { Grade } from '../core/exam';
import { keepGame } from '../core/games';
import { t } from '../core/i18n';
import { back } from '../core/nav';
import {
  drawn,
  keptWell,
  length,
  rhythm,
  tappedWell,
  type How,
  type Rhythm,
  type Tapped,
  type Trace,
} from '../core/rhythm';
import { soundOf } from '../core/exam';
import { profile, settings } from '../core/state';
import { dress, teacher } from '../core/teachers';
import { warmUp } from '../score/client';
import Icon from '../ui/Icon.vue';
import Music from '../ui/Music.vue';
import Stars from '../ui/Stars.vue';
import TapPad from '../ui/TapPad.vue';
import TapTrace from '../ui/TapTrace.vue';
import Teacher from '../ui/Teacher.vue';
import { player } from '../ui/player';
/** The machine of rhythms: one is read and tapped, and then another one, a little harder each time, for as long as three lives last */
const LIVES = 3,
  /** of these, one goes up to the next grade */ EACH = 4;
const play = player(),
  done = ref(0),
  lives = ref(LIVES),
  last = shallowRef<Tapped>(),
  drew = shallowRef<Trace>(),
  how = shallowRef<How[]>(),
  /** a perfect one gave a life back */ back1 = ref(false),
  over = ref(false),
  news = ref(false);
const grade = computed(() => Math.min(5, 1 + Math.floor(done.value / EACH)) as Grade),
  of = shallowRef<Rhythm>(rhythm(1)),
  n = ref(0),
  best = computed(() => profile.value?.games?.beat?.score ?? 0),
  placed = computed(() => !!last.value && tappedWell(last.value)),
  well = computed(() => placed.value && !!drew.value && keptWell(drew.value)),
  sec = computed(() => 60 / soundOf(of.value, grade.value).bpm);
const ending = computed(() =>
  done.value === 1
    ? news.value
      ? t('One rhythm! It is your best time.')
      : t('One rhythm. Your best time was {0}.', best.value)
    : news.value
      ? t('{0} rhythms! It is your best time.', done.value)
      : t('{0} rhythms. Your best time was {1}.', done.value, best.value),
);
if (teacher.value) void dress(teacher.value.id);
onMounted(warmUp);
function next() {
  // After a mistake, the same one again: that is how it is learnt
  if (!last.value || well.value) of.value = rhythm(grade.value);
  last.value = drew.value = how.value = undefined;
  n.value++;
}
function begin() {
  done.value = 0;
  lives.value = LIVES;
  over.value = false;
  last.value = undefined;
  next();
}
async function tapped(x: Tapped, y: Trace) {
  last.value = x;
  drew.value = y;
  back1.value = y.exact && lives.value < LIVES;
  if (well.value) {
    done.value++;
    if (back1.value) lives.value++;
  } else if (!--lives.value) {
    over.value = true;
    news.value = done.value > best.value;
    await keepGame('beat', {
      score: done.value,
      hit: 1,
      streak: done.value,
      stars: Math.min(3, Math.floor(done.value / EACH)),
      at: Date.now(),
    });
  }
}
</script>
<template>
  <div class="screen">
    <div class="mid be">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('The machine of rhythms') }}</h1>
        <span class="num cn">{{ done }}</span>
      </header>
      <p class="hl" role="img" :aria-label="t('{0} lives', lives)">
        <Icon v-for="k in LIVES" :key="k" name="heart" :fill="k <= lives" :class="{ no: k > lives }" />
        <span class="grow" />
        <span class="dim">{{ t('Grade {0}', grade) }}</span>
      </p>
      <template v-if="over">
        <Teacher v-if="teacher" :text="ending" :size="128" :pose="news ? 'clap' : 'mind'" stage />
        <p v-else class="lead">
          {{ ending }}
        </p>
        <button class="btn main big" @click="begin"><Icon name="play" />{{ t('Again') }}</button>
      </template>
      <template v-else>
        <Music :of="drawn(of)" :size="44" :each="last?.each" :how="how" />
        <TapPad
          v-if="!last"
          :key="n"
          :of="of"
          :grade="grade"
          :play="play"
          @done="tapped"
          @live="how = $event"
        />
        <template v-else>
          <p class="lead" :class="well ? 'yes' : 'no'" role="status">
            {{ drew?.exact ? t('Perfect!') : well ? t('That is it!') : t('Not this time') }}
          </p>
          <Stars v-if="well" class="st" :n="drew?.exact ? 3 : last.ok === last.of ? 2 : 1" :size="40" pop />
          <TapTrace v-if="drew" :of="drew" :long="length(of) * sec" :beat="of.beat * sec" />
          <p class="dim ct">
            {{ t('{0} of {1} in their place', last.ok, last.of)
            }}{{ last.extra ? ` · ${t('{0} too many', last.extra)}` : ''
            }}{{ drew?.long ? ` · ${t('{0} of {1} with their length', drew.kept, drew.long)}` : '' }}
          </p>
          <p v-if="back1" class="ct">{{ t('So well played that a life comes back.') }}</p>
          <p v-else-if="placed && !well" class="ct">
            {{ t('The beginnings were right. Now hold each note until it ends.') }}
          </p>
          <button class="btn main big" @click="next">{{ well ? t('Next') : t('Try it once more') }}</button>
        </template>
        <p v-if="!last && !done && lives === LIVES" class="dim ct">
          {{ t('Read the rhythm. Touch, wait for the count, and press each note for as long as it lasts.') }}
        </p>
        <button
          v-if="!last"
          class="chip snd"
          :aria-pressed="settings.tapSound"
          @click="settings.tapSound = !settings.tapSound"
        >
          {{ t('It sounds on pressing') }}
        </button>
      </template>
    </div>
  </div>
</template>
<style scoped>
.be {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 18px;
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
.no {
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
.lead {
  font-size: 22px;
  font-weight: 700;
  text-align: center;
}
.yes {
  color: var(--leaf);
}
.no.lead {
  opacity: 1;
  color: var(--flame);
}
.ct {
  text-align: center;
}
.st,
.snd {
  justify-self: center;
}
</style>
