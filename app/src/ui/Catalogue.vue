<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, onBeforeUnmount, onMounted, ref } from 'vue';
import type { PieceCard } from '../core/types';
import { arrange, BAR, folk, SORTS, type Sort } from '../core/catalog';
import { pulses, type FacetId, type Option } from '../core/filter';
import { foreign, moved, possible } from '../core/instruments';
import { mmss } from '../core/time';
import { notable } from '../core/versions';
import { settings, standing } from '../core/state';
import Bar from './Bar.vue';
import Cover from './Cover.vue';
import Icon from './Icon.vue';
import Level from './Level.vue';
import Theirs from './Theirs.vue';
const p = defineProps<{
  pieces: PieceCard[];
  opened: string | null;
  options: Record<FacetId, Option[]>;
  /** all the rows from the beginning, to go back to one of them */ ready?: boolean;
}>();
const emit = defineEmits<{ open: [PieceCard]; toggle: [FacetId, string] }>();
const sort = computed<Sort>(() => (settings.sort in SORTS ? settings.sort : 'level') as Sort);
const groups = computed(() =>
  arrange(p.pieces, sort.value, settings.reverse, (id) => standing.value[id]?.last ?? 0),
);
/** The first screen at once, and the rest right after, so that the tab answers to the finger */
const FIRST = 24,
  room = ref(p.ready ? Infinity : FIRST);
const laid = computed(() => {
  let left = room.value;
  return groups.value.flatMap((g) => {
    const rows = g.list.slice(0, Math.max(0, left));
    left -= g.list.length;
    return rows.length ? [{ ...g, rows }] : [];
  });
});
let later = 0;
onMounted(() => {
  const more = () => {
    room.value = room.value < p.pieces.length ? room.value * 2 : Infinity;
    if (room.value < Infinity) later = window.setTimeout(more, 60);
  };
  if (room.value < Infinity) later = window.setTimeout(more, 120);
});
onBeforeUnmount(() => clearTimeout(later));
/** Touching the order in use turns it round */
function by(k: Sort) {
  if (k === sort.value) settings.reverse = !settings.reverse;
  else {
    settings.sort = k;
    settings.reverse = false;
  }
}
const total = computed(() => {
  const m = Math.round(p.pieces.reduce((a, c) => a + c.duration, 0) / 60);
  return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`;
});
/** For which other instrument it is, and whether it had to be moved to fit in the one at hand */
const whose = (c: PieceCard) => {
  const x = foreign(c),
    { page } = moved(c);
  return [
    x && t('For {0}', x.instrument.title.toLowerCase()),
    page > 0 ? t('adapted: an octave higher') : page < 0 ? t('adapted: an octave lower') : x && t('as it is'),
  ]
    .filter(Boolean)
    .join(' · ');
};
const under = (c: PieceCard) =>
  [
    c.subtitle && (sort.value === 'author' || c.subtitle.includes(c.composer) || folk(c))
      ? ''
      : t(c.composer),
    c.subtitle,
    c.duo ? t('duet') : c.alone ? t('no band') : '',
    sort.value === 'kind' ? '' : c.from,
  ]
    .filter(Boolean)
    .join(' · ');
</script>
<template>
  <div class="hs chips" role="group" :aria-label="t('Sort by')">
    <button
      v-for="(name, k) in SORTS"
      :key="k"
      class="chip"
      :aria-pressed="sort === k"
      :title="sort === k ? t('Tap to reverse') : undefined"
      @click="by(k)"
    >
      {{ t(name) }}<Icon v-if="sort === k" :name="settings.reverse ? 'up' : 'down'" :size="16" /><span
        v-if="sort === k"
        class="sr"
        >{{ settings.reverse ? t('reversed') : t('in order') }}</span
      >
    </button>
  </div>
  <Bar
    :id="BAR[sort]"
    :name="SORTS[sort]"
    :options="options[BAR[sort]]"
    @toggle="emit('toggle', BAR[sort], $event)"
  />
  <slot />
  <p v-if="pieces.length" class="sum">
    <b class="num">{{ pieces.length }}</b> {{ t(pieces.length === 1 ? 'piece' : 'pieces') }}
    <span>{{ t('· {0} of music', total) }}</span>
  </p>
  <section v-for="(g, n) in laid" :key="g.name">
    <h2>
      <Level v-if="g.level" :n="g.level" /><span>{{ t(g.name) }}</span
      ><small class="num">{{ g.list.length }}</small>
    </h2>
    <div class="list">
      <button v-for="(c, i) in g.rows" :key="c.id" :data-id="c.id" class="it" @click="emit('open', c)">
        <span class="art" :style="opened === c.id ? { viewTransitionName: 'cover' } : undefined"
          ><Cover :card="c" :now="opened === c.id || (!n && i < 10)"
        /></span>
        <span class="tx"
          ><b>{{ c.title }}</b
          ><span>{{ under(c) }}</span
          ><span v-if="notable(c)" class="kind">{{ t(notable(c)) }}</span
          ><span v-if="!possible(c)" class="never">{{ t('Impossible on your instrument') }}</span
          ><span v-else-if="whose(c)" class="whose">{{ whose(c) }}</span></span
        >
        <Theirs :card="c" />
        <Icon v-if="standing[c.id]?.fav" name="heart" fill :size="18" class="fav" />
        <span class="end"
          ><Level :n="c.level" /><span class="num">{{
            sort === 'pace' ? `${pulses(c)}/min` : mmss(c.duration)
          }}</span></span
        >
      </button>
    </div>
  </section>
</template>
<style scoped>
.tx .kind {
  font-weight: 600;
}
.tx .whose {
  color: var(--gold);
}
.tx .never {
  color: var(--flame);
  font-weight: 600;
}
.sum {
  margin-top: 16px;
  color: var(--dim);
}
.sum b {
  font: 800 26px/1 var(--display);
  color: var(--ink);
  margin-right: 3px;
}
.chips {
  gap: 8px;
  margin-top: 14px;
}
.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.sr {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
h2 {
  position: sticky;
  top: calc(-20px - var(--st));
  z-index: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 21px;
  margin: 18px calc(-20px - var(--sr)) 0 calc(-20px - var(--sl));
  padding: calc(12px + var(--st)) calc(20px + var(--sr)) 10px calc(20px + var(--sl));
  background: var(--bg);
}
h2 small {
  font: 600 15px var(--body);
  color: var(--dim);
}
.list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(min(340px, 100%), 1fr));
  column-gap: 28px;
}
.it {
  display: flex;
  align-items: center;
  gap: 14px;
  min-height: 76px;
  padding: 8px 0;
  text-align: left;
  border-bottom: 1px solid var(--line);
  content-visibility: auto;
  contain-intrinsic-height: 76px;
  transition: opacity 0.15s;
}
.it:active {
  opacity: 0.6;
}
.art {
  width: 58px;
  height: 58px;
  border-radius: 14px;
  overflow: hidden;
  flex: none;
  contain: paint;
}
.tx {
  flex: 1;
  min-width: 0;
  display: grid;
  gap: 3px;
}
.tx b {
  font: 700 18px/1.15 var(--display);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.tx span {
  color: var(--dim);
  font-size: 15px;
  line-height: 1.25;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.end {
  display: grid;
  justify-items: end;
  gap: 5px;
  color: var(--dim);
  font-size: 15px;
  flex: none;
}
.fav {
  color: var(--flame);
}
@media (min-width: 900px) {
  h2 {
    margin-inline: -36px;
    padding-inline: 36px;
  }
}
@media (min-width: 1080px) {
  h2,
  .chips {
    margin-inline: 0;
    padding-inline: 0;
  }
  .chips {
    flex-wrap: wrap;
  }
}
</style>
