<script setup lang="ts">
import rain from '../assets/games/rain.webp';
import wind from '../assets/games/wind.webp';
import { wonWith } from '../core/games';
import { t } from '../core/i18n';
import { go } from '../core/nav';
import type { PieceCard } from '../core/types';
import Stars from './Stars.vue';
/** The two games that are played with real works, each with a picture of itself: on their own, to choose the work there, or with the one that is given */
defineProps<{ card?: PieceCard; /** one over the other on a phone, with all the room */ big?: boolean }>();
</script>
<template>
  <div class="gcs" :class="{ big }">
    <button class="gc press" @click="go({ hero: card?.id ?? '' })">
      <img :src="rain" alt="" width="840" height="560" decoding="async" /><Stars
        v-if="card && wonWith(card.id, 'rain')"
        class="won"
        :n="wonWith(card.id, 'rain')"
        :size="22"
      /><span
        ><b>{{ t('Rain of notes') }}</b
        ><small>{{
          card ? t('Tap it as a game') : t('Tap the melody of a real work as it sounds')
        }}</small></span
      ></button
    ><button class="gc press" @click="go({ wind: card?.id ?? '' })">
      <img :src="wind" alt="" width="840" height="560" decoding="async" /><Stars
        v-if="card && wonWith(card.id, 'wind')"
        class="won"
        :n="wonWith(card.id, 'wind')"
        :size="22"
      /><span
        ><b>{{ t('The score in the wind') }}</b
        ><small>{{
          card ? t('Put its torn page together') : t('Follow a work by ear, and put its torn page together')
        }}</small></span
      >
    </button>
  </div>
</template>
<style scoped>
.gcs {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
  width: 100%;
}
.gc {
  position: relative;
  display: flex;
  flex-direction: column;
  border-radius: 22px;
  overflow: hidden;
  background: #0b1f27;
  color: var(--snow);
  text-align: left;
}
img {
  display: block;
  width: 100%;
  height: auto;
  aspect-ratio: 3 / 2;
  max-height: 27vh;
  object-fit: cover;
}
@media (max-width: 560px) {
  .big {
    grid-template-columns: minmax(0, 1fr);
  }
  .big img {
    aspect-ratio: 16 / 9;
  }
  .big b {
    font-size: 25px;
  }
}
/* The name is over the picture, which goes dark under it */
.gc > span {
  flex: 1;
  display: grid;
  align-content: start;
  gap: 3px;
  margin-top: -34px;
  padding: 34px 14px 14px;
  background: linear-gradient(#0b1f2700, #0b1f27 34px);
  position: relative;
}
b {
  font: 800 clamp(17px, 4.6vw, 23px)/1.1 var(--display);
}
small {
  font-size: 15px;
  line-height: 1.3;
  color: #d5e0e0;
}
.won {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 8px;
  border-radius: 14px;
  background: #07161ccc;
}
</style>
