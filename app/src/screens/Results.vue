<script setup lang="ts">
import { plural, t } from '../core/i18n';
import { computed, ref, watch } from 'vue';
import type { PieceCard, PieceInfo, Rating, Session } from '../core/types';
import type { Report } from '../audio/judge';
import { lean, ratingFor, tuned } from '../core/verdict';
import { RATINGS, hardest, nextRate, starsFor } from '../core/practice';
import { kids, rate as saveRating, stateOf } from '../core/state';
import { swap } from '../core/nav';
import Stars from '../ui/Stars.vue';
import Icon from '../ui/Icon.vue';
import { friend } from '../core/friends';
const p = defineProps<{
  session: Session;
  info: PieceInfo;
  next: PieceCard | null;
  report: Report | null;
  thinking: boolean;
  /** the last movement of a work played whole */ suite?: boolean;
}>();
const emit = defineEmits<{
  rated: [r: Rating];
  again: [rate?: number, passage?: [number, number]];
  leave: [];
  look: [];
}>();
const pct = computed(() => Math.round(p.session.rate * 100)),
  stars = computed(() => starsFor(p.session)),
  mine = ref<Rating | null>(null);
const hard = computed(() => hardest(stateOf(p.info.id).heat, p.info.bars)),
  after = computed(() => (mine.value ? nextRate(p.session.rate, mine.value) : p.session.rate));
const tip = computed(() =>
  stars.value === 1
    ? t('Toca a velocidad normal y ganas otra estrella.')
    : stars.value === 2
      ? t('Quita la flauta guía y consigue la tercera.')
      : t('¡Tú y la banda, sin ayuda!'),
);
const heard = computed(() => (p.report && !p.report.deaf ? p.report : null)),
  pc = computed(() => Math.floor((heard.value?.accuracy ?? 0) * 100));
const bits = computed(() => {
  const r = heard.value;
  return r
    ? [
        r.wrong && plural(r.wrong, 'cambiada', 'cambiadas'),
        r.missing && plural(r.missing, 'sin sonar', 'sin sonar'),
        r.doubt && plural(r.doubt, 'que no he oído bien', 'que no he oído bien'),
      ]
        .filter(Boolean)
        .join(' · ')
    : '';
});
watch(
  heard,
  (r) => {
    if (r) mine.value = ratingFor(r.accuracy);
  },
  { immediate: true },
);
function choose(r: Rating) {
  mine.value = r;
  emit('rated', r);
  void saveRating({ ...p.session, rating: r });
}
function follow() {
  void swap({ piece: p.next!.id, stand: false, loop: null, suite: false, flowing: false }, 1);
}
</script>
<template>
  <div class="res" role="dialog" aria-modal="true" :aria-label="t('Final de la pieza')">
    <div class="box">
      <template v-if="kids"
        ><img class="fr" :src="friend(info.id)" alt="" width="150" height="150" /><Stars
          :n="stars"
          :size="72"
          pop
        />
        <h2>{{ ['', t('¡Muy bien!'), t('¡Genial!'), t('¡Bravo!')][stars] }}</h2>
        <p v-if="heard && heard.accuracy > 0.5">{{ t('He oído {0} notas en su sitio.', heard.ok) }}</p>
        <p>{{ tip }}</p>
        <div class="acts">
          <button class="btn main big" @click="emit('again')">
            <Icon name="play" :size="28" />{{ t('Otra vez') }}</button
          ><button v-if="next" class="btn big soft" @click="follow">{{ t('Siguiente') }}</button
          ><button class="btn big soft" @click="emit('leave')">{{ t('Salir') }}</button>
        </div></template
      >
      <template v-else>
        <template v-if="heard"
          ><p class="pc num">{{ pc }} %</p>
          <h2>{{ t('de las notas, al {0} % de velocidad', pct) }}</h2>
          <p v-if="bits" class="dim">{{ bits }}</p>
          <p v-if="lean(heard) || tuned(heard)" class="dim">{{ lean(heard) }} {{ tuned(heard) }}</p></template
        >
        <h2 v-else>
          {{ suite ? t('La obra entera, de principio a fin') : t('De principio a fin, al {0} %', pct) }}
        </h2>
        <div v-if="thinking" class="th" role="status">
          <i />
          <p>{{ t('Repasando lo que has tocado…') }}</p>
        </div>
        <template v-else-if="!mine"
          ><p v-if="report?.deaf" class="dim">
            {{
              t(
                'Esta vez no te he oído bien. Prueba con auriculares, o acércate más al micrófono y baja la banda.',
              )
            }}
          </p>
          <p class="dim">{{ t('¿Cómo ha salido?') }}</p>
          <div class="acts">
            <button v-for="(name, r) in RATINGS" :key="r" class="btn soft" @click="choose(r as Rating)">
              {{ t(name) }}
            </button>
          </div></template
        >
        <template v-else
          ><p class="dim">
            {{
              mine === 'clean'
                ? after > session.rate
                  ? t('Ya la tienes a esta velocidad. Prueba un poco más rápido.')
                  : t('Ya la dominas.')
                : mine === 'lost'
                  ? t('Baja un poco y deja que las notas lleguen solas.')
                  : t('Una vuelta más a la misma velocidad suele bastar.')
            }}
          </p>
          <div class="acts col">
            <button class="btn main" @click="emit('again', after)">
              <Icon name="play" />{{ t('Otra vez al {0} %', Math.round(after * 100)) }}
            </button>
            <button v-if="heard && heard.wrong + heard.missing" class="btn soft" @click="emit('look')">
              <Icon name="text" />{{ t('Ver los fallos en la partitura') }}
            </button>
            <button v-if="hard && mine !== 'clean'" class="btn soft" @click="emit('again', undefined, hard)">
              <Icon name="loop" />{{ t('Repetir los compases {0}–{1}', hard[0] + 1, hard[1] + 1) }}
            </button>
            <button v-if="next && mine === 'clean'" class="btn soft" @click="follow">
              {{ t('Siguiente: {0}', next.title) }}
            </button>
          </div></template
        >
        <button class="btn quiet" @click="emit('leave')">{{ t('Salir') }}</button>
      </template>
    </div>
  </div>
</template>
<style scoped>
.res {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 16px;
  background: #04101573;
  animation: f 0.4s ease;
  color: var(--ink);
  overflow: auto;
}
.box {
  background: var(--bg2);
  border-radius: 32px;
  padding: 32px 28px 22px;
  text-align: center;
  width: min(520px, 100%);
  animation: b 0.5s var(--ease);
}
h2 {
  font-size: 32px;
  margin: 6px 0 10px;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin: 20px 0 6px;
}
.col {
  flex-direction: column;
  align-items: stretch;
}
.col .btn {
  white-space: normal;
  padding-block: 10px;
}
.res .btn.soft {
  background: var(--card2);
  color: var(--ink);
}
.quiet {
  background: none;
  color: var(--dim);
  margin-top: 4px;
}
.pc {
  font: 800 84px/1 var(--display);
  margin-bottom: 4px;
}
.pc + h2 {
  font-size: 21px;
}
.th {
  padding: 18px 0;
}
.th i {
  display: block;
  height: 6px;
  border-radius: 3px;
  margin-bottom: 14px;
  background: linear-gradient(90deg, var(--card2) 30%, var(--amber) 50%, var(--card2) 70%) 0/300% 100%;
  animation: t 1.4s linear infinite;
}
@keyframes t {
  from {
    background-position: 100% 0;
  }
  to {
    background-position: 0 0;
  }
}
@keyframes f {
  from {
    opacity: 0;
  }
}
@keyframes b {
  from {
    transform: translateY(40px) scale(0.96);
    opacity: 0;
  }
}
@keyframes hop {
  0%,
  to {
    transform: translateY(0) scale(1.06, 0.94);
  }
  50% {
    transform: translateY(-26px) rotate(5deg);
  }
}
.fr {
  display: block;
  margin: 0 auto 6px;
  animation: hop 0.8s ease-in-out 6;
}
@media (max-height: 480px) {
  .fr {
    width: 80px;
    height: 80px;
  }
  .box {
    padding: 16px 22px 10px;
    border-radius: 24px;
  }
  h2 {
    font-size: 25px;
  }
  .pc {
    font-size: 52px;
  }
  .acts {
    margin: 10px 0 4px;
  }
  .col {
    flex-direction: row;
  }
}
</style>
