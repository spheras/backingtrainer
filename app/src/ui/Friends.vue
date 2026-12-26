<script setup lang="ts">
import { computed } from 'vue';
import { t } from '../core/i18n';
import type { PieceCard } from '../core/types';
import { slotOf, type Offer } from '../core/tutor';
import { another, offers } from '../core/coach';
import { accept, pieces, stateOf } from '../core/state';
import Icon from './Icon.vue';
import KidCover from './KidCover.vue';
import Stars from './Stars.vue';
/** For children: three friends that call them to play. Grown-ups have the teacher (screens/Class.vue). */
const emit = defineEmits<{ open: [PieceCard] }>();
/** Opened from here, it counts as accepted */
function open(o: Offer) {
  accept(o.piece, slotOf(o));
  emit(
    'open',
    pieces.value.find((p) => p.id === o.piece)!,
  );
}
const calls = (o: Offer, i: number) =>
  o.slot === 'friend'
    ? t('Remember me?')
    : o.slot === 'work'
      ? t('Once more!')
      : [t('Shall we play?'), t('Sing with me!'), t('Pick me!')][i % 3];
const refresh = () => offers.value.forEach(another);
const friends = computed(() =>
  offers.value.flatMap((o) => {
    const card = pieces.value.find((p) => p.id === o.piece);
    return card ? [{ o, card }] : [];
  }),
);
</script>
<template>
  <section v-if="friends.length" class="ks" :aria-label="t('Who will you play with today?')">
    <h2>{{ t('Who will you play with today?') }}</h2>
    <div class="fr">
      <button v-for="({ o, card }, i) in friends" :key="card.id" class="press f" @click="open(o)">
        <span class="say">{{ calls(o, i) }}</span><span class="art"><KidCover :card="card" /></span
        ><b>{{ card.title }}</b
        ><Stars v-if="stateOf(card.id).stars" :n="stateOf(card.id).stars" :size="20" />
      </button>
    </div>
    <button class="btn soft oth" @click="refresh"><Icon name="loop" />{{ t('Call others') }}</button>
  </section>
</template>
<style scoped>
.ks {
  text-align: center;
  margin-bottom: 26px;
}
.ks h2 {
  margin-bottom: 14px;
}
.fr {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
  max-width: 760px;
  margin-inline: auto;
}
.f {
  display: flex;
  flex-direction: column;
  align-items: center;
}
.say {
  position: relative;
  display: grid;
  place-items: center;
  flex: none;
  width: 100%;
  min-height: 48px;
  padding: 6px 8px;
  border-radius: 18px;
  background: #fff;
  font: 700 clamp(15px, 2.4vw, 20px)/1.1 var(--display);
  text-wrap: balance;
  margin-bottom: 13px;
}
.say::after {
  content: '';
  position: absolute;
  bottom: -9px;
  left: 50%;
  margin-left: -9px;
  border: 9px solid #0000;
  border-bottom: 0;
  border-top-color: #fff;
}
.f .art {
  width: 100%;
  aspect-ratio: 1;
  border: 5px solid #fff;
  border-radius: 28px;
  overflow: hidden;
  contain: paint;
  box-shadow: 0 6px 0 #17324d24;
}
.f b {
  font: 700 clamp(16px, 2.4vw, 20px)/1.12 var(--display);
  margin: 12px 0 4px;
}
.oth {
  margin-top: 14px;
}
</style>
