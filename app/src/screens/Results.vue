<script setup lang="ts">
import { computed, ref } from 'vue'
import type { PieceCard, PieceInfo, Rating, Session } from '../core/types'
import { RATINGS, hardest, nextRate, starsFor } from '../core/practice'
import { kids, rate as saveRating, stateOf } from '../core/state'
import { swap } from '../core/nav'
import Stars from '../ui/Stars.vue'
import Icon from '../ui/Icon.vue'
const p = defineProps<{ session: Session; info: PieceInfo; next: PieceCard | null }>()
const emit = defineEmits<{ rated: [r: Rating]; again: [rate?: number, passage?: [number, number]]; leave: [] }>()
const pct = computed(() => Math.round(p.session.rate * 100)), stars = computed(() => starsFor(p.session)), mine = ref<Rating | null>(null)
const hard = computed(() => hardest(stateOf(p.info.id).heat, p.info.bars)), after = computed(() => (mine.value ? nextRate(p.session.rate, mine.value) : p.session.rate))
const tip = computed(() => stars.value === 1 ? 'Toca a velocidad normal y ganas otra estrella.' : stars.value === 2 ? 'Quita la flauta guía y consigue la tercera.' : '¡Tú y la banda, sin ayuda!')
function choose(r: Rating) { mine.value = r; emit('rated', r); void saveRating({ ...p.session, rating: r }) }
function follow() { void swap({ piece: p.next!.id, stand: false, listen: false, loop: null }, 1) }
</script>
<template>
  <div class="res" role="dialog" aria-modal="true" aria-label="Final de la pieza">
    <div class="box">
      <template v-if="kids"><Stars :n="stars" :size="72" pop /><h2>{{ ['', '¡Muy bien!', '¡Genial!', '¡Bravo!'][stars] }}</h2><p>{{ tip }}</p>
        <div class="acts"><button class="btn main big" @click="emit('again')"><Icon name="play" :size="28" />Otra vez</button><button v-if="next" class="btn big soft" @click="follow">Siguiente</button><button class="btn big soft" @click="emit('leave')">Salir</button></div></template>
      <template v-else>
        <h2>De principio a fin, al {{ pct }} %</h2>
        <template v-if="!mine"><p class="dim">¿Cómo ha salido?</p><div class="acts"><button v-for="(t, r) in RATINGS" :key="r" class="btn soft" @click="choose(r as Rating)">{{ t }}</button></div></template>
        <template v-else><p class="dim">{{ mine === 'clean' ? (after > session.rate ? 'Ya la tienes a esta velocidad. Prueba un poco más rápido.' : 'Ya la dominas.') : mine === 'lost' ? 'Baja un poco y deja que las notas lleguen solas.' : 'Una vuelta más a la misma velocidad suele bastar.' }}</p>
          <div class="acts col"><button class="btn main" @click="emit('again', after)"><Icon name="play" />Otra vez al {{ Math.round(after * 100) }} %</button>
            <button v-if="hard && mine !== 'clean'" class="btn soft" @click="emit('again', undefined, hard)"><Icon name="loop" />Repetir los compases {{ hard[0] + 1 }}–{{ hard[1] + 1 }}</button>
            <button v-if="next && mine === 'clean'" class="btn soft" @click="follow">Siguiente: {{ next.title }}</button></div></template>
        <button class="btn quiet" @click="emit('leave')">Salir</button>
      </template>
    </div>
  </div>
</template>
<style scoped>
.res{position:absolute;inset:0;display:grid;place-items:center;padding:16px;background:#04101573;animation:f .4s ease;color:var(--ink);overflow:auto}
.box{background:var(--bg2);border-radius:32px;padding:32px 28px 22px;text-align:center;width:min(520px,100%);animation:b .5s var(--ease)}h2{font-size:32px;margin:6px 0 10px}
.acts{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin:20px 0 6px}.col{flex-direction:column;align-items:stretch}.col .btn{white-space:normal;padding-block:10px}.res .btn.soft{background:var(--card2);color:var(--ink)}.quiet{background:none;color:var(--dim);margin-top:4px}
@keyframes f{from{opacity:0}}@keyframes b{from{transform:translateY(40px) scale(.96);opacity:0}}
@media (max-height:480px){.box{padding:16px 22px 10px;border-radius:24px}h2{font-size:25px}.acts{margin:10px 0 4px}.col{flex-direction:row}}
</style>
