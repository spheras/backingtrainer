<script setup lang="ts">
import { t, tone } from '../core/i18n';
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import type { PieceCard, PieceInfo } from '../core/types';
import { hardest, LEVELS } from '../core/practice';
import { folk } from '../core/catalog';
import { mmss } from '../core/time';
import { pieceInfo, sample } from '../core/content';
import { db } from '../core/db';
import { kids, offline, patchState, refreshPieces, sessions, stateOf, toast } from '../core/state';
import { back, go } from '../core/nav';
import { warmUp } from '../score/client';
import { engine } from '../audio/engine';
import Cover from '../ui/Cover.vue';
import KidCover from '../ui/KidCover.vue';
import Icon from '../ui/Icon.vue';
import Level from '../ui/Level.vue';
import Stars from '../ui/Stars.vue';
import Sheet from '../ui/Sheet.vue';
const p = defineProps<{ card: PieceCard }>();
const info = shallowRef<PieceInfo>(),
  asking = shallowRef(false),
  st = computed(() => stateOf(p.card.id));
onMounted(async () => {
  warmUp();
  info.value = await pieceInfo(p.card).catch(() => undefined);
});
const hard = computed(() => (info.value ? hardest(st.value.heat, info.value.bars) : null));
const mine = computed(() => sessions.value.filter((s) => s.piece === p.card.id));
const stand = (x: { loop?: [number, number] | null; rate?: number } = {}) => {
  hush();
  void engine().unlock();
  if (x.rate) void patchState(p.card.id, { rate: x.rate });
  void go({ stand: true, loop: x.loop ?? null, suite: false, flowing: false });
};
const taste = sample(p.card),
  tasting = ref(false);
let sound: HTMLAudioElement | null = null;
function hush() {
  tasting.value = false;
  sound?.pause();
  sound = null;
}
function listen() {
  if (tasting.value) {
    hush();
    return;
  }
  const a = (sound = new Audio(taste!));
  tasting.value = true;
  a.onended = () => {
    if (sound === a) hush();
  };
  a.play().catch(() => {
    if (sound === a) {
      hush();
      toast(
        navigator.onLine === false
          ? t('Sin conexión no se puede oír la muestra')
          : t('No se ha podido oír la muestra'),
      );
    }
  });
}
onBeforeUnmount(hush);
async function remove() {
  await (await db()).delete('pieces', p.card.id);
  asking.value = false;
  await refreshPieces();
  back();
}
</script>
<template>
  <div class="screen pc">
    <div class="art" style="view-transition-name: cover">
      <KidCover v-if="kids" :card="card" wide /><Cover v-else :card="card" wide />
    </div>
    <div class="top row">
      <button class="btn round soft" :aria-label="t('Volver')" @click="back()"><Icon name="back" /></button
      ><span class="grow" /><button
        v-if="!kids"
        class="btn round soft"
        :aria-pressed="st.fav"
        :aria-label="st.fav ? t('Quitar de favoritas') : t('Añadir a favoritas')"
        @click="patchState(card.id, { fav: !st.fav })"
      >
        <Icon name="heart" :fill="st.fav" /></button
      ><button
        v-if="card.imported && !kids"
        class="btn round soft"
        :aria-label="t('Borrar pieza')"
        @click="asking = true"
      >
        <Icon name="trash" />
      </button>
    </div>
    <div class="body mid">
      <h1>{{ card.title }}</h1>
      <p class="sub">{{ [folk(card) ? '' : t(card.composer), card.subtitle].filter(Boolean).join(' · ') }}</p>
      <template v-if="kids"
        ><Stars :n="st.stars" :size="54" class="st" />
        <div class="acts">
          <button class="btn main big" @click="stand({ rate: st.stars ? 1 : 0.7 })">
            <Icon name="play" :size="30" />{{ t('Tocar') }}</button
          ><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen">
            <Icon :name="tasting ? 'pause' : 'ear'" />{{ tasting ? t('Parar') : t('Oír un trocito') }}
          </button>
        </div></template
      >
      <template v-else>
        <div class="acts">
          <button class="btn main big" @click="stand()">
            <Icon name="play" :size="30" />{{ t('Tocar')
            }}<span v-if="st.plays && st.rate !== 1" class="at num"
              >{{ Math.round(st.rate * 100) }} %</span
            ></button
          ><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen">
            <Icon :name="tasting ? 'pause' : 'ear'" />{{
              tasting ? t('Parar la muestra') : t('Oír una muestra')
            }}
          </button>
        </div>
        <button v-if="hard" class="btn soft hard" @click="stand({ loop: hard })">
          <Icon name="loop" />{{
            t('Practicar los compases {0}–{1}, los que más repites', hard[0] + 1, hard[1] + 1)
          }}
        </button>
        <dl>
          <div>
            <dt>{{ t('Nivel') }}</dt>
            <dd><Level :n="card.level" /> {{ t(LEVELS[card.level]) }}</dd>
          </div>
          <div>
            <dt>{{ t('Duración') }}</dt>
            <dd class="num">{{ mmss(card.duration) }}</dd>
          </div>
          <div v-if="card.keyName">
            <dt>{{ t('Tonalidad') }}</dt>
            <dd>{{ tone(card.keyName) }}</dd>
          </div>
          <div v-if="st.best">
            <dt>{{ t('Tu mejor velocidad') }}</dt>
            <dd class="num">
              {{ Math.round((st.clean || st.best) * 100) }} %{{ st.clean ? ' ' + t('limpia') : '' }}
            </dd>
          </div>
          <div v-if="mine.length">
            <dt>{{ t('Has practicado') }}</dt>
            <dd class="num">{{ t('{0} min', Math.max(1, Math.round(st.seconds / 60))) }}</dd>
          </div>
        </dl>
        <template v-if="info"
          ><p v-if="card.about ?? info.about" class="about">{{ card.about ?? info.about }}</p>
          <p v-if="info.reasons?.length" class="dim">
            {{ t('Por qué este nivel: {0}.', info.reasons.map((x) => tone(t(x))).join(', ')) }}
          </p>
          <p v-if="card.alone" class="dim">
            {{ t('Partitura para tocar a solas: sin acompañamiento, con metrónomo si lo quieres.') }}
          </p>
          <p v-if="card.duo" class="dim">
            {{ t('Para dos flautas: eliges qué voz tocas y la otra te acompaña.') }}
          </p>
          <p v-else-if="info.parts?.length" class="dim">
            {{ t('Te acompañan: {0}.', info.parts.map((x) => t(x).toLowerCase()).join(', ')) }}
          </p>
          <p class="dim small end">
            {{ offline.has(card.id) ? t('Guardada para tocar sin conexión. ') : '' }}{{ t(info.rights) }}
            {{ t(info.credits) }}
          </p></template
        >
      </template>
    </div>
    <Sheet v-if="asking" :title="t('¿Borrar esta pieza?')" @close="asking = false"
      ><p>
        {{
          t(
            'Se borra de este dispositivo todo lo que añadiste de ella. Tus minutos de práctica se conservan.',
          )
        }}
      </p>
      <div class="row" style="margin-top: 18px">
        <button class="btn soft grow" @click="asking = false">{{ t('Conservar') }}</button><button
          class="btn main grow"
          @click="remove"
        >
          {{ t('Borrar') }}
        </button>
      </div></Sheet
    >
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
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin: 24px 0 14px;
}
.acts .big {
  flex: 1 1 190px;
}
.at {
  font: 600 17px var(--body);
  opacity: 0.75;
}
.hard {
  white-space: normal;
  text-align: left;
  padding-block: 10px;
  width: 100%;
  justify-content: flex-start;
}
dl {
  display: flex;
  flex-wrap: wrap;
  gap: 16px 30px;
  margin: 26px 0;
}
dt {
  color: var(--dim);
  font-size: 15px;
}
dd {
  margin: 2px 0 0;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}
.about {
  font-size: 18px;
  margin-bottom: 14px;
}
.body > p.dim {
  margin-bottom: 8px;
}
.end {
  margin-top: 24px;
}
.st {
  margin-top: 18px;
}
.kids .art {
  height: clamp(200px, 48vh, 460px);
  mask: none;
  border-radius: 0 0 44px 44px;
  box-shadow: 0 8px 0 #17324d1f;
}
.kids .body {
  margin-top: 26px;
  text-align: center;
}
.kids .acts {
  justify-content: center;
}
.kids .top .btn {
  background: #fff;
}
@media (max-height: 480px) {
  .art {
    height: 46vh;
  }
  .acts {
    margin: 14px 0 10px;
  }
}
</style>
