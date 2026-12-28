<script setup lang="ts">
import { computed } from 'vue';
import { played } from '../core/hero';
import { t } from '../core/i18n';
import { back, go } from '../core/nav';
import { kids, pieces, profile } from '../core/state';
import Games from '../ui/Games.vue';
import Icon from '../ui/Icon.vue';
import Stars from '../ui/Stars.vue';
/** All the games together, and the last ones that were played */
const last = computed(() =>
  played(profile.value?.games)
    .flatMap((x) => {
      const card = pieces.value.find((c) => c.id === x.piece);
      return card ? { ...x, card } : [];
    })
    .slice(0, 8),
);
</script>
<template>
  <div class="screen">
    <div class="mid gs">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('Games') }}</h1>
      </header>
      <Games :answer="!kids" big />
      <template v-if="last.length"
        ><h2>{{ t('Your last games') }}</h2>
        <div class="panel">
          <button
            v-for="x in last"
            :key="x.piece + x.game"
            class="row"
            @click="go(x.game === 'rain' ? { hero: x.piece } : { wind: x.piece })"
          >
            <Icon :name="x.game === 'rain' ? 'spark' : 'wind'" :size="22" /><span class="grow"
              ><b>{{ x.card.title }}</b
              ><small>{{ x.game === 'rain' ? t('Rain of notes') : t('The score in the wind') }}</small></span
            ><Stars :n="x.stars" :size="20" />
          </button></div
      ></template>
    </div>
  </div>
</template>
<style scoped>
.gs {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 8px;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 10px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
h2 {
  font-size: 24px;
  margin-top: 16px;
}
.panel {
  margin: 0;
}
.panel .row {
  width: 100%;
  min-height: 60px;
  text-align: left;
}
b,
small {
  display: block;
}
small {
  color: var(--dim);
}
</style>
