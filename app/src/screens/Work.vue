<script setup lang="ts">
import { t } from '../core/i18n';
import { computed } from 'vue';
import type { PieceCard } from '../core/types';
import { mmss } from '../core/time';
import { moveName } from '../core/works';
import { patchState, stateOf } from '../core/state';
import { back, go } from '../core/nav';
import { warmUp } from '../score/client';
import { engine } from '../audio/engine';
import Beat from '../ui/Beat.vue';
import Cover from '../ui/Cover.vue';
import Further from '../ui/Further.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import Unsure from '../ui/Unsure.vue';
/** A work in several movements: played from beginning to end, or one of them to study it */
const p = defineProps<{ card: PieceCard }>();
const moves = computed(() => p.card.moves!),
  fav = computed(() => stateOf(p.card.id).fav),
  done = computed(() => moves.value.filter((m) => stateOf(m.id).completed).length);
warmUp();
function whole(listen = false) {
  void engine().unlock();
  void go({ piece: moves.value[0].id, stand: true, suite: true, flowing: false, listen, loop: null });
}
</script>
<template>
  <div class="screen pc">
    <div class="art" style="view-transition-name: cover"><Cover :card="card" wide /></div>
    <div class="top row">
      <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button
      ><span class="grow" /><button
        class="btn round soft"
        :aria-pressed="fav"
        :aria-label="fav ? t('Remove from favourites') : t('Add to favourites')"
        @click="patchState(card.id, { fav: !fav })"
      >
        <Icon name="heart" :fill="fav" />
      </button>
    </div>
    <div class="body mid">
      <h1>{{ card.title }}</h1>
      <p class="sub">{{ t(card.composer) }} · {{ card.subtitle }}</p>
      <button class="btn main big all" @click="whole()">
        <Icon name="play" :size="30" />{{ t('Play the whole work')
        }}<span class="at num">{{ mmss(card.duration) }}</span>
      </button>
      <button class="btn soft big all hk" @click="whole(true)">
        <Icon name="ear" />{{ t('Just listen to it') }}
      </button>
      <Unsure :of="moves" />
      <p v-if="card.about" class="about">{{ card.about }}</p>
      <Further :card="card" />
      <h2>
        {{ t('Movements')
        }}<small v-if="done" class="num">{{ t('{0} of {1} played', done, moves.length) }}</small>
      </h2>
      <ol>
        <li v-for="(m, i) in moves" :key="m.id">
          <button class="mv" @click="go({ piece: m.id })">
            <span class="n num" :class="{ ok: stateOf(m.id).completed }">{{ i + 1 }}</span><b
              >{{ moveName(m) }}<Beat :of="m" /></b
            ><Level :n="m.level" /><span class="num d">{{ mmss(m.duration) }}</span
            ><Icon name="next" :size="20" />
          </button>
        </li>
      </ol>
    </div>
  </div>
</template>
<style scoped>
.pc {
  padding: 0 0 calc(30px + var(--sb));
}
.art {
  height: clamp(190px, 42vh, 420px);
  overflow: hidden;
  mask: linear-gradient(#000 62%, #0000);
}
.top {
  position: absolute;
  inset: calc(12px + var(--st)) calc(14px + var(--sr)) auto calc(14px + var(--sl));
}
.top .btn {
  background: #07161c99;
  color: var(--snow);
}
.body {
  position: relative;
  margin-top: -54px;
  padding: 0 22px;
}
h1 {
  font-size: clamp(34px, 7vw, 56px);
  font-weight: 800;
}
.sub {
  font-size: 18px;
  margin-top: 8px;
  color: var(--dim);
}
.all {
  width: 100%;
  margin: 24px 0 20px;
}
.hk {
  margin: -10px 0 20px;
}
.at {
  font: 600 17px var(--body);
  opacity: 0.75;
}
.about {
  font-size: 18px;
}
h2 {
  font-size: 24px;
  margin: 28px 0 6px;
  display: flex;
  align-items: baseline;
  gap: 12px;
}
h2 small {
  font: 600 15px var(--body);
  color: var(--dim);
}
ol {
  list-style: none;
  margin: 0;
  padding: 0;
}
.mv {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 66px;
  text-align: left;
  border-bottom: 1px solid var(--line);
  transition: opacity 0.15s;
}
.mv:active {
  opacity: 0.6;
}
.mv b {
  flex: 1;
  min-width: 0;
  font: 700 19px/1.2 var(--display);
}
.mv .beat {
  display: flex;
  margin-top: 3px;
  font: 500 15px/1.2 var(--body);
  color: var(--dim);
}
.n {
  display: grid;
  place-items: center;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--card);
  font-weight: 700;
  flex: none;
}
.n.ok {
  background: var(--teal);
  color: #0c2027;
}
.d {
  min-width: 40px;
  text-align: right;
}
.d,
.mv svg:last-child {
  color: var(--dim);
}
@media (max-height: 480px) {
  .art {
    height: 46vh;
  }
  .all {
    margin: 14px 0 12px;
  }
}
</style>
