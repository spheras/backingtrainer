<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef, triggerRef } from 'vue';
import { keepGame } from '../core/games';
import { t } from '../core/i18n';
import { back } from '../core/nav';
import { FIGURES, LIVES, levelOf, PACES, Slices, speedOf, starsFor, TIMES, type Pace } from '../core/slices';
import { profile, settings } from '../core/state';
import Icon from '../ui/Icon.vue';
import Stars from '../ui/Stars.vue';
import Toggle from '../ui/Toggle.vue';
import Figure from '../ui/slices/Figure.vue';
import Pie from '../ui/slices/Pie.vue';
import { strokes } from '../ui/drums';
import { pulse, type Tick } from '../ui/pulse';
import { Sparks } from '../ui/sparks';
/** Circles of rhythm: they come down in a queue, and each one is struck for four beats, with the metronome. The rules are in core/slices.ts. */
type Is = 'ready' | 'count' | 'on' | 'paused' | 'over';
const is = ref<Is>('ready'),
  pace = ref<Pace>('calm'),
  game = shallowRef<Slices>(),
  /** the circle that is in its place, and which of its four times it is */ cur = ref(0),
  time = ref(0),
  n = ref(0),
  word = ref<{ text: string; how: string; k: number }>(),
  gone = ref<{ k: number; text: string; how: string }>(),
  news = ref(false),
  struck = ref(0),
  stage = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  needle = ref<HTMLElement>(),
  size = ref({ w: 360, h: 560 });
const still = matchMedia('(prefers-reduced-motion: reduce)').matches,
  COUNT = 4;
let sparks: Sparks | null = null,
  frame = 0,
  k = 0;
const sound = strokes(),
  clock = pulse(),
  best = computed(() => profile.value?.games?.slices),
  level = computed(() => levelOf(cur.value)),
  PACE: [Pace, string][] = [
    ['calm', 'Nice and slow'],
    ['steady', 'At a walk'],
    ['brisk', 'Quickly'],
  ];

/** From that circle on, after a bar of ticks */
async function begin(from = 0) {
  halt();
  if (!from) game.value = new Slices(pace.value);
  const g = game.value!;
  if (from) g.again(from, 0);
  cur.value = from;
  time.value = n.value = 0;
  word.value = gone.value = undefined;
  is.value = 'count';
  let to = from,
    beat = -COUNT;
  const ok = await clock.start((): Tick => {
    const x = g.disc(to),
      tick: Tick = {
        at: x.from + beat * x.beat,
        how: beat === 0 || beat === -COUNT ? 'first' : beat === TIMES - 1 ? 'last' : 'beat',
      };
    if (++beat === TIMES) {
      to++;
      beat = 0;
    }
    return tick;
  });
  if (!ok) return;
  frame = requestAnimationFrame(follow);
  /* for the automatic checks */ (window as unknown as { __slices: object }).__slices = {
    game: g,
    now: () => clock.now(),
  };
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
function follow() {
  frame = requestAnimationFrame(follow);
  clock.tune();
  const g = game.value!,
    at = clock.now(),
    first = g.disc(cur.value);
  if (is.value === 'count') {
    const b = Math.floor((at - first.from) / first.beat + COUNT) + 1;
    n.value = Math.max(0, Math.min(COUNT, b));
    if (at > first.from - 0.3) is.value = 'on';
    return;
  }
  // The next one leaves a little before, and gets to its place with the beat
  const next = g.disc(cur.value + 1);
  if (at >= next.from - 0.14) {
    cur.value++;
    word.value = undefined;
  }
  const d = g.disc(cur.value),
    into = Math.max(0, at - d.from) / d.beat;
  time.value = Math.min(TIMES - 1, Math.floor(into));
  if (needle.value) needle.value.style.transform = `rotate(${(into % 1) * 360}deg)`;
  const done = g.pass(at);
  for (const x of done) {
    gone.value = {
      k: ++k,
      text: x.won === 'no' ? t('A life') : `+${x.points}`,
      how: x.won,
    };
    if (x.won === 'all') spark('#ffc247', 26);
  }
  triggerRef(game);
  if (!g.lives) void finish();
}
async function finish() {
  halt();
  const g = game.value!,
    all = g.discs.filter((d) => d.over).length;
  is.value = 'over';
  news.value = g.score > (best.value?.score ?? 0);
  await keepGame('slices', {
    score: g.score,
    hit: all ? g.right / all : 0,
    streak: g.best,
    stars: starsFor(levelOf(all)),
    at: Date.now(),
    level: levelOf(all),
  });
}

/* ── The finger ── */
function spark(colour: string, many: number, x?: number, y?: number) {
  sparks ??= new Sparks(canvas.value!, still);
  const p = place(0);
  sparks.burst(x ?? p.x, y ?? p.y, colour, many);
}
function strike(at: number, x?: number, y?: number) {
  if (is.value !== 'on') return;
  sound.hit();
  struck.value++;
  if (settings.buzz) navigator.vibrate?.(8);
  const r = game.value!.down(clock.now(at));
  if (!r) word.value = { text: t('There was none here'), how: 'no', k: ++k };
  else {
    const how = r.note.how;
    word.value = {
      text: how === 'exact' ? t('Spot on!') : t(r.off < 0 ? 'A little early' : 'A little late'),
      how,
      k: ++k,
    };
    spark(how === 'exact' ? '#ffc247' : '#5fe0c0', how === 'exact' ? 12 : 4, x, y);
  }
  triggerRef(game);
}
function press(e: PointerEvent) {
  const b = stage.value!.getBoundingClientRect();
  strike(e.timeStamp, e.clientX - b.left, e.clientY - b.top);
}
function key(e: KeyboardEvent) {
  if (e.code !== 'Space' || is.value === 'ready' || is.value === 'over') return;
  if (is.value === 'paused') return;
  e.preventDefault();
  if (!e.repeat) strike(e.timeStamp);
}

/* ── Where each thing is: the queue comes from above, or from the right where there is no height ── */
const flat = computed(() => size.value.h < 430 && size.value.w > size.value.h * 1.25),
  big = computed(() =>
    flat.value
      ? Math.min(size.value.h * 0.62, size.value.w * 0.3)
      : Math.min(size.value.w * 0.64, size.value.h * 0.46, 360),
  ),
  SMALL = [1, 0.5, 0.42, 0.36, 0.32, 0.3];
function place(slot: number): { x: number; y: number; k: number } {
  const D = big.value,
    s = Math.max(0, Math.min(slot, SMALL.length - 1)),
    { w, h } = size.value;
  let far = 0;
  for (let i = 1; i <= s; i++) far += (SMALL[i - 1] + SMALL[i]) * D * 0.5 + D * 0.055;
  if (flat.value) return { x: Math.max(D / 2 + 8, w * 0.24) + far, y: D / 2 + 6, k: SMALL[s] };
  const x = Math.min(w - D / 2 - 6, w / 2 + D * 0.3);
  return { x, y: h - D / 2 - 30 - far, k: SMALL[s] };
}
const queue = computed(() => {
  const g = game.value;
  if (!g) return [];
  const l = [];
  for (let i = Math.max(0, cur.value - 1); i <= cur.value + 4; i++) {
    const slot = i - cur.value,
      p = place(slot),
      D = big.value * p.k,
      d = g.disc(i);
    l.push({
      d,
      slot,
      how: slot ? undefined : d.notes.filter((x) => x.time === time.value).map((x) => x.how),
      disc: {
        width: `${big.value}px`,
        height: `${big.value}px`,
        transform:
          slot < 0
            ? flat.value
              ? `translate(${p.x - big.value * 1.7}px, ${p.y - big.value / 2}px) scale(.7)`
              : `translate(${p.x - big.value / 2}px, ${size.value.h + 20}px) scale(.8)`
            : `translate(${p.x - big.value / 2}px, ${p.y - big.value / 2}px) scale(${p.k})`,
        opacity: slot < 0 ? 0 : 1,
      },
      card: {
        width: `${big.value * 0.62}px`,
        height: `${big.value * 0.36}px`,
        transform: flat.value
          ? `translate(${p.x - big.value * 0.31}px, ${big.value + 40 - (1 - p.k) * big.value * 0.18}px) scale(${slot ? p.k * 1.25 : 1})`
          : `translate(${p.x - D / 2 - 12 - big.value * 0.31 * (1 + (slot ? p.k * 1.25 : cardIn.value))}px, ${p.y - big.value * 0.18}px) scale(${slot ? p.k * 1.25 : cardIn.value})`,
        opacity: slot < 0 ? 0 : 1,
      },
    });
  }
  return l;
});
/** On a phone the card of the large circle has only what is left at its side */
const cardIn = computed(() => {
  const p = place(0);
  return Math.min(1, (p.x - big.value / 2 - 18) / (big.value * 0.62));
});
const here = computed(() => game.value?.disc(cur.value)),
  ring = computed(() => {
    const p = place(0);
    return { left: `${p.x}px`, top: `${p.y + big.value / 2 + 8}px` };
  }),
  middle = computed(() => {
    const p = place(0);
    return { left: `${p.x}px`, top: `${p.y}px`, width: `${big.value}px`, height: `${big.value}px` };
  });

let room: ResizeObserver | undefined;
const hidden = () => document.hidden && pause();
onMounted(() => {
  room = new ResizeObserver(() => {
    const b = stage.value;
    if (b?.clientWidth) size.value = { w: b.clientWidth, h: b.clientHeight };
  });
  room.observe(stage.value!);
  window.addEventListener('keydown', key);
  document.addEventListener('visibilitychange', hidden);
});
onBeforeUnmount(() => {
  halt();
  sound.leave();
  room?.disconnect();
  sparks?.end();
  window.removeEventListener('keydown', key);
  document.removeEventListener('visibilitychange', hidden);
});
</script>
<template>
  <div class="screen sc">
    <header>
      <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
      <h1 v-if="is === 'ready' || is === 'over'">{{ t('Circles of rhythm') }}</h1>
      <template v-else>
        <p class="hl" role="img" :aria-label="t('{0} lives', game!.lives)">
          <Icon
            v-for="i in LIVES"
            :key="i"
            name="heart"
            :size="19"
            :fill="i <= game!.lives"
            :class="{ no: i > game!.lives }"
          />
        </p>
        <span class="lv"
          >{{ t('Level {0}', level) }}<small>♩ = {{ speedOf(pace, level) }}</small></span
        >
        <b class="num pt">{{ game!.score }}</b>
        <button v-if="is !== 'paused'" class="btn round soft" :aria-label="t('Pause')" @click="pause">
          <Icon name="pause" />
        </button>
      </template>
    </header>
    <div
      ref="stage"
      class="stage"
      :class="{ live: is === 'on' || is === 'count' }"
      @pointerdown="press"
      @contextmenu.prevent
    >
      <template v-if="is !== 'ready' && is !== 'over'">
        <div v-for="x in queue" :key="x.d.n" class="it" :class="{ up: !x.slot }">
          <div class="disc" :style="x.disc">
            <div :key="x.slot ? 0 : struck" :class="{ hit: !x.slot && struck }">
              <Pie :of="x.d.of" :how="x.how" :plain="!settings.slices" />
            </div>
          </div>
          <div class="card" :style="x.card"><Figure :cuts="x.d.of.cuts" :how="x.how" /></div>
        </div>
        <div class="mid0" :style="middle">
          <i v-if="settings.needle && is === 'on'" ref="needle" class="nd" />
          <b v-if="is === 'count'" :key="n" class="n">{{ n || '' }}</b>
        </div>
        <p class="tm" :style="ring" aria-hidden="true">
          <i
            v-for="i in TIMES"
            :key="i"
            :class="[here?.times[i - 1], { now: is === 'on' && time === i - 1 }]"
          />
        </p>
        <p v-if="word && is === 'on'" :key="word.k" class="wd" :class="word.how">{{ word.text }}</p>
        <p v-if="gone && is === 'on'" :key="`g${gone.k}`" class="gn" :class="gone.how">{{ gone.text }}</p>
      </template>
      <canvas ref="canvas" aria-hidden="true" />
      <div v-if="is === 'paused'" class="over">
        <div class="panel">
          <h2>{{ t('Paused') }}</h2>
          <button class="btn main big" @click="begin(cur)"><Icon name="play" />{{ t('Go on') }}</button>
        </div>
      </div>
      <div v-else-if="is === 'ready' || is === 'over'" class="over">
        <div class="panel">
          <template v-if="is === 'over'">
            <Stars :n="starsFor(level)" :size="44" pop />
            <p class="big num">{{ game!.score }}</p>
            <p class="ct">
              {{ news ? t('Your best so far!') : t('Your best: {0}', best?.score ?? 0) }} ·
              {{ t('Level {0}', level) }} · {{ t('{0} circles in a row', game!.best) }}
            </p>
          </template>
          <template v-else>
            <div class="show">
              <span v-for="f in [FIGURES[1], FIGURES[3], FIGURES[2]]" :key="f.id"
                ><Pie :of="f" /><Figure :cuts="f.cuts"
              /></span>
            </div>
            <p class="ct">
              {{
                t(
                  'Each circle is one beat, and each slice is a note: the larger it is, the longer it lasts. Strike it once for each slice, following the ticks.',
                )
              }}
            </p>
            <p class="ct">
              {{ t('Every circle is repeated for four beats. Look at the queue: the next one is coming.') }}
            </p>
          </template>
          <div class="row pc" role="group" :aria-label="t('Speed')">
            <button
              v-for="[p, name] in PACE"
              :key="p"
              class="chip"
              :aria-pressed="pace === p"
              @click="pace = p"
            >
              {{ t(name) }}<small>♩ = {{ PACES[p] }}</small>
            </button>
          </div>
          <Toggle v-model="settings.needle" :label="t('A hand that goes round with the beat')" />
          <Toggle
            v-model="settings.slices"
            :label="t('Show the slices')"
            :note="t('Without them, only the figures are read')"
          />
          <button class="btn main big" @click="begin()">
            <Icon name="play" />{{ is === 'over' ? t('Again') : t('Begin') }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
<style scoped>
.sc {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 0;
  overflow: hidden;
}
header {
  flex: none;
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  max-width: 900px;
  margin: 0 auto;
}
h1 {
  font-size: clamp(22px, 4.5vw, 36px);
}
.hl {
  display: flex;
  gap: 1px;
  color: var(--flame);
}
.no {
  opacity: 0.3;
}
.lv {
  flex: 1;
  color: var(--dim);
  font-weight: 600;
  line-height: 1.15;
  white-space: nowrap;
}
small {
  display: block;
  font-weight: 500;
  font-size: 14px;
}
.pt {
  font: 800 26px/1 var(--display);
  color: var(--gold);
}
.stage {
  position: relative;
  flex: 1;
  min-height: 0;
  width: 100%;
  max-width: 900px;
  margin: 8px auto 0;
  overflow: hidden;
}
.live {
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  cursor: pointer;
}
.disc,
.card {
  position: absolute;
  left: 0;
  top: 0;
  transition:
    transform 0.2s cubic-bezier(0.5, 0, 0.7, 1),
    opacity 0.2s;
}
.up {
  position: relative;
  z-index: 1;
}
.hit {
  animation: hit 0.16s ease-out;
}
@keyframes hit {
  35% {
    transform: scale(0.955);
  }
}
.disc > div {
  height: 100%;
}
.card {
  border-radius: 14px;
  background: #fbf5e4;
  box-shadow: 0 5px 14px #0005;
}
.card .fg {
  position: absolute;
  inset: 9% 6%;
  width: 88%;
  height: 82%;
}
.mid0 {
  position: absolute;
  z-index: 2;
  display: grid;
  place-items: center;
  transform: translate(-50%, -50%);
  pointer-events: none;
}
.nd {
  position: absolute;
  left: calc(50% - 3px);
  bottom: 50%;
  width: 6px;
  height: 45%;
  border-radius: 3px;
  background: #fff;
  box-shadow: 0 0 0 2px #0006;
  transform-origin: 50% 100%;
}
.n {
  font: 800 110px/1 var(--display);
  color: #fff;
  text-shadow: 0 4px 0 #0007;
  animation: pop 0.2s var(--ease);
}
@keyframes pop {
  from {
    transform: scale(1.3);
  }
}
.tm {
  position: absolute;
  z-index: 2;
  display: flex;
  gap: 12px;
  transform: translateX(-50%);
}
.tm i {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--card2);
}
.tm .now {
  box-shadow: 0 0 0 3px var(--snow);
}
.tm .exact {
  background: var(--amber);
}
.tm .good {
  background: var(--teal);
}
.tm .no {
  opacity: 1;
  background: var(--coral);
}
.wd,
.gn {
  position: absolute;
  z-index: 3;
  left: 4px;
  pointer-events: none;
}
.wd {
  bottom: 2px;
  font: 700 19px/1.2 var(--display);
  max-width: 34%;
}
.wd.exact {
  color: var(--gold);
}
.wd.good {
  color: var(--leaf);
}
.wd.no {
  color: var(--flame);
  opacity: 1;
}
.gn {
  top: 6px;
  font: 800 34px/1 var(--display);
  animation: rise 1.1s ease-out both;
}
.gn.all {
  color: var(--gold);
}
.gn.most {
  color: var(--leaf);
}
.gn.no {
  color: var(--flame);
}
@keyframes rise {
  from {
    opacity: 0;
    transform: translateY(26px);
  }
  25% {
    opacity: 1;
  }
  to {
    opacity: 0;
    transform: translateY(-8px);
  }
}
canvas {
  position: absolute;
  inset: 0;
  z-index: 2;
  width: 100%;
  height: 100%;
  pointer-events: none;
}
.over {
  position: absolute;
  inset: 0;
  z-index: 4;
  display: grid;
  overflow-y: auto;
}
.over .panel {
  display: grid;
  gap: 14px;
  justify-items: center;
  width: 100%;
  max-width: 560px;
  margin: auto;
}
.over .panel > :deep(label),
.over .panel > :deep(.tg) {
  width: 100%;
}
.big.num {
  font: 800 56px/1 var(--display);
  color: var(--gold);
}
.ct {
  text-align: center;
}
.show {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  width: 100%;
  max-width: 400px;
}
.show span {
  display: grid;
  gap: 8px;
}
.show .fg {
  width: 100%;
  height: 56px;
  padding: 6px;
  border-radius: 12px;
  background: #fbf5e4;
}
.pc {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 8px;
}
@media (prefers-reduced-motion: reduce) {
  .disc,
  .card {
    transition: none;
  }
  .hit,
  .n,
  .gn {
    animation: none;
  }
}
</style>
