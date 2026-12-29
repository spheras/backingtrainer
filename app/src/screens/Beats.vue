<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, triggerRef } from 'vue';
import paper from '../assets/paper.webp';
import { keepGame } from '../core/games';
import { t } from '../core/i18n';
import { back } from '../core/nav';
import { heldWell, LONG } from '../core/rhythm';
import { LIVES, Ribbon, speedOf, starsFor, type Bar } from '../core/ribbon';
import { profile, settings } from '../core/state';
import { dress, teacher } from '../core/teachers';
import Drum from '../ui/Drum.vue';
import Icon from '../ui/Icon.vue';
import Stars from '../ui/Stars.vue';
import Teacher from '../ui/Teacher.vue';
import { pulse, type Tick } from '../ui/pulse';
import RibbonBar from '../ui/ribbon/Bar.vue';
/** The machine of rhythms: a ribbon with music that does not stop, and a drum. What is right and what is not is in core/ribbon.ts. */
type Is = 'ready' | 'count' | 'on' | 'paused' | 'over';
const is = ref<Is>('ready'),
  game = shallowRef(new Ribbon()),
  cur = ref(0),
  n = ref(0),
  news = ref(false),
  drum = ref<InstanceType<typeof Drum>>(),
  band = ref<HTMLElement>(),
  belt = ref<HTMLElement>(),
  wide = ref(360),
  clock = pulse(),
  best = computed(() => profile.value?.games?.beat?.score ?? 0);
let frame = 0,
  held: { bar: Bar; at: number; long: number } | null = null,
  room: ResizeObserver | undefined;
const short = ref(innerHeight < 460),
  high = computed(() => (short.value ? 112 : 156)),
  unit = computed(() => Math.max(104, Math.min(140, wide.value / 7))),
  /** where each note is struck */ mark = computed(() => Math.max(104, wide.value * 0.2)),
  here = computed(() => game.value.bar(cur.value)),
  size = (b: Bar) => (b.of.meter[0] * 4) / b.of.meter[1];
/** Where each bar begins, in quarters */
const starts: number[] = [0];
const start = (k: number) => {
  while (starts.length <= k) {
    const i = starts.length;
    starts.push(starts[i - 1] + size(game.value.bar(i - 1)));
  }
  return starts[k];
};
const seen = computed(() => {
  const g = game.value,
    l: Bar[] = [],
    from = Math.max(0, cur.value - 1);
  for (let k = from; k <= cur.value || start(k) - start(cur.value) < wide.value / unit.value + 1; k++)
    l.push(g.bar(k));
  return l;
});
if (teacher.value) void dress(teacher.value.id);
async function begin(from = 0) {
  halt();
  if (!from) {
    game.value = new Ribbon();
    starts.length = 1;
  } else game.value.restart(from);
  starts.length = Math.min(starts.length, from + 1);
  const g = game.value,
    first = g.bar(from),
    beats = size(first) / first.of.beat,
    /** a bar of ticks, and two if they are short */ count = beats < 3 ? beats * 2 : beats;
  cur.value = from;
  n.value = 0;
  held = null;
  is.value = 'count';
  let to = from,
    beat = -count;
  const ok = await clock.start((): Tick => {
    const b = g.bar(to),
      l = size(b) / b.of.beat,
      tick: Tick = { at: b.from + beat * b.beat, how: beat % l === 0 ? 'first' : 'beat' };
    if (++beat === l) {
      to++;
      beat = 0;
    }
    return tick;
  });
  if (!ok) return;
  /* for the automatic checks */ (window as unknown as { __ribbon: object }).__ribbon = {
    game: g,
    now: () => clock.now(),
  };
  const follow = () => {
    frame = requestAnimationFrame(follow);
    clock.tune();
    const at = clock.now();
    if (is.value === 'count') {
      const k = Math.floor((at - first.from) / first.beat + count + 1e-3);
      n.value = Math.max(0, (k % beats) + 1);
      if (at > first.from - 0.3) is.value = 'on';
    }
    const now = Math.max(from, g.now(Math.max(0, at)));
    if (now !== cur.value) cur.value = now;
    roll(at);
    const { missed, over } = g.pass(at);
    if (missed) drum.value?.missed();
    if (missed || over.length) triggerRef(game);
    if (g.lives <= 0) void finish();
  };
  frame = requestAnimationFrame(follow);
}
/** The ribbon, with that moment under the mark */
function roll(at: number) {
  const b = game.value.bar(cur.value),
    q = start(cur.value) + (at - b.from) / b.quarter;
  if (belt.value)
    belt.value.style.transform = `translate3d(${(mark.value - q * unit.value).toFixed(2)}px,0,0)`;
}
function halt() {
  clock.halt();
  cancelAnimationFrame(frame);
}
function pause() {
  if (is.value !== 'on' && is.value !== 'count') return;
  halt();
  is.value = 'paused';
}
async function finish() {
  halt();
  const { done, best: streak } = game.value;
  is.value = 'over';
  news.value = done > best.value;
  await keepGame('beat', { score: done, hit: 1, streak, stars: starsFor(done), at: Date.now() });
}
function press(stamp: number) {
  if (is.value === 'ready') return void begin();
  if (is.value !== 'on') return;
  const at = clock.now(stamp),
    r = game.value.down(at);
  held = r && { bar: r.bar, at, long: r.long };
  drum.value?.hit(r, game.value.streak);
  triggerRef(game);
}
/** Only for whoever wants the length to count */
function lift(stamp: number) {
  const h = held;
  held = null;
  if (!h || !settings.lengths || h.long < LONG) return;
  const stayed = clock.now(stamp) - h.at,
    well = heldWell(h.long, stayed);
  if (!well && !h.bar.won) h.bar.extra++;
  drum.value?.freed({ well, short: stayed < h.long });
}
const ending = computed(() => {
  const { done } = game.value;
  return done === 1
    ? news.value
      ? t('One bar! It is your best time.')
      : t('One bar. Your best time was {0}.', best.value)
    : news.value
      ? t('{0} bars! It is your best time.', done)
      : t('{0} bars. Your best time was {1}.', done, best.value);
});
const hidden = () => document.hidden && pause();
onMounted(() => {
  room = new ResizeObserver(() => {
    if (!band.value?.clientWidth) return;
    wide.value = band.value.clientWidth;
    short.value = innerHeight < 460;
    if (is.value === 'ready') roll(0);
  });
  room.observe(band.value!);
  document.addEventListener('visibilitychange', hidden);
});
onBeforeUnmount(() => {
  halt();
  room?.disconnect();
  document.removeEventListener('visibilitychange', hidden);
});
</script>
<template>
  <div class="screen">
    <div class="mid be">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ t('The machine of rhythms') }}</h1>
        <span class="num cn">{{ game.done }}</span>
        <button
          v-if="is === 'on' || is === 'count'"
          class="btn round soft"
          :aria-label="t('Pause')"
          @click="pause"
        >
          <Icon name="pause" />
        </button>
      </header>
      <p class="hl" role="img" :aria-label="t('{0} lives', Math.max(0, game.lives))">
        <Icon
          v-for="k in LIVES"
          :key="k"
          name="heart"
          :fill="k <= game.lives"
          :class="{ gone: k > game.lives }"
        />
        <span class="grow" />
        <span class="dim"
          >{{ t('Level {0}', here.level) }} · {{ here.of.beat === 1.5 ? '♩.' : '♩' }} =
          {{ speedOf(here.level) }}</span
        >
      </p>
      <div
        v-show="is !== 'over'"
        ref="band"
        class="band"
        :style="{ height: `${high}px`, backgroundImage: `url(${paper})` }"
      >
        <div ref="belt" class="belt">
          <div
            v-for="b in seen"
            :key="b.n"
            class="one"
            :class="b.won"
            :style="{ left: `${start(b.n) * unit}px`, width: `${size(b) * unit}px` }"
          >
            <span v-if="b.back" class="fl"><Icon name="undo" :size="14" />{{ t('Again') }}</span>
            <span v-else-if="b.n && b.level !== game.bar(b.n - 1).level" class="fl lv">{{
              `${t('Level {0}', b.level)} · ${b.of.meter.join('/')}`
            }}</span>
            <RibbonBar :of="b.of" :unit="unit" :high="high" :how="b.notes.map((x) => x.how)" />
          </div>
        </div>
        <b class="mt num" aria-hidden="true"
          ><span>{{ here.of.meter[0] }}</span
          ><span>{{ here.of.meter[1] }}</span></b
        >
        <i class="nd" :style="{ left: `${mark}px` }" />
      </div>
      <template v-if="is === 'over'">
        <Stars :n="starsFor(game.done)" :size="44" pop class="st" />
        <Teacher v-if="teacher" :text="ending" :size="128" :pose="news ? 'clap' : 'mind'" stage />
        <p v-else class="lead">{{ ending }}</p>
        <button class="btn main big" @click="begin()"><Icon name="play" />{{ t('Again') }}</button>
      </template>
      <button v-else-if="is === 'paused'" class="btn main big" @click="begin(cur)">
        <Icon name="play" />{{ t('Go on') }}
      </button>
      <template v-else>
        <Drum :is="is" ref="drum" class="dr" :n="n" @press="press" @lift="lift" />
        <p v-if="is === 'ready'" class="dim ct">
          {{
            t(
              'The ribbon does not stop. Strike the drum when each note gets to the mark, and look at what is coming.',
            )
          }}
        </p>
      </template>
    </div>
  </div>
</template>
<style scoped>
.be {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
  align-content: start;
}
header,
.hl {
  display: flex;
  align-items: center;
  gap: 14px;
}
.hl {
  gap: 6px;
  color: var(--flame);
}
.gone {
  opacity: 0.3;
}
h1 {
  flex: 1;
  font-size: clamp(22px, 4.5vw, 36px);
}
.cn {
  font: 800 34px/1 var(--display);
  color: var(--gold);
}
.band {
  position: relative;
  overflow: hidden;
  border-radius: 16px;
  background: #f6eeda;
  background-size: 420px;
  color: #17130f;
  box-shadow:
    inset 26px 0 22px -18px #5a3d1a66,
    inset -26px 0 22px -18px #5a3d1a66;
}
.belt {
  position: absolute;
  inset: 0;
  will-change: transform;
}
.one {
  position: absolute;
  top: 0;
  height: 100%;
}
.one::before {
  content: '';
  position: absolute;
  inset: 34px 14px 14px -10px;
  border-radius: 14px;
  opacity: 0;
  transition: opacity 0.3s;
}
.one.all::before {
  opacity: 0.3;
  background: #ffb02e;
}
.one.nearly::before {
  opacity: 0.22;
  background: #35c3a4;
}
.one.no::before {
  opacity: 0.22;
  background: #e0563f;
}
.one :deep(svg.bar) {
  position: relative;
}
.fl {
  position: absolute;
  z-index: 1;
  left: -8px;
  top: 8px;
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 2px 10px;
  border-radius: 10px;
  background: #8f1d1d;
  color: #fff6e2;
  font: 700 14px/1.4 var(--display);
  white-space: nowrap;
}
.fl.lv {
  background: #24504a;
}
/* The time of the bar that is going by */
.mt {
  position: absolute;
  inset: 0 auto 0 0;
  display: grid;
  align-content: center;
  justify-items: center;
  width: 62px;
  padding-right: 10px;
  background: linear-gradient(90deg, #f6eeda 70%, #f6eeda00);
  font:
    800 40px/0.86 Georgia,
    serif;
}
.nd {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 4px;
  margin-left: -2px;
  background: #e08700;
  opacity: 0.75;
}
.nd::before {
  content: '';
  position: absolute;
  left: 50%;
  top: calc(50% + 9px);
  box-sizing: border-box;
  width: 40px;
  height: 40px;
  margin: -20px;
  border: 4px solid #e08700;
  border-radius: 50%;
}
.be .dr {
  height: clamp(190px, 44vh, 420px);
}
.lead {
  font-size: 22px;
  font-weight: 700;
  text-align: center;
}
.ct {
  text-align: center;
}
.st {
  justify-self: center;
}
@media (max-height: 460px) {
  .be {
    gap: 4px;
  }
  h1 {
    font-size: 22px;
  }
  .be .dr {
    height: 42vh;
  }
}
</style>
