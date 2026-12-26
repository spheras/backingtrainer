<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import type { PieceCard, PieceInfo } from '../core/types'
import { hardest, LEVELS } from '../core/practice'
import { mmss } from '../core/time'
import { pieceInfo, sample } from '../core/content'
import { db } from '../core/db'
import { kids, offline, patchState, refreshPieces, sessions, stateOf, toast } from '../core/state'
import { back, go } from '../core/nav'
import { warmUp } from '../score/client'
import { engine } from '../audio/engine'
import Cover from '../ui/Cover.vue'
import Icon from '../ui/Icon.vue'
import Level from '../ui/Level.vue'
import Stars from '../ui/Stars.vue'
import Sheet from '../ui/Sheet.vue'
const p = defineProps<{ card: PieceCard }>()
const info = shallowRef<PieceInfo>(), asking = shallowRef(false), st = computed(() => stateOf(p.card.id))
onMounted(async () => { warmUp(); info.value = await pieceInfo(p.card).catch(() => undefined) })
const hard = computed(() => (info.value ? hardest(st.value.heat, info.value.bars) : null))
const mine = computed(() => sessions.value.filter(s => s.piece === p.card.id))
const stand = (x: { loop?: [number, number] | null; rate?: number } = {}) => { hush(); void engine().unlock(); if (x.rate) void patchState(p.card.id, { rate: x.rate }); void go({ stand: true, loop: x.loop ?? null }) }
const taste = sample(p.card), tasting = ref(false); let sound: HTMLAudioElement | null = null
function hush() { tasting.value = false; sound?.pause(); sound = null }
function listen() {
  if (tasting.value) { hush(); return }
  const a = (sound = new Audio(taste!)); tasting.value = true; a.onended = () => { if (sound === a) hush() }
  a.play().catch(() => { if (sound === a) { hush(); toast(navigator.onLine === false ? 'Sin conexión no se puede oír la muestra' : 'No se ha podido oír la muestra') } })
}
onBeforeUnmount(hush)
async function remove() { await (await db()).delete('pieces', p.card.id); asking.value = false; await refreshPieces(); back() }
</script>
<template>
  <div class="screen pc">
    <div class="art" style="view-transition-name:cover"><Cover :card="card" wide /></div>
    <div class="top row"><button class="btn round soft" aria-label="Volver" @click="back()"><Icon name="back" /></button><span class="grow" /><button v-if="!kids" class="btn round soft" :aria-pressed="st.fav" :aria-label="st.fav ? 'Quitar de favoritas' : 'Añadir a favoritas'" @click="patchState(card.id, { fav: !st.fav })"><Icon name="heart" :fill="st.fav" /></button><button v-if="card.imported && !kids" class="btn round soft" aria-label="Borrar pieza" @click="asking = true"><Icon name="trash" /></button></div>
    <div class="body mid">
      <h1>{{ card.title }}</h1><p class="sub">{{ card.composer }}<template v-if="card.subtitle"> · {{ card.subtitle }}</template></p>
      <template v-if="kids"><Stars :n="st.stars" :size="54" class="st" /><div class="acts"><button class="btn main big" @click="stand({ rate: st.stars ? 1 : 0.7 })"><Icon name="play" :size="30" />Tocar</button><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen"><Icon :name="tasting ? 'pause' : 'ear'" />{{ tasting ? 'Parar' : 'Oír un trocito' }}</button></div></template>
      <template v-else>
        <div class="acts"><button class="btn main big" @click="stand()"><Icon name="play" :size="30" />Tocar<span v-if="st.plays && st.rate !== 1" class="at num">{{ Math.round(st.rate * 100) }} %</span></button><button v-if="taste" class="btn big soft" :aria-pressed="tasting" @click="listen"><Icon :name="tasting ? 'pause' : 'ear'" />{{ tasting ? 'Parar la muestra' : 'Oír una muestra' }}</button></div>
        <button v-if="hard" class="btn soft hard" @click="stand({ loop: hard })"><Icon name="loop" />Practicar los compases {{ hard[0] + 1 }}–{{ hard[1] + 1 }}, los que más repites</button>
        <dl><div><dt>Nivel</dt><dd><Level :n="card.level" /> {{ LEVELS[card.level] }}</dd></div><div><dt>Duración</dt><dd class="num">{{ mmss(card.duration) }}</dd></div><div v-if="card.keyName"><dt>Tonalidad</dt><dd>{{ card.keyName }}</dd></div><div v-if="st.best"><dt>Tu mejor velocidad</dt><dd class="num">{{ Math.round((st.clean || st.best) * 100) }} %{{ st.clean ? ' limpia' : '' }}</dd></div><div v-if="mine.length"><dt>Has practicado</dt><dd class="num">{{ Math.max(1, Math.round(st.seconds / 60)) }} min</dd></div></dl>
        <template v-if="info"><p v-if="info.about" class="about">{{ info.about }}</p><p v-if="info.reasons?.length" class="dim">Por qué este nivel: {{ info.reasons.join(', ') }}.</p><p v-if="card.alone" class="dim">Partitura para tocar a solas: sin acompañamiento, con metrónomo si lo quieres.</p><p v-if="card.duo" class="dim">Para dos flautas: eliges qué voz tocas y la otra te acompaña.</p><p v-else-if="info.parts?.length" class="dim">Te acompañan: {{ info.parts.map(x => x.toLowerCase()).join(', ') }}.</p>
          <p class="dim small end">{{ offline.has(card.id) ? 'Guardada para tocar sin conexión. ' : '' }}{{ info.rights }} {{ info.credits }}</p></template>
      </template>
    </div>
    <Sheet v-if="asking" title="¿Borrar esta pieza?" @close="asking = false"><p>Se borra de este dispositivo todo lo que añadiste de ella. Tus minutos de práctica se conservan.</p><div class="row" style="margin-top:18px"><button class="btn soft grow" @click="asking = false">Conservar</button><button class="btn main grow" @click="remove">Borrar</button></div></Sheet>
  </div>
</template>
<style scoped>
.pc{padding:0 0 calc(30px + var(--sb))}.art{height:clamp(190px,42vh,420px);overflow:hidden;mask:linear-gradient(#000 62%,#0000)}
.top{position:absolute;inset:calc(12px + var(--st)) calc(14px + var(--sr)) auto calc(14px + var(--sl))}.top .btn{background:#07161c99}.body{position:relative;margin-top:-54px;padding:0 22px}
h1{font-size:clamp(34px,7vw,56px);font-weight:800}.sub{font-size:18px;margin-top:8px;color:var(--dim)}.acts{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0 14px}.acts .big{flex:1 1 190px}.at{font:600 17px var(--body);opacity:.75}
.hard{white-space:normal;text-align:left;padding-block:10px;width:100%;justify-content:flex-start}dl{display:flex;flex-wrap:wrap;gap:16px 30px;margin:26px 0}dt{color:var(--dim);font-size:15px}dd{margin:2px 0 0;font-weight:600;display:flex;align-items:center;gap:8px}.about{font-size:18px;margin-bottom:14px}.body>p.dim{margin-bottom:8px}.end{margin-top:24px}.st{margin-top:18px}
@media (max-height:480px){.art{height:46vh}.acts{margin:14px 0 10px}}
</style>
