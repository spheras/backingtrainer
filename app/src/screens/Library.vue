<script lang="ts">
import { reactive, ref as keep } from 'vue';
import { nothing } from '../core/filter';
/** Survives going into a piece and coming back */
const text = keep(''),
  choice = reactive(nothing());
let top = 0,
  by: { id: string; y: number } | null = null;
const rows: Record<number, number> = {};
/** Leaves the library ready to show only one collection the next time it is seen */
export function open(kind: string) {
  text.value = '';
  Object.assign(choice, nothing(), { kind: [kind] });
  settings.whole = true;
  top = 0;
  by = null;
}
</script>
<script setup lang="ts">
import { t } from '../core/i18n';
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from 'vue';
import type { PieceCard } from '../core/types';
import { christmas } from '../core/practice';
import { CAROLS } from '../core/tutor';
import { reach, tutoring } from '../core/coach';
import { chosen, FORMS, kindOf, options, pick, voices, type FacetId } from '../core/filter';
import { mmss } from '../core/time';
import {
  kids,
  loadError,
  pieces,
  profile,
  refreshPieces,
  settings,
  standing,
  stateOf,
  states,
  works,
} from '../core/state';
import { go, tab } from '../core/nav';
import { foreign, possible } from '../core/instruments';
import { teacherId } from '../core/teachers';
import Catalogue from '../ui/Catalogue.vue';
import Cover from '../ui/Cover.vue';
import KidCover from '../ui/KidCover.vue';
import Filters from '../ui/Filters.vue';
import GameCards from '../ui/GameCards.vue';
import Icon from '../ui/Icon.vue';
import Install from '../ui/Install.vue';
import Level from '../ui/Level.vue';
import Others from '../ui/Others.vue';
import Sheet from '../ui/Sheet.vue';
import Shelves from '../ui/Shelves.vue';
import Stars from '../ui/Stars.vue';
import Theirs from '../ui/Theirs.vue';
import Exercises from './Exercises.vue';
import ForWhom from '../ui/ForWhom.vue';
import Friends from '../ui/Friends.vue';
defineProps<{ opened: string | null }>();
const el = ref<HTMLElement>(),
  hs = () => [...el.value!.querySelectorAll('.hs')];
/** Rows out of sight have no height yet, so the place in the list is kept by the row that was there, and not by a distance */
function settle(times = 3) {
  const s = el.value,
    r = by && s?.querySelector(`[data-id="${CSS.escape(by.id)}"]`);
  if (!s || !r) return;
  s.scrollTop += r.getBoundingClientRect().top - by!.y;
  if (times) requestAnimationFrame(() => settle(times - 1));
}
/** On coming back to a place down the list, all of it has to be there */
const returning = ref(!!top);
onMounted(() => {
  void nextTick(() => (returning.value = false));
  el.value!.scrollTop = top;
  settle();
  hs().forEach((r, i) => {
    r.scrollLeft = rows[i] ?? 0;
  });
});
onBeforeUnmount(() => {
  top = el.value!.scrollTop;
  const r = [...el.value!.querySelectorAll<HTMLElement>('.it')].find(
    (x) => x.getBoundingClientRect().top > 60,
  );
  by = r && top ? { id: r.dataset.id!, y: r.getBoundingClientRect().top } : null;
  hs().forEach((r, i) => {
    rows[i] = r.scrollLeft;
  });
});
const flat = (s: string) =>
  s
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase();
const suited = computed(() => works.value.filter((p) => !kids.value || p.kids || p.imported)),
  /** Each instrument has its own works, and those of the others that were chosen. What cannot be played is never shown, but for what one has brought or has played already */
  apt = computed(() =>
    suited.value.filter((p) => {
      const x = foreign(p)?.instrument.id;
      if (p.imported || standing.value[p.id]?.last || standing.value[p.id]?.fav) return true;
      return x ? settings.beyond.includes(x) && possible(p) : p.library === teacherId.value || possible(p);
    }),
  ),
  /** Looked for by its name, it is always found */
  all = computed(() => (text.value.trim() ? suited.value : apt.value));
/** “Contrapunto canon”, so that they are also found by typing it */
const sorts = (p: PieceCard) => {
  const l = voices(p);
  return l.length ? [t('Counterpoint'), ...l.map((x) => t(FORMS[x] ?? x))].join(' ') : '';
};
const looked = computed(() => {
  const q = flat(text.value.trim()).split(/\s+/).filter(Boolean);
  return q.length
    ? all.value.filter((p) => {
        const w = flat(
          `${p.title} ${p.subtitle} ${p.composer} ${t(p.composer)} ${t(p.collection)} ${sorts(p)} ${p.from ?? ''} ${p.en ?? ''} ${p.moves?.map((m) => m.subtitle).join(' ') ?? ''}`,
        );
        return q.every((x) => w.includes(x));
      })
    : all.value;
});
const found = computed(() => pick(looked.value, choice, standing.value)),
  opts = computed(() => options(looked.value, choice, standing.value)),
  marks = computed(() => chosen(choice, all.value)),
  panel = ref(false);
/** The whole catalogue is on view: because it was asked for, or because something is being looked for */
const whole = computed(() => settings.whole || !!text.value.trim() || !!marks.value.length);
function clear() {
  text.value = '';
  Object.assign(choice, nothing());
}
function toggle(id: FacetId, v: string) {
  choice[id] = choice[id].includes(v) ? choice[id].filter((x) => x !== v) : [...choice[id], v];
  void nextTick(() => {
    if (el.value) el.value.scrollTop = Math.min(el.value.scrollTop, 60);
  });
}
function only(id: FacetId, v: string) {
  clear();
  choice[id] = [v];
  settings.whole = true;
  void nextTick(() => {
    if (el.value) el.value.scrollTop = 0;
  });
}
const last = computed(() => {
  const s = Object.values(states)
    .filter((x) => x.last)
    .sort((a, b) => b.last - a.last)
    .map((x) => pieces.value.find((p) => p.id === x.piece))
    .find(Boolean);
  return s ?? null;
});
/** The first page opens with what was played last */
const hero = computed(() => last.value ?? pieces.value.find((p) => p.id === reach.value[0]?.piece) ?? null);
/** The favourites, the last ones played first */
const loved = computed(() =>
  all.value
    .filter((p) => standing.value[p.id]?.fav)
    .sort((a, b) => (standing.value[b.id]?.last ?? 0) - (standing.value[a.id]?.last ?? 0)),
);
const loving = computed(() => choice.mark.includes('fav'));
const season = christmas();
const ideas = computed(() =>
  reach.value
    .filter((x) => x.piece !== hero.value?.id)
    .slice(0, 8)
    .map((x) => pieces.value.find((p) => p.id === x.piece)!),
);
const groups = computed(() => {
  const m = new Map<string, PieceCard[]>();
  if (season && all.value.some((p) => kindOf(p) === CAROLS)) m.set(CAROLS, []);
  for (const p of all.value) {
    const k = kindOf(p);
    m.set(k, [...(m.get(k) ?? []), p]);
  }
  return [...m];
});
/** Covers in each row of the first page: the rest are one touch away */
const SOME = 10;
const openPiece = (p: PieceCard) => go({ piece: p.id });
const hi = computed(() => {
  const h = new Date().getHours();
  return h < 6
    ? t('Good evening')
    : h < 13
      ? t('Good morning')
      : h < 21
        ? t('Good afternoon')
        : t('Good evening');
});
const cover = (p: PieceCard, o: string | null) => (o === p.id ? { viewTransitionName: 'cover' } : undefined);
</script>
<template>
  <div ref="el" class="screen">
    <div class="wide">
      <header class="row head">
        <h1 class="grow">
          {{ kids ? t('Hello') : hi }}<template v-if="profile">, {{ profile.name }}</template
          >{{ kids ? '!' : '' }}
        </h1>
        <button
          v-if="profile"
          class="who"
          :style="{ background: profile.color }"
          :aria-label="t('{0}’s profile', profile.name)"
          @click="tab('settings')"
        >
          {{ profile.name[0]?.toUpperCase() }}
        </button>
      </header>
      <div v-if="loadError" class="panel err">
        <p>{{ t(loadError) }}</p>
        <button class="btn" @click="refreshPieces()">{{ t('Try again') }}</button>
      </div>

      <template v-if="kids"
        ><Friends v-if="tutoring" @open="openPiece" />
        <section class="gms">
          <h2 class="hd">
            <span>{{ t('Games') }}</span><button @click="go({ games: true })">
              {{ t('All of them') }}<Icon name="next" :size="18" />
            </button>
          </h2>
          <GameCards />
        </section>
        <div class="grid big">
          <button
            v-for="(p, i) in all"
            :key="p.id"
            class="k press"
            :style="{ '--d': Math.min(i, 10) * 40 + 'ms' }"
            @click="openPiece(p)"
          >
            <span class="art" :style="cover(p, opened)"><KidCover :card="p" /></span><b>{{ p.title }}</b
            ><Stars :n="stateOf(p.id).stars" :size="28" />
          </button></div
      ></template>
      <template v-else-if="settings.drills"
        ><Shelves
          :whole="whole"
          :n="all.length"
          @show="
            $event || clear();
            settings.whole = $event;
          " /><Exercises :opened="opened"
      /></template>
      <template v-else>
        <Shelves
          :whole="whole"
          :n="all.length"
          @show="
            $event || clear();
            settings.whole = $event;
          "
        />
        <ForWhom />
        <Others :pieces="suited" />
        <Install v-if="!whole" />
        <button v-if="hero && !whole" class="hero press" @click="openPiece(hero)">
          <Cover :card="hero" wide /><span class="ov"
            ><small>{{ last ? t('Pick up where you left off') : t('To begin with') }}</small
            ><strong>{{ hero.title }}</strong
            ><span class="row"
              >{{ t(hero.composer) }}<Level :n="hero.level" /><span v-if="last" class="num"
                >{{ Math.round(stateOf(hero.id).rate * 100) }} %</span
              ></span
            ></span
          >
        </button>
        <div class="find">
          <label class="s"
            ><Icon name="search" :size="20" /><input
              v-model="text"
              type="search"
              :placeholder="t('Title or composer')"
              :aria-label="t('Search')"
          /></label>
          <button
            class="btn round fb"
            :class="{ on: marks.length, side: whole }"
            :aria-label="marks.length ? t('Filters, {0} in use', marks.length) : t('Filters')"
            @click="panel = true"
          >
            <Icon name="filter" /><b v-if="marks.length" class="num">{{ marks.length }}</b></button
          ><button
            class="btn round love"
            :aria-pressed="loving"
            :aria-label="t('Your favourites')"
            :title="t('Your favourites')"
            @click="loving ? toggle('mark', 'fav') : only('mark', 'fav')"
          >
            <Icon name="heart" :fill="loving" /></button
          ><button class="btn round" :aria-label="t('Add my own')" @click="go({ importing: true })">
            <Icon name="plus" />
          </button>
        </div>
        <div v-if="whole" class="cat">
          <aside><Filters :options="opts" @toggle="toggle" /></aside>
          <div>
            <Catalogue
              :ready="returning"
              :pieces="found"
              :options="opts"
              :opened="opened"
              @open="openPiece"
              @toggle="toggle"
            >
              <div v-if="marks.length" class="marks">
                <button
                  v-for="m in marks"
                  :key="m.id + m.value"
                  class="chip"
                  :aria-label="t('Remove {0}', t(m.label))"
                  @click="toggle(m.id, m.value)"
                >
                  {{ t(m.label) }}<Icon name="close" :size="15" /></button
                ><button class="lnk" @click="clear()">{{ t('Clear all') }}</button>
              </div>
              <p v-if="!found.length" class="none">
                {{
                  loving && !loved.length
                    ? t('You have no favourites yet: touch the heart at the top of the page of a work.')
                    : t('Nothing here with those filters.')
                }}
                <button class="lnk" @click="clear()">{{ t('Show everything') }}</button>
              </p>
            </Catalogue>
          </div>
        </div>
        <template v-else>
          <section v-if="loved.length" class="loved">
            <h2 class="hd">
              <span>{{ t('Your favourites') }}</span><button
                v-if="loved.length > SOME"
                @click="only('mark', 'fav')"
              >
                {{ t('See all') }} <span class="num">{{ loved.length }}</span><Icon name="next" :size="18" />
              </button>
            </h2>
            <div class="hs">
              <button v-for="p in loved.slice(0, SOME)" :key="p.id" class="c press" @click="openPiece(p)">
                <span class="art"><Cover :card="p" now /><Theirs :card="p" /></span><b>{{ p.title }}</b
                ><span class="m"><Level :n="p.level" />{{ t(p.composer) }}</span>
              </button>
            </div>
          </section>
          <section>
            <h2 class="hd">
              <span>{{ t('Games') }}</span><button @click="go({ games: true })">
                {{ t('All of them') }}<Icon name="next" :size="18" />
              </button>
            </h2>
            <GameCards class="gcs" />
          </section>
          <section v-if="ideas.length">
            <h2>{{ t('Picked for you') }}</h2>
            <div class="hs">
              <button v-for="(p, i) in ideas" :key="p.id" class="c press" @click="openPiece(p)">
                <span class="art"><Cover :card="p" :now="i < 6" /><Theirs :card="p" /></span
                ><b>{{ p.title }}</b
                ><span class="m"><Level :n="p.level" />{{ mmss(p.duration) }}</span>
              </button>
            </div>
          </section>
          <section v-for="[name, list] in groups" :key="name">
            <h2 class="hd">
              <span>{{ t(name) }}</span><button v-if="list.length > SOME" @click="only('kind', name)">
                {{ t('See all') }} <span class="num">{{ list.length }}</span><Icon name="next" :size="18" />
              </button>
            </h2>
            <div class="hs">
              <button v-for="p in list.slice(0, SOME)" :key="p.id" class="c press" @click="openPiece(p)">
                <span class="art" :style="cover(p, opened)"
                  ><Cover :card="p" :now="p.id === opened" /><Theirs :card="p" /></span
                ><b>{{ p.title }}</b
                ><span class="m"><Level :n="p.level" />{{ t(p.composer) }}</span>
              </button>
            </div>
          </section>
        </template>
        <Sheet v-if="panel" :title="t('Filters')" @close="panel = false"
          ><Filters :options="opts" level @toggle="toggle" />
          <div class="foot">
            <button class="btn soft" :disabled="!marks.length" @click="clear()">
              {{ t('Clear all') }}</button><button class="btn main" @click="panel = false">
              {{ found.length === 1 ? t('Show the piece') : t('Show {0} pieces', found.length) }}
            </button>
          </div></Sheet
        >
      </template>
    </div>
  </div>
</template>
<style scoped>
.head {
  margin-bottom: 20px;
}
h1 {
  font-size: clamp(28px, 5vw, 40px);
}
.who {
  display: grid;
  place-items: center;
  width: 50px;
  height: 50px;
  border-radius: 50%;
  color: #1b0d08;
  font: 800 22px var(--display);
  flex: none;
}
.hero {
  position: relative;
  display: block;
  width: 100%;
  height: clamp(190px, 34vh, 300px);
  border-radius: 28px;
  overflow: hidden;
  text-align: left;
  margin-bottom: 20px;
}
.ov {
  position: absolute;
  inset: auto 0 0;
  padding: 70px 22px 18px;
  background: linear-gradient(#07161c00, #07161cd9);
  color: var(--snow);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ov small {
  font-size: 16px;
  color: var(--amber);
  font-weight: 600;
}
.ov strong {
  font: 800 clamp(26px, 5vw, 40px)/1.05 var(--display);
}
.find {
  display: flex;
  gap: 10px;
  margin-bottom: 12px;
}
.s {
  position: relative;
  flex: 1;
  min-width: 0;
}
.s svg {
  position: absolute;
  left: 16px;
  top: 15px;
  color: var(--dim);
}
.s input {
  padding-left: 46px;
  border-radius: 25px;
}
.fb {
  position: relative;
}
.fb.on {
  background: var(--ink);
  color: var(--bg);
}
.fb b {
  position: absolute;
  top: -4px;
  right: -4px;
  min-width: 22px;
  height: 22px;
  border-radius: 11px;
  background: var(--coral);
  color: var(--on);
  font: 700 14px/22px var(--display);
  text-align: center;
}
.marks {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: 12px;
}
.marks .chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  background: var(--ink);
  color: var(--bg);
}
.marks .lnk {
  padding: 0 8px;
}
.foot {
  position: sticky;
  bottom: calc(-24px - var(--sb));
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 10px;
  margin: 20px -22px calc(-24px - var(--sb));
  padding: 14px 22px calc(18px + var(--sb));
  background: linear-gradient(#0000, var(--bg2) 22%);
}
.hd {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.hd button {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 44px;
  margin-block: -8px;
  font: 600 16px var(--body);
  color: var(--gold);
  white-space: nowrap;
}
.love {
  color: var(--coral);
}
aside {
  display: none;
}
section {
  margin-top: 26px;
}
h2 {
  font-size: 24px;
  margin-bottom: 8px;
}
.c {
  align-self: flex-start;
  width: 156px;
  text-align: left;
  display: block;
}
.art .theirs {
  position: absolute;
  top: 8px;
  right: 8px;
}
.art {
  position: relative;
  display: block;
  aspect-ratio: 1;
  border-radius: var(--r);
  overflow: hidden;
  margin-bottom: 9px;
  contain: paint;
}
.c b,
.k b {
  display: block;
  font: 700 17px/1.15 var(--display);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.m {
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--dim);
  font-size: 15px;
  margin-top: 4px;
  white-space: nowrap;
  overflow: hidden;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(148px, 1fr));
  gap: 22px 16px;
  margin-top: 18px;
}
.grid .c {
  width: auto;
}
.grid.big {
  grid-template-columns: repeat(auto-fill, minmax(min(210px, 44%), 1fr));
  gap: 26px 20px;
}
.k {
  text-align: center;
  animation: in 0.5s var(--ease) both;
  animation-delay: var(--d);
}
.k .art {
  border: 7px solid #fff;
  border-radius: 36px;
  box-shadow: 0 8px 0 #17324d24;
}
.kids .grid.big {
  padding-bottom: 12vh;
}
.kids h1 {
  text-shadow: 0 2px 0 #fff;
}
.k b {
  font-size: 21px;
  margin: 14px 0 6px;
}
@keyframes in {
  from {
    transform: translateY(30px) scale(0.94);
    opacity: 0;
  }
}
.none {
  padding: 40px 0;
  text-align: center;
  color: var(--dim);
}
.lnk {
  color: var(--gold);
  font-weight: 600;
  min-height: 44px;
  text-decoration: underline;
}
.err {
  margin-bottom: 18px;
  display: grid;
  gap: 12px;
  justify-items: start;
}
@media (min-width: 900px) {
  .c {
    width: 186px;
  }
}
@media (min-width: 1080px) {
  .cat {
    display: grid;
    grid-template-columns: 290px minmax(0, 1fr);
    gap: 44px;
    align-items: start;
  }
  .cat > aside {
    display: block;
    position: sticky;
    top: 0;
    max-height: calc(var(--tall) - 24px);
    overflow: auto;
    scrollbar-width: none;
    overscroll-behavior: contain;
    padding: 18px 0 24px;
  }
  .fb.side {
    display: none;
  }
}
.gms {
  margin: 0 0 22px;
}
</style>
