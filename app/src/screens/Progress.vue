<script setup lang="ts">
import { ref } from 'vue';
import { t } from '../core/i18n';
import type { Session } from '../core/types';
import { diary, kids, sessions } from '../core/state';
import { go, tab } from '../core/nav';
import Icon from '../ui/Icon.vue';
import SessionSheet from '../ui/SessionSheet.vue';
import WorkSheet from '../ui/WorkSheet.vue';
import Awards from '../ui/stats/Awards.vue';
import History from '../ui/stats/History.vue';
import Prizes from '../ui/stats/Prizes.vue';
import Notebook from '../ui/Notebook.vue';
import Summary from '../ui/stats/Summary.vue';
import Works from '../ui/stats/Works.vue';
const VIEWS = { Summary, Works, Memory: Notebook, History, Prizes: Awards },
  view = ref<keyof typeof VIEWS>(sessions.value.length ? 'Summary' : 'History'),
  /** The session on view: null to write down a new one */ session = ref<Session | null>(),
  work = ref('');
</script>
<template>
  <div class="screen">
    <div class="wide">
      <h1>{{ kids ? t('My prizes') : t('Your progress') }}</h1>
      <div v-if="!(kids ? sessions : diary).length" class="panel empty">
        <Icon name="music" :size="44" />
        <h2>{{ t('What you play will show up here') }}</h2>
        <p class="dim">{{ t('Minutes, speed and the bars that put up a fight.') }}</p>
        <button class="btn main" @click="tab('library')">{{ t('Choose a piece') }}</button><button
          v-if="!kids"
          class="btn soft"
          @click="session = null"
        >
          {{ t('I have played without the app') }}</button
        ><button class="btn soft" @click="go({ prizes: true })">{{ t('Medals and certificates') }}</button>
      </div>
      <template v-else-if="kids"
        ><Prizes /><button class="btn soft wd" @click="go({ prizes: true })">
          <Icon name="progress" />{{ t('Medals and certificates') }}
        </button></template
      >
      <template v-else>
        <div class="seg top" role="group" :aria-label="t('Your progress')">
          <button v-for="(_, name) in VIEWS" :key="name" :aria-pressed="view === name" @click="view = name">
            {{ t(name) }}
          </button>
        </div>
        <component
          :is="VIEWS[view]"
          @session="session = $event"
          @work="work = $event"
          @add="session = null"
        />
      </template>
    </div>
    <WorkSheet
      v-if="work"
      :piece="work"
      @close="work = ''"
      @session="
        work = '';
        session = $event;
      "
    />
    <SessionSheet v-if="session !== undefined" :session="session ?? undefined" @close="session = undefined" />
  </div>
</template>
<style scoped>
h1 {
  font-size: clamp(28px, 5vw, 40px);
  margin-bottom: 16px;
}
.wd {
  width: 100%;
  margin-top: 16px;
}
.top {
  max-width: 560px;
  margin-bottom: 14px;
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
  font-size: 26px;
}
</style>
