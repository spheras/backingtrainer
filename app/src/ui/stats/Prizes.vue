<script setup lang="ts">
import { computed, ref } from 'vue';
import { t } from '../../core/i18n';
import { day, monday } from '../../core/practice';
import { cardOf } from '../../core/coach';
import { friend, pic } from '../../core/friends';
import { stickers } from '../../core/nursery';
import { pieces, sessions, states } from '../../core/state';
import { go } from '../../core/nav';
import Icon from '../Icon.vue';
import Stars from '../Stars.vue';
/** The prizes of a child: the week, the stars, and the friends won with each song played to the end. It only grows. */
const PAGE = 24,
  shown = ref(PAGE);
const stars = computed(() => Object.values(states).reduce((a, s) => a + s.stars, 0));
const days = computed(() => {
  const m = monday(Date.now()),
    on = new Set(sessions.value.map((s) => day(s.at)));
  return Array.from({ length: 7 }, (_, i) =>
    on.has(day(new Date(m.getFullYear(), m.getMonth(), m.getDate() + i, 12))),
  );
});
const friends = computed(() =>
  Object.values(states)
    .filter((s) => s.completed && cardOf(s.piece))
    .sort((a, b) => b.last - a.last)
    .map((s) => ({ s, title: cardOf(s.piece)!.title, here: pieces.value.some((p) => p.id === s.piece) })),
);
</script>
<template>
  <div class="tiles">
    <div class="panel">
      <svg class="st" width="52" height="52" viewBox="0 0 24 24" aria-hidden="true">
        <path
          d="M12 2.600l2.700 6 6.500.700-4.900 4.400 1.400 6.400L12 16.800l-5.700 3.300 1.400-6.400L2.800 9.300l6.500-.700z"
          stroke="currentColor"
          stroke-width="1.5"
          stroke-linejoin="round"
          fill="currentColor"
        /></svg
      ><strong class="num">{{ stars }}</strong
      ><span>{{ t(stars === 1 ? 'star' : 'stars') }}</span>
    </div>
    <div class="panel">
      <span class="wk" role="img" :aria-label="t('{0} of 7', days.filter(Boolean).length)"
        ><i v-for="(d, i) in days" :key="i" :class="{ on: d }"
          ><Icon v-if="d" name="music" :size="20" /></i></span
      ><span>{{ t('days with music this week') }}</span>
    </div>
  </div>
  <section v-if="stickers.length" class="mw">
    <h2>{{ t('My stickers') }}</h2>
    <div class="al">
      <img
        v-for="(x, i) in stickers"
        :key="i"
        :src="pic(x)"
        alt=""
        width="72"
        height="72"
        draggable="false"
      />
    </div>
  </section>
  <section class="mw">
    <h2>{{ t('Friends you have won') }}</h2>
    <p v-if="!friends.length">{{ t('Play a song to the end and its friend will come here.') }}</p>
    <div v-else class="fr">
      <component
        :is="x.here ? 'button' : 'div'"
        v-for="x in friends.slice(0, shown)"
        :key="x.s.piece"
        class="f"
        :class="{ press: x.here }"
        @click="x.here && go({ piece: x.s.piece })"
      >
        <img :src="friend(x.s.piece)" alt="" width="104" height="104" draggable="false" /><b>{{ x.title }}</b
        ><Stars :n="x.s.stars" :size="20" />
      </component>
    </div>
    <button v-if="friends.length > shown" class="btn soft" @click="shown += PAGE">
      {{ t('More friends') }}
    </button>
  </section>
</template>
<style scoped>
.tiles {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  margin-bottom: 14px;
}
.tiles .panel {
  flex: 1 1 260px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
  text-align: center;
  font-weight: 600;
}
.al {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 14px;
  margin-bottom: 22px;
}
.al img {
  padding: 6px;
  border-radius: 24px;
  background: #fff;
  box-shadow: 0 5px 0 #17324d24;
}
strong {
  font: 800 44px/1 var(--display);
}
.st {
  color: var(--amber);
}
.wk {
  display: flex;
  gap: 5px;
}
.wk i {
  display: grid;
  place-items: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: rgb(var(--ink-rgb) / 12%);
}
.wk .on {
  background: var(--teal);
  color: #fff;
}
.mw {
  position: relative;
  text-align: center;
  border-radius: 34px;
  border: 6px solid #fff;
  padding: 18px 14px 26px;
  background:
    radial-gradient(120% 90px at 20% 92px, #a6e07c 98%, #0000) no-repeat,
    radial-gradient(120% 80px at 85% 104px, #93d66e 98%, #0000) no-repeat,
    linear-gradient(#a9e2ff 96px, #a6e07c 96px);
}
h2 {
  margin-bottom: 26px;
}
.fr {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(104px, 1fr));
  gap: 18px 10px;
}
.f {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 0;
}
.f img {
  width: 92px;
  height: 92px;
  filter: drop-shadow(0 8px 3px #17502a40);
}
.f b {
  font: 700 17px/1.12 var(--display);
  margin: 6px 0 3px;
}
.mw .btn {
  margin-top: 18px;
}
</style>
