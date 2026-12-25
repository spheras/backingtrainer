<script setup lang="ts">
import { computed } from 'vue'
import type { PieceCard } from '../core/types'
import { arrange, SORTS, type Sort } from '../core/catalog'
import { mmss } from '../core/time'
import { settings, stateOf, states } from '../core/state'
import Cover from './Cover.vue'
import Icon from './Icon.vue'
import Level from './Level.vue'
const p = defineProps<{ pieces: PieceCard[]; opened: string | null }>()
const emit = defineEmits<{ open: [PieceCard] }>()
const sort = computed<Sort>(() => (settings.sort in SORTS ? settings.sort : 'level') as Sort)
const groups = computed(() => arrange(p.pieces, sort.value, settings.reverse, id => states[id]?.last ?? 0))
function by(k: Sort) { if (k !== sort.value) { settings.sort = k; settings.reverse = false } }
const under = (c: PieceCard) => [sort.value === 'author' && c.subtitle ? '' : c.composer, c.subtitle, c.alone ? 'sin banda' : ''].filter(Boolean).join(' · ')
</script>
<template>
  <div class="bar"><span id="by" class="dim">Ordenar por</span><button class="turn" :aria-pressed="settings.reverse" aria-label="Al revés" @click="settings.reverse = !settings.reverse"><Icon :name="settings.reverse ? 'up' : 'down'" :size="20" />{{ settings.reverse ? 'Al revés' : 'En orden' }}</button></div>
  <div class="hs chips" role="group" aria-labelledby="by"><button v-for="(name, k) in SORTS" :key="k" class="chip" :aria-pressed="sort === k" @click="by(k)">{{ name }}</button></div>
  <section v-for="g in groups" :key="g.name">
    <h2><Level v-if="g.level" :n="g.level" /><span>{{ g.name }}</span><small class="num">{{ g.list.length }}</small></h2>
    <div class="list"><button v-for="c in g.list" :key="c.id" class="it" @click="emit('open', c)">
      <span class="art" :style="opened === c.id ? { viewTransitionName: 'cover' } : undefined"><Cover :card="c" /></span>
      <span class="tx"><b>{{ c.title }}</b><span>{{ under(c) }}</span></span>
      <Icon v-if="stateOf(c.id).fav" name="heart" fill :size="18" class="fav" />
      <span class="end"><Level :n="c.level" /><span class="num">{{ mmss(c.duration) }}</span></span>
    </button></div>
  </section>
</template>
<style scoped>
.bar{display:flex;align-items:center;justify-content:space-between;margin-top:14px}.turn{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 4px 0 12px;font-weight:600;color:var(--amber)}
.chips{gap:8px}
h2{position:sticky;top:calc(-20px - var(--st));z-index:1;display:flex;align-items:center;gap:12px;font-size:21px;margin:18px calc(-20px - var(--sr)) 0 calc(-20px - var(--sl));padding:calc(12px + var(--st)) calc(20px + var(--sr)) 10px calc(20px + var(--sl));background:var(--bg)}
h2 small{font:600 15px var(--body);color:var(--dim)}
.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(340px,100%),1fr));column-gap:28px}
.it{display:flex;align-items:center;gap:14px;min-height:76px;padding:8px 0;text-align:left;border-bottom:1px solid var(--line);content-visibility:auto;contain-intrinsic-height:76px;transition:opacity .15s}.it:active{opacity:.6}
.art{width:58px;height:58px;border-radius:14px;overflow:hidden;flex:none;contain:paint}.tx{flex:1;min-width:0;display:grid;gap:3px}
.tx b{font:700 18px/1.15 var(--display);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.tx span{color:var(--dim);font-size:15px;line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.end{display:grid;justify-items:end;gap:5px;color:var(--dim);font-size:15px;flex:none}.fav{color:var(--coral)}
@media (min-width:900px){h2{margin-inline:-36px;padding-inline:36px}}
</style>
