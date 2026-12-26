<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { t } from '../core/i18n';
import type { PieceCard } from '../core/types';
import type { Offer } from '../core/tutor';
import { slotOf } from '../core/tutor';
import { LEVELS } from '../core/practice';
import {
  another,
  aside,
  cardOf,
  datedDay,
  folded,
  later,
  level,
  nudge,
  offers,
  readmit,
  refuse,
  seen,
  unfold,
} from '../core/coach';
import { accept, kids, pieces, stateOf } from '../core/state';
import Icon from './Icon.vue';
import KidCover from './KidCover.vue';
import Level from './Level.vue';
import LevelPanel from './LevelPanel.vue';
import Proposal from './Proposal.vue';
import Sheet from './Sheet.vue';
import Stars from './Stars.vue';
import Why from './Why.vue';
/** The three proposals of the tutor on the first page. For children, three friends that call them. */
const emit = defineEmits<{ open: [PieceCard] }>();
const sheet = ref<'' | 'why' | 'more' | 'level'>(''),
  about = ref<Offer | null>(null);
onMounted(seen);
const show = (o: Offer, s: 'why' | 'more') => {
  about.value = o;
  sheet.value = s;
};
const title = (o: Offer, i: number) =>
  o.slot === 'work'
    ? t('Go on')
    : o.slot === 'friend'
      ? t('An old friend')
      : i === offers.value.findIndex((x) => x.slot === 'new')
        ? t('Something new')
        : t('Another idea');
/** Opened from here, it counts as accepted */
function open(o: Offer) {
  accept(o.piece, slotOf(o));
  if (folded.value) unfold();
  emit(
    'open',
    pieces.value.find((p) => p.id === o.piece)!,
  );
}
function then(f: (o: Offer) => void) {
  sheet.value = '';
  f(about.value!);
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
  <section v-if="kids && friends.length" class="ks" :aria-label="t('Who will you play with today?')">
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
  <template v-else-if="!kids && offers.length">
    <button v-if="folded" class="fold hero press" @click="unfold">
      <Icon name="music" /><span class="grow">{{ t('I have three ideas for you') }}</span
      ><Icon name="next" :size="20" />
    </button>
    <section v-else class="tu hero" :aria-label="t('For today')">
      <div class="hd">
        <h2>{{ t('For today') }}</h2>
        <button @click="sheet = 'level'">
          <Level :n="level" />{{ t(LEVELS[level]) }}<Icon name="next" :size="18" />
        </button>
      </div>
      <div class="three">
        <Proposal
          v-for="(o, i) in offers"
          :key="o.key"
          :offer="o"
          :big="!i"
          :label="title(o, i)"
          @open="open(o)"
          @why="show(o, 'why')"
          @more="show(o, 'more')"
        />
      </div>
    </section>
  </template>
  <Why v-if="sheet === 'why' && about" :offer="about" @close="sheet = ''" />
  <Sheet v-if="sheet === 'more' && about" :title="cardOf(about.piece)?.title" @close="sheet = ''">
    <button class="it" @click="then(later)">
      <Icon name="moon" /><span
        ><b>{{ t('Later') }}</b
        ><small>{{ t('I will bring it back in two weeks') }}</small></span
      ></button
    ><button class="it" @click="then(refuse)">
      <Icon name="close" /><span
        ><b>{{ t('Not for me') }}</b
        ><small>{{ t('I will not propose it again') }}</small></span
      ></button
    ><button class="it" @click="then(() => nudge(0.5))">
      <Icon name="up" /><span
        ><b>{{ t('Too easy') }}</b
        ><small>{{ t('I raise your level by half a step') }}</small></span
      ></button
    ><button class="it" @click="then(() => nudge(-0.5))">
      <Icon name="down" /><span
        ><b>{{ t('Too hard') }}</b
        ><small>{{ t('I lower your level by half a step') }}</small></span
      >
    </button>
  </Sheet>
  <Sheet v-if="sheet === 'level'" :title="t('Your level')" @close="sheet = ''">
    <LevelPanel class="in" />
    <template v-if="aside.length">
      <h3>{{ t('Set aside') }}</h3>
      <div v-for="a in aside" :key="a.id" class="row as">
        <span class="grow"
          ><b>{{ cardOf(a.id)?.title ?? a.id }}</b
          ><small>{{ a.until ? t('Until {0}', datedDay(a.until)) : t('I do not propose it') }}</small></span
        ><button class="btn soft" @click="readmit(a.id)">{{ t('Bring back') }}</button>
      </div>
    </template>
  </Sheet>
</template>
<style scoped>
.tu {
  margin-bottom: 24px;
}
h2 {
  font-size: 24px;
}
.hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 8px;
}
.hd button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  color: var(--amber);
  font-weight: 600;
}
.three {
  display: grid;
  gap: 14px;
}
@media (min-width: 760px) {
  .three {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .three > :first-child {
    grid-column: 1 / -1;
  }
}
@media (min-width: 1000px) {
  .three {
    grid-template-columns: minmax(0, 11fr) minmax(0, 9fr);
  }
  .three > :first-child {
    grid-column: 1;
    grid-row: 1 / 3;
  }
  .three > :first-child :deep(.what) {
    flex: 1;
    display: flex;
  }
  .three > :first-child :deep(.art) {
    height: auto;
    align-self: stretch;
  }
  .three > :first-child :deep(.why) {
    flex: none;
  }
}
.fold {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 56px;
  padding: 0 18px;
  border-radius: 20px;
  background: var(--card);
  text-align: left;
  font-weight: 600;
  margin-bottom: 16px;
}
.it {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  min-height: 62px;
  text-align: left;
}
.it b,
.as b {
  display: block;
  font-weight: 600;
}
small {
  display: block;
  color: var(--dim);
  font-size: 15px;
}
.in {
  --card: var(--bg2);
}
h3 {
  font-size: 20px;
  margin: 26px 0 6px;
}
.as {
  min-height: 62px;
}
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
