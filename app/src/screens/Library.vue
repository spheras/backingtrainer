<script lang="ts">
import { ref as keep } from 'vue'
/** Survives going into a piece and coming back */
const text = keep(''), level = keep(0), only = keep<'' | 'fav' | 'new' | 'mine' | 'alone'>('')
let top = 0
const rows: Record<number, number> = {}
</script>
<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import type { PieceCard } from '../core/types'
import { LEVELS, suggest } from '../core/practice'
import { mmss } from '../core/time'
import { kids, loadError, pieces, profile, refreshPieces, settings, stateOf, states } from '../core/state'
import { go, tab } from '../core/nav'
import Catalogue from '../ui/Catalogue.vue'
import Cover from '../ui/Cover.vue'
import Icon from '../ui/Icon.vue'
import Level from '../ui/Level.vue'
import Stars from '../ui/Stars.vue'
defineProps<{ opened: string | null }>()
const el = ref<HTMLElement>(), hs = () => [...el.value!.querySelectorAll('.hs')]
onMounted(() => { el.value!.scrollTop = top; hs().forEach((r, i) => { r.scrollLeft = rows[i] ?? 0 }) })
onBeforeUnmount(() => { top = el.value!.scrollTop; hs().forEach((r, i) => { rows[i] = r.scrollLeft }) })
const flat = (s: string) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
const all = computed(() => pieces.value.filter(p => !kids.value || p.kids || p.imported))
const filtering = computed(() => !!(text.value.trim() || level.value || only.value))
const found = computed(() => { const q = flat(text.value.trim()); return all.value.filter(p => (!q || flat(`${p.title} ${p.subtitle} ${p.composer} ${p.collection}`).includes(q)) && (!level.value || p.level === level.value) && (only.value !== 'fav' || stateOf(p.id).fav) && (only.value !== 'new' || !states[p.id]?.plays) && (only.value !== 'mine' || p.imported) && (only.value !== 'alone' || p.alone)) })
const last = computed(() => { const s = Object.values(states).filter(x => x.last).sort((a, b) => b.last - a.last).map(x => pieces.value.find(p => p.id === x.piece)).find(Boolean); return s ?? null })
const hero = computed(() => last.value ?? suggest(all.value.filter(p => !p.imported), states, profile.value?.level ?? 1, 1, kids.value)[0])
const ideas = computed(() => suggest(all.value.filter(p => p.id !== hero.value?.id), states, profile.value?.level ?? 1, 8, kids.value))
const groups = computed(() => { const m = new Map<string, PieceCard[]>(); for (const p of all.value) { const k = p.imported ? 'Las mías' : p.collection; m.set(k, [...(m.get(k) ?? []), p]) } return [...m] })
const openPiece = (p: PieceCard) => go({ piece: p.id })
const hi = computed(() => { const h = new Date().getHours(); return h < 6 ? 'Buenas noches' : h < 13 ? 'Buenos días' : h < 21 ? 'Buenas tardes' : 'Buenas noches' })
const cover = (p: PieceCard, o: string | null) => (o === p.id ? { viewTransitionName: 'cover' } : undefined)
</script>
<template>
  <div ref="el" class="screen">
    <div class="wide">
      <header class="row head"><h1 class="grow">{{ hi }}<template v-if="profile">, {{ profile.name }}</template></h1><component :is="kids ? 'span' : 'button'" v-if="profile" class="who" :style="{ background: profile.color }" :aria-label="`Perfil de ${profile.name}`" @click="!kids && tab('settings')">{{ profile.name[0]?.toUpperCase() }}</component></header>
      <div v-if="loadError" class="panel err"><p>{{ loadError }}</p><button class="btn" @click="refreshPieces()">Reintentar</button></div>

      <template v-if="kids"><div class="grid big"><button v-for="(p, i) in all" :key="p.id" class="k press" :style="{ '--d': Math.min(i, 10) * 40 + 'ms' }" @click="openPiece(p)"><span class="art" :style="cover(p, opened)"><Cover :card="p" /></span><b>{{ p.title }}</b><Stars :n="stateOf(p.id).stars" :size="28" /></button></div></template>
      <template v-else>
        <div class="two" role="group" aria-label="Qué se ve"><button :aria-pressed="!settings.whole" @click="settings.whole = false">Para ti</button><button :aria-pressed="settings.whole" @click="settings.whole = true">Todas <span class="num">{{ all.length }}</span></button></div>
        <button v-if="hero && !filtering && !settings.whole" class="hero press" @click="openPiece(hero)"><Cover :card="hero" wide /><span class="ov"><small>{{ last ? 'Sigue donde lo dejaste' : 'Para empezar' }}</small><strong>{{ hero.title }}</strong><span class="row">{{ hero.composer }}<Level :n="hero.level" /><span v-if="last" class="num">{{ Math.round(stateOf(hero.id).rate * 100) }} %</span></span></span></button>
        <div class="find"><label class="s"><Icon name="search" :size="20" /><input v-model="text" type="search" placeholder="Buscar pieza o compositor" aria-label="Buscar"></label></div>
        <div class="hs chips"><button class="chip" :aria-pressed="!filtering" @click="text = ''; level = 0; only = ''">Todo</button><button class="chip" :aria-pressed="only === 'fav'" @click="only = only === 'fav' ? '' : 'fav'">Favoritas</button><button class="chip" :aria-pressed="only === 'new'" @click="only = only === 'new' ? '' : 'new'">Sin tocar</button><button v-if="all.some(p => p.alone)" class="chip" :aria-pressed="only === 'alone'" @click="only = only === 'alone' ? '' : 'alone'">Sin banda</button><button v-for="n in 5" :key="n" class="chip" :aria-pressed="level === n" @click="level = level === n ? 0 : n">{{ LEVELS[n] }}</button><button class="chip" @click="go({ importing: true })"><Icon name="plus" :size="18" style="vertical-align:-4px" /> Añadir la mía</button></div>
        <Catalogue v-if="settings.whole && found.length" :pieces="found" :opened="opened" @open="openPiece" />
        <template v-else-if="filtering || settings.whole"><div v-if="found.length" class="grid"><button v-for="p in found" :key="p.id" class="c press" @click="openPiece(p)"><span class="art" :style="cover(p, opened)"><Cover :card="p" /></span><b>{{ p.title }}</b><span class="m"><Level :n="p.level" />{{ p.composer }}</span></button></div><p v-else class="none">Nada por aquí. <button class="lnk" @click="text = ''; level = 0; only = ''">Ver todo</button></p></template>
        <template v-else>
          <section v-if="ideas.length"><h2>A tu medida</h2><div class="hs"><button v-for="p in ideas" :key="p.id" class="c press" @click="openPiece(p)"><span class="art"><Cover :card="p" /></span><b>{{ p.title }}</b><span class="m"><Level :n="p.level" />{{ mmss(p.duration) }}</span></button></div></section>
          <section v-for="[name, list] in groups" :key="name"><h2>{{ name }}</h2><div class="hs"><button v-for="p in list" :key="p.id" class="c press" @click="openPiece(p)"><span class="art" :style="cover(p, opened)"><Cover :card="p" /></span><b>{{ p.title }}</b><span class="m"><Level :n="p.level" />{{ p.composer }}</span></button></div></section>
        </template>
      </template>
    </div>
  </div>
</template>
<style scoped>
.head{margin-bottom:20px}h1{font-size:clamp(28px,5vw,40px)}.who{display:grid;place-items:center;width:50px;height:50px;border-radius:50%;color:#1b0d08;font:800 22px var(--display);flex:none}
.hero{position:relative;display:block;width:100%;height:clamp(190px,34vh,300px);border-radius:28px;overflow:hidden;text-align:left;margin-bottom:20px}.ov{position:absolute;inset:auto 0 0;padding:70px 22px 18px;background:linear-gradient(#07161c00,#07161cd9);display:flex;flex-direction:column;gap:3px}.ov small{font-size:16px;color:var(--amber);font-weight:600}.ov strong{font:800 clamp(26px,5vw,40px)/1.05 var(--display)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:4px;padding:4px;border-radius:27px;background:var(--bg2);margin-bottom:18px;max-width:420px}.two button{min-height:46px;border-radius:23px;font:700 18px var(--display);color:var(--dim);transition:background-color .2s,color .2s}.two [aria-pressed=true]{background:var(--ink);color:var(--bg)}.two span{opacity:.65;font-weight:600;margin-left:4px}
.find{margin-bottom:12px}.s{position:relative;display:block}.s svg{position:absolute;left:16px;top:15px;color:var(--dim)}.s input{padding-left:46px;border-radius:25px}.chips{gap:8px;margin-bottom:6px}
section{margin-top:26px}h2{font-size:24px;margin-bottom:8px}.c{width:156px;text-align:left;display:block}.art{display:block;aspect-ratio:1;border-radius:var(--r);overflow:hidden;margin-bottom:9px;contain:paint}
.c b,.k b{display:block;font:700 17px/1.15 var(--display);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.m{display:flex;align-items:center;gap:8px;color:var(--dim);font-size:15px;margin-top:4px;white-space:nowrap;overflow:hidden}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:22px 16px;margin-top:18px}.grid .c{width:auto}.grid.big{grid-template-columns:repeat(auto-fill,minmax(min(210px,44%),1fr));gap:26px 20px}
.k{text-align:center;animation:in .5s var(--ease) both;animation-delay:var(--d)}.k .art{box-shadow:0 10px 0 #0003}.k b{font-size:21px;margin:14px 0 6px}@keyframes in{from{transform:translateY(30px) scale(.94);opacity:0}}
.none{padding:40px 0;text-align:center;color:var(--dim)}.lnk{color:var(--amber);font-weight:600;min-height:44px;text-decoration:underline}.err{margin-bottom:18px;display:grid;gap:12px;justify-items:start}
@media (min-width:900px){.c{width:186px}}
</style>
