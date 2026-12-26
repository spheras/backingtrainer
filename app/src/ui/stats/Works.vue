<script setup lang="ts">
import { computed, ref } from 'vue';
import { t } from '../../core/i18n';
import type { PieceCard, Session } from '../../core/types';
import { hardest, LEVELS } from '../../core/practice';
import { isDrill } from '../../core/drills';
import { cardOf, datedDay, hm, past } from '../../core/coach';
import { dayNo } from '../../core/tutor';
import { pieces, sessions, states } from '../../core/state';
import { fastest, shares, trail } from '../../core/stats';
import { called, person } from '../../core/people';
import { style } from '../../core/eras';
import { go } from '../../core/nav';
import Icon from '../Icon.vue';
import Trail from '../charts/Trail.vue';
/** What do I play, and what do I know? The exercises have a page of their own (screens/Exercises.vue), and are left out. */
const emit = defineEmits<{ work: [string] }>();
type By = 'composer' | 'style' | 'key' | 'collection' | 'level';
const BY: [By, string][] = [
    ['composer', 'Composer'],
    ['style', 'Style'],
    ['key', 'Key'],
    ['collection', 'Collection'],
    ['level', 'Level'],
  ],
  by = ref<By>('composer'),
  only = ref(''),
  long = ref(false),
  all = ref(false);
const card = (id: string) => (isDrill(id) ? undefined : (cardOf(id) as PieceCard | undefined));
const of: Record<By, (c: PieceCard) => string> = {
  composer: (c) => person(c.composer),
  style: (c) => style(c) || 'My own',
  key: (c) => c.keyName || 'No key',
  collection: (c) => (c.imported ? 'My own' : c.collection),
  level: (c) => String(c.level),
};
const value = (id: string) => {
  const c = card(id);
  return c && of[by.value](c);
};
const names = computed(() => called(sessions.value.flatMap((s) => card(s.piece) ?? [])));
const label = (v: string) =>
  t(by.value === 'composer' ? names.value[v] : by.value === 'level' ? LEVELS[+v] : v);
const share = computed(() => shares(sessions.value, (s) => value(s.piece))),
  /** Never “the rest” for only one */ few = computed(() =>
    long.value || share.value.length <= 6 ? share.value : share.value.slice(0, 5),
  ),
  most = computed(() => share.value[0]?.minutes || 1);
const choose = (b: By) => {
  by.value = b;
  only.value = '';
  long.value = false;
};

const now = dayNo(Date.now());
const STATE = ['All', 'Working', 'Learnt', 'Resting'] as const,
  which = ref<(typeof STATE)[number]>('All');
const stateOf = (id: string): (typeof STATE)[number] | '' => {
  const l = past.value.lives[id];
  return !l
    ? ''
    : (l.until ?? 0) > now
      ? 'Resting'
      : l.now === 'learnt'
        ? 'Learnt'
        : l.now === 'working'
          ? 'Working'
          : '';
};
const about = (id: string) => {
  if (id.includes(':') && !here.value.has(id)) return t('Its library is off or gone');
  const l = past.value.lives[id];
  switch (stateOf(id)) {
    case 'Learnt':
      return t('learnt on {0}', datedDay(dayNo(l.learnt!)));
    case 'Resting':
      return t('resting until {0}', datedDay(l.until!));
    case 'Working':
      return t('working on it');
    default:
      return t(states[id]?.completed ? 'tried' : 'unfinished');
  }
};
const mine = computed(() => {
    const m = new Map<string, Session[]>();
    for (const s of sessions.value) if (card(s.piece)) m.set(s.piece, [...(m.get(s.piece) ?? []), s]);
    return [...m].sort((a, b) => Math.max(...b[1].map((s) => s.at)) - Math.max(...a[1].map((s) => s.at)));
  }),
  list = computed(() =>
    mine.value
      .filter(
        ([id]) =>
          (!only.value || value(id) === only.value) && (which.value === 'All' || stateOf(id) === which.value),
      )
      .map(([id, l]) => ({
        id,
        title: card(id)!.title,
        about: about(id),
        dots: trail(l, id).slice(-12),
        best: fastest(trail(l, id)),
      })),
  );
const here = computed(() => new Set(pieces.value.map((p) => p.id)));
const hard = computed(() =>
  mine.value
    .filter(([id]) => here.value.has(id) && states[id])
    .map(([id]) => ({ id, title: card(id)!.title, at: hardest(states[id].heat, 9999) }))
    .filter((x) => x.at)
    .slice(0, 4),
);
const levels = computed(() =>
  [1, 2, 3, 4, 5]
    .map((n) => {
      const l = pieces.value.filter((p) => p.level === n);
      return { n, all: l.length, done: l.filter((p) => states[p.id]?.completed).length };
    })
    .filter((x) => x.all),
);
</script>
<template>
  <div class="two">
    <div>
      <section class="panel">
        <h2>{{ t('What you play') }}</h2>
        <div class="chips">
          <button
            v-for="[id, name] in BY"
            :key="id"
            class="chip"
            :aria-pressed="by === id"
            @click="choose(id)"
          >
            {{ t(name) }}
          </button>
        </div>
        <ul>
          <li v-for="x in few" :key="x.name">
            <button
              class="sh"
              :class="{ off: only && only !== x.name }"
              :aria-pressed="only === x.name"
              @click="only = only === x.name ? '' : x.name"
            >
              <span class="nm">{{ label(x.name) }}</span><span class="num dim">{{ hm(x.minutes) }}</span
              ><span class="tk"><i :style="{ width: Math.max(1, (x.minutes / most) * 100) + '%' }" /></span>
            </button>
          </li>
        </ul>
        <p v-if="!few.length" class="dim">{{ t('None yet.') }}</p>
        <button v-if="few.length < share.length" class="lnk" @click="long = true">
          {{ t('See all {0}', share.length) }}
        </button>
      </section>
      <section class="panel">
        <h2>{{ t('Finished pieces') }}</h2>
        <div v-for="l in levels" :key="l.n" class="lv">
          <span>{{ t(LEVELS[l.n]) }}</span><span class="tk"
            ><i class="ok" :style="{ width: (l.done / l.all) * 100 + '%' }" /></span
          ><span class="num dim">{{ t('{0} of {1}', l.done, l.all) }}</span>
        </div>
      </section>
      <section v-if="hard.length" class="panel">
        <h2>{{ t('Hard nuts') }}</h2>
        <button
          v-for="x in hard"
          :key="x.id"
          class="it"
          @click="go({ piece: x.id, stand: true, loop: x.at!, suite: false, flowing: false })"
        >
          <span class="grow"
            ><b>{{ x.title }}</b
            ><small>{{ t('Bars {0}–{1}', x.at![0] + 1, x.at![1] + 1) }}</small></span
          ><Icon name="loop" />
        </button>
      </section>
    </div>
    <section class="panel">
      <h2>{{ t('Your works') }}</h2>
      <div class="chips">
        <button v-for="s in STATE" :key="s" class="chip" :aria-pressed="which === s" @click="which = s">
          {{ t(s) }}</button><button
          v-if="only"
          class="chip only"
          :aria-label="t('Remove {0}', label(only))"
          @click="only = ''"
        >
          {{ label(only) }}<Icon name="close" :size="16" />
        </button>
      </div>
      <button v-for="x in all ? list : list.slice(0, 12)" :key="x.id" class="it" @click="emit('work', x.id)">
        <span class="grow"
          ><b>{{ x.title }}</b
          ><small>{{ x.about }}</small></span
        ><span v-if="x.dots.length" class="tl"
          ><Trail
            :dots="x.dots"
            small
            :label="
              t('Its speed: {0}', x.dots.map((d) => Math.round(d.rate * 100) + ' %').join(', '))
            " /></span
        ><span class="num v">{{ x.best ? Math.round(x.best * 100) + ' %' : '' }}</span>
      </button>
      <p v-if="!list.length" class="dim none">{{ t('None yet.') }}</p>
      <button v-if="!all && list.length > 12" class="lnk" @click="all = true">
        {{ t('See all {0} works', list.length) }}
      </button>
      <p v-else-if="list.some((x) => x.dots.length)" class="dim small nt">
        {{ t('Each dot is a day; the dashed line, the original speed. A full dot was clean.') }}
      </p>
    </section>
  </div>
</template>
<style scoped>
section {
  margin-bottom: 12px;
}
h2 {
  font-size: 21px;
  margin-bottom: 12px;
}
.chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}
.chip {
  padding: 0 14px;
  background: var(--card2);
  color: var(--ink);
}
.chip[aria-pressed='true'] {
  background: var(--ink);
  color: var(--bg);
}
.only {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  max-width: 100%;
  overflow: hidden;
  background: none;
  border: 1.5px solid var(--amber);
}
ul {
  list-style: none;
  margin: 0;
  padding: 0;
}
.sh {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 5px 12px;
  align-content: center;
  width: 100%;
  min-height: 52px;
  text-align: left;
  transition: opacity 0.15s;
}
.off {
  opacity: 0.45;
}
.nm {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.sh .tk {
  grid-column: 1 / -1;
}
.tk {
  display: block;
  height: 8px;
  border-radius: 4px;
  background: color-mix(in srgb, var(--ink) 11%, #0000);
  overflow: hidden;
}
.tk i {
  display: block;
  height: 100%;
  border-radius: 4px;
  background: var(--amber);
}
.tk .ok {
  background: var(--teal);
}
.lv {
  display: grid;
  grid-template-columns: 116px 1fr 66px;
  white-space: nowrap;
  font-size: 16px;
  gap: 12px;
  align-items: center;
  min-height: 38px;
}
.lv .num {
  text-align: right;
}
.it {
  display: flex;
  align-items: center;
  gap: 14px;
  width: 100%;
  min-height: 62px;
  padding: 6px 0;
  text-align: left;
}
.it + .it {
  border-top: 1px solid var(--line);
}
.it b {
  display: block;
  font-weight: 600;
  line-height: 1.25;
}
.it small {
  display: block;
  color: var(--dim);
  font-size: 15px;
  line-height: 1.3;
}
.tl {
  flex: none;
  width: clamp(84px, 26%, 150px);
}
.v {
  min-width: 50px;
  text-align: right;
}
.lnk {
  color: var(--amber);
  font-weight: 600;
  min-height: 44px;
}
.none {
  padding: 14px 0;
}
.nt {
  margin-top: 8px;
}
/* In one column, the list goes right after the bars that filter it */
@media (max-width: 899px) {
  .two {
    display: flex;
    flex-direction: column;
  }
  .two > div {
    display: contents;
  }
  .two > div > section:not(:first-child) {
    order: 1;
  }
}
@media (min-width: 900px) {
  .two {
    display: grid;
    gap: 12px;
    grid-template-columns: minmax(0, 2fr) minmax(0, 3fr);
    align-items: start;
  }
}
</style>
