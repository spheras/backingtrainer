<script setup lang="ts">
import { t } from './core/i18n';
import { computed, defineAsyncComponent, ref, watch } from 'vue';
import { asking, dismiss, fitting, kids, pieces, profile, settings, toasts, works } from './core/state';
import { wear } from './core/themes';
import { home, route, tab, type Tab } from './core/nav';
import { drillCard } from './core/exercises';
import { hired, stranger, teaching } from './core/teacher';
import { hush, loud } from './core/speech';
import { advised } from './core/pwa';
import { award } from './core/honours';
import { plan } from './core/agenda';
import { keep } from './core/remind';
import Class from './screens/Class.vue';
import KidClass from './screens/KidClass.vue';
import Face from './ui/Face.vue';
import Library from './screens/Library.vue';
import Piece from './screens/Piece.vue';
import Stand from './screens/Stand.vue';
import Work from './screens/Work.vue';
import Icon from './ui/Icon.vue';
import Maestro from './ui/Maestro.vue';
import Meadow from './ui/Meadow.vue';
import SpeakerSheet from './ui/SpeakerSheet.vue';
import Through from './ui/Through.vue';
import { busy } from './core/awake';
import { pic } from './core/friends';
watch(
  () => settings.volAll,
  (v) => (loud.value = v ** 2),
  { immediate: true },
);
const Progress = defineAsyncComponent(() => import('./screens/Progress.vue')),
  Tuner = defineAsyncComponent(() => import('./screens/Tuner.vue')),
  Settings = defineAsyncComponent(() => import('./screens/Settings.vue')),
  Import = defineAsyncComponent(() => import('./screens/Import.vue')),
  Bench = defineAsyncComponent(() => import('./screens/Bench.vue')),
  Learn = defineAsyncComponent(() => import('./screens/Learn.vue')),
  Theory = defineAsyncComponent(() => import('./screens/Theory.vue')),
  Train = defineAsyncComponent(() => import('./screens/Train.vue')),
  Exam = defineAsyncComponent(() => import('./screens/Exam.vue')),
  Prizes = defineAsyncComponent(() => import('./screens/Prizes.vue')),
  Beats = defineAsyncComponent(() => import('./screens/Beats.vue')),
  Slices = defineAsyncComponent(() => import('./screens/Slices.vue')),
  Games = defineAsyncComponent(() => import('./screens/Games.vue')),
  Hero = defineAsyncComponent(() => import('./screens/Hero.vue')),
  Wind = defineAsyncComponent(() => import('./screens/Wind.vue')),
  ByEar = defineAsyncComponent(() => import('./screens/ByEar.vue')),
  AsApp = defineAsyncComponent(() => import('./screens/AsApp.vue')),
  Welcome = defineAsyncComponent(() => import('./screens/Welcome.vue'));
const card = computed(
    () =>
      pieces.value.find((p) => p.id === route.piece) ??
      works.value.find((p) => p.id === route.piece) ??
      drillCard(route.piece),
  ),
  last = ref<string | null>(null);
let waits = 0;
watch(
  () => route.piece,
  (n, o) => {
    last.value = n ?? o ?? null;
  },
  { flush: 'sync' },
);
watch([() => settings.theme, kids], ([x, k]) => wear(x, k), { immediate: true });
watch(plan, (p, old) => (p || old !== undefined) && void keep(p));
/** Whoever has a teacher begins in class. Without one, that page is of the head of the academy, and one begins in the library. */
watch(
  () => teaching.value || stranger.value,
  (on) => {
    home.value = on ? 'class' : 'library';
    if (on && route.tab === 'library' && !route.piece) route.tab = 'class';
  },
  { immediate: true, flush: 'sync' },
);
watch(
  () => [route.tab, route.stand],
  () => hush(),
);
award();
/** It is not asked over the music: it waits */
const where = ref(false);
watch(
  asking,
  (on) => {
    clearInterval(waits);
    where.value = on && !busy();
    if (on && !where.value)
      waits = window.setInterval(() => (where.value = !busy()) && clearInterval(waits), 1000);
  },
  { immediate: true },
);
const every: { id: Tab; icon: string; name: string }[] = [
  { id: 'class', icon: 'class', name: 'Class' },
  { id: 'library', icon: 'library', name: 'Library' },
  { id: 'progress', icon: 'progress', name: 'Progress' },
  { id: 'tuner', icon: 'tuner', name: 'Tuner' },
  { id: 'settings', icon: 'settings', name: 'Settings' },
];
const deep = computed(
  () =>
    !!card.value ||
    route.importing ||
    route.bench ||
    route.learn !== null ||
    route.theory !== null ||
    route.train !== null ||
    !!route.game ||
    route.games ||
    route.hero !== null ||
    route.wind !== null ||
    route.exam !== null ||
    route.prizes,
);
const DRAWN: Record<string, string> = {
  library: 'books',
  progress: 'trophy',
  tuner: 'musical_notes',
  settings: 'gear',
};
</script>
<template>
  <AsApp v-if="!advised" />
  <Welcome v-else-if="!profile" />
  <template v-else-if="card && route.stand"><Stand :key="`${card.id}${route.hand}`" :card="card" /></template>
  <div v-else class="shell" :class="{ deep }">
    <Meadow v-if="kids" />
    <main class="body">
      <Hero v-if="route.hero !== null" :key="route.hero" /><Wind
        v-else-if="route.wind !== null"
        :key="`wind ${route.wind}`"
      /><Work v-else-if="card?.moves" :key="card.id" :card="card" /><Piece
        v-else-if="card"
        :key="card.id"
        :card="card"
      /><Import v-else-if="route.importing" /><Bench v-else-if="route.bench" /><Beats
        v-else-if="route.game === 'beat'"
      /><Slices v-else-if="route.game === 'slices'" /><ByEar v-else-if="route.game" :key="route.game" /><Games
        v-else-if="route.games"
      /><Prizes v-else-if="route.prizes" /><Exam v-else-if="route.exam !== null" :key="route.exam" /><Learn
        v-else-if="route.learn !== null"
        :key="route.learn"
      /><Train v-else-if="route.train !== null" /><Theory
        v-else-if="route.theory !== null || (route.tab === 'class' && !hired)"
      /><KidClass v-else-if="route.tab === 'class' && kids" /><Class
        v-else-if="route.tab === 'class'"
      /><Library v-else-if="route.tab === 'library'" :opened="last" /><Progress
        v-else-if="route.tab === 'progress'"
      /><Tuner v-else-if="route.tab === 'tuner'" /><Settings v-else />
    </main>
    <nav v-if="!deep" :aria-label="t('Sections')">
      <button
        v-for="x in every"
        :key="x.id"
        :aria-current="route.tab === x.id ? 'page' : undefined"
        @click="tab(x.id)"
      >
        <span
          ><Maestro v-if="kids && x.id === 'class' && !hired" class="ms" pose="arms" /><Face
            v-else-if="kids && x.id === 'class'"
            :size="44" /><img v-else-if="kids" :src="pic(DRAWN[x.id])" alt="" /><Icon
            v-else
            :name="x.icon" /></span
        >{{
          kids && x.id === 'progress' ? t('My prizes') : kids && x.id === 'library' ? t('Songs') : t(x.name)
        }}
      </button>
    </nav>
  </div>
  <SpeakerSheet v-if="fitting" @close="fitting = false" />
  <Through v-else-if="where && profile" />
  <div class="toasts" aria-live="polite">
    <TransitionGroup name="t"
      ><div v-for="m in toasts" :key="m.id" class="toast">
        <span>{{ m.text }}</span><button
          v-if="m.action"
          @click="
            m.run?.();
            dismiss(m.id);
          "
        >
          {{ m.action }}
        </button>
      </div></TransitionGroup
    >
  </div>
</template>
<style scoped>
.shell {
  height: 100%;
  display: flex;
  flex-direction: column;
}
.body {
  position: relative;
  flex: 1;
  min-height: 0;
}
nav {
  display: flex;
  justify-content: space-around;
  background: var(--bg2);
  padding: 7px calc(6px + var(--sr)) calc(7px + var(--sb)) calc(6px + var(--sl));
  flex: none;
  view-transition-name: nav;
}
nav button {
  flex: 1;
  max-width: 150px;
  display: grid;
  justify-items: center;
  gap: 2px;
  font-size: 14px;
  font-weight: 600;
  color: var(--dim);
  min-height: 54px;
  position: relative;
}
nav span {
  display: grid;
  place-items: center;
  width: 60px;
  height: 32px;
  border-radius: 16px;
  transition:
    background-color 0.25s,
    transform 0.25s var(--ease);
}
nav [aria-current] span {
  background: var(--amber);
  color: #2a1c04;
}
nav [aria-current] {
  color: var(--ink);
}
nav button:active span {
  transform: scale(0.9);
}
.kids nav {
  background: #fff;
  border-radius: 30px 30px 0 0;
  box-shadow: 0 -4px 0 #17324d14;
  z-index: 1;
}
.kids nav span {
  width: 66px;
  height: 46px;
  border-radius: 23px;
}
.kids nav img {
  width: 40px;
  height: 40px;
  transition: transform 0.25s var(--ease);
}
/* The head of the academy, from the chest up */
.ms {
  width: 88px;
  align-self: start;
  margin-top: -2px;
}
.kids nav span:has(> .ms) {
  overflow: hidden;
}
.kids nav [aria-current] span {
  background: #ffe08a;
}
.kids nav [aria-current] img {
  transform: scale(1.16) rotate(-6deg);
}
@media (min-width: 900px), (orientation: landscape) and (max-height: 520px) {
  .shell {
    flex-direction: row-reverse;
  }
  nav {
    flex-direction: column;
    justify-content: center;
    gap: 10px;
    width: calc(104px + var(--sl));
    padding: 0 6px 0 var(--sl);
  }
  nav button {
    flex: none;
    max-width: none;
  }
  .kids nav {
    border-radius: 0 34px 34px 0;
    box-shadow: 4px 0 0 #17324d14;
  }
}
.hello {
  display: grid;
  place-items: center;
  background: radial-gradient(circle at 50% -10%, var(--glow), var(--bg) 62%);
}
.card {
  width: min(560px, 100%);
}
.card header {
  display: flex;
  align-items: center;
  gap: clamp(12px, 3vw, 22px);
  margin-bottom: 24px;
}
.card header img {
  width: clamp(84px, 22vw, 124px);
}
.card h1 {
  font-size: clamp(30px, 8.4vw, 54px);
  font-weight: 800;
}
.card header p {
  font-size: clamp(16px, 4.4vw, 19px);
  line-height: 1.35;
  margin-top: 6px;
  color: var(--dim);
}
.toasts {
  position: fixed;
  inset: auto 0 calc(96px + var(--sb));
  display: grid;
  justify-items: center;
  gap: 8px;
  pointer-events: none;
  z-index: 50;
  padding: 0 16px;
}
.toast {
  background: var(--ink);
  color: #12262d;
  border-radius: 26px;
  padding: 6px 22px;
  min-height: 52px;
  display: flex;
  align-items: center;
  gap: 16px;
  font-weight: 600;
  pointer-events: auto;
  box-shadow: 0 8px 30px #0006;
}
.toast button {
  color: #b03a1b;
  min-height: 44px;
  font-weight: 700;
}
:global(.kids .toast) {
  color: #fff;
}
:global(.kids .toast button) {
  color: #ffc55a;
}
.t-enter-active,
.t-leave-active {
  transition: 0.3s var(--ease);
}
.t-enter-from,
.t-leave-to {
  opacity: 0;
  transform: translateY(20px);
}
</style>
