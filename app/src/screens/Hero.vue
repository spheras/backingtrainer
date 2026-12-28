<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import { AHEAD, type Look, type Road } from '../ui/rain/road';
import type { Cast } from '../ui/rain/hall';
import { engrave, type Line } from '../ui/rain/line';
import { FACES, figure, portrait } from '../core/portraits';
import { person } from '../core/people';
import { chart, Run, times, WAYS, type Best, type Way } from '../core/hero';
import { keepGame, playable, scoreOf } from '../core/games';
import { didIf } from '../core/nursery';
import { NOTES } from '../audio/pitch';
import { bring } from '../audio/bring';
import { engine } from '../audio/engine';
import { pieceFiles, pieceInfo } from '../core/content';
import { useBusy } from '../core/awake';
import { t, tone } from '../core/i18n';
import { signed } from '../core/catalog';
import { back, go, guards, route } from '../core/nav';
import { kids, pieces, settings, speaker } from '../core/state';
import { instrument } from '../core/teachers';
import { mmss, TimeMap } from '../core/time';
import type { PieceCard, PieceInfo } from '../core/types';
import Cover from '../ui/Cover.vue';
import Icon from '../ui/Icon.vue';
import Pick from '../ui/Pick.vue';
import Roll from '../ui/rain/Roll.vue';
import Stars from '../ui/Stars.vue';
import Toggle from '../ui/Toggle.vue';
/** The melody of a work comes down the road, through a theatre, and is tapped as it arrives, with the band playing and the score above. What gets away is not heard. See docs/design/games.md. */
type Is = 'choose' | 'door' | 'loading' | 'playing' | 'paused' | 'end' | 'failed';
const card = shallowRef<PieceCard | null>(
    pieces.value.find((c) => c.id === route.hero && playable(c)) ?? null,
  ),
  is = ref<Is>(card.value ? 'door' : 'choose'),
  way = shallowRef<Way>(WAYS[kids.value ? 1 : 0]),
  slow = ref(false),
  progress = ref(0),
  score = ref(0),
  streak = ref(0),
  along = ref(0),
  /** beats that are left of the count */ left = ref(0),
  result = shallowRef<Best>(),
  record = ref(false),
  wide = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  /** another canvas each time: one that was used for one thing does not serve for the other */ again =
    ref(0),
  line = shallowRef<Line>(),
  game = shallowRef<Run>(),
  roll = ref<InstanceType<typeof Roll>>(),
  hud = ref<HTMLElement>(),
  /** there is a theatre around the road */ deep = ref(false);
const rate = computed(() => (slow.value ? 0.75 : 1)),
  best = computed(() => (card.value ? scoreOf(card.value.id, way.value.id) : undefined)),
  e = engine();

/* ── Choosing ── */
const won = (c: PieceCard) => Math.max(0, ...WAYS.map((w) => scoreOf(c.id, w.id)?.stars ?? 0));
function choose(c: PieceCard) {
  void go({ hero: c.id });
}
const KEYS: Record<number, string[]> = {
  1: [' '],
  3: ['f', ' ', 'j'],
  4: ['d', 'f', 'j', 'k'],
  5: ['d', 'f', ' ', 'j', 'k'],
};
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches,
  keys = computed(() => KEYS[way.value.lanes]);

/* ── Playing ── */
let info: PieceInfo,
  map: TimeMap,
  run: Run,
  road: Road | null = null,
  opened = '',
  beats: number[] = [],
  raf = 0,
  prev = 0,
  alive = true,
  /** moment of the page when `from` sounds */ starts = 0,
  from = 0,
  silent = false;
const LOUD = 0.75;
/** The melody is heard while it is being hit */
function sing(on: boolean) {
  if (on !== silent) return;
  silent = !on;
  e.volume('solo', on ? LOUD : 0.12);
}
async function begin() {
  void e.unlock();
  is.value = 'loading';
  progress.value = 0;
  try {
    info = await pieceInfo(card.value!);
    const f = await pieceFiles(card.value!, (p) => (progress.value = p * 0.6));
    if (!alive) return;
    map = new TimeMap(info.map.q, info.map.t);
    // The game can be played without its score, if somebody's cannot be engraved
    if (opened !== card.value!.id)
      line.value = f.score
        ? await engrave(card.value!, f.score.slice(0), info.beat).catch((x) => void console.warn(x))
        : undefined;
    opened = card.value!.id;
    if (!alive) return;
    const all = await bring(
      e,
      card.value!,
      info,
      map,
      f,
      () => alive,
      (p) => (progress.value = 0.6 + p * 0.35),
    );
    if (!all) return;
    if (slow.value) await e.prepare();
    if (!alive) return;
    run = new Run(
      chart(info.solo, (q) => map.sec(q), way.value, rate.value),
      way.value.near,
      rate.value,
    );
    game.value = run;
    if (!(await stage())) return;
    /* for the automatic checks */ Object.assign(window, { __run: run, __road: road });
    beats = Array.from({ length: Math.floor(info.end / info.beat) + 1 }, (_, i) => map.sec(i * info.beat));
    score.value = streak.value = along.value = 0;
    await play(0);
  } catch {
    if (alive) is.value = 'failed';
  }
}
/** `at`: seconds of the recording */
async function play(at: number) {
  const next = beats.findIndex((b) => b >= at - 1e-3),
    i = Math.max(0, Math.min(next, beats.length - 2)),
    beat = Math.min(1.2, Math.max(0.3, (beats[i + 1] - beats[i]) / rate.value)),
    n = Math.max(4, Math.ceil(AHEAD / beat));
  from = at;
  e.delay = speaker.value.delay;
  e.tuning = settings.a4 / 440;
  e.volume('band', Math.max(0.3, settings.volBand));
  e.volume('click', settings.volClick);
  silent = true;
  sing(true);
  is.value = 'playing';
  await e.start(
    (k) =>
      k
        ? null
        : {
            from: at,
            to: map.sec(info.end),
            rate: rate.value,
            count: Array.from({ length: n }, (_, j) => j * beat),
            accents: n,
            countLength: n * beat,
            tail: Math.max(0.3, (e.duration - map.sec(info.end)) / rate.value - 0.05),
            // With nobody else, what gets away would leave nothing to go by
            clicks: card.value?.alone
              ? beats.filter((b) => b >= at - 1e-3).map((b) => ({ at: b, strong: false, soft: true }))
              : [],
          },
    slow.value,
  );
  if (!alive || !e.log[0]) return;
  starts = performance.now() + (e.log[0].play - e.ctx.currentTime + e.lag) * 1000;
  count = { beat, n };
  prev = 0;
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(tick);
}
let count = { beat: 0.5, n: 4 };
/** Second of the recording that is heard at a moment of the page */
function heard(ms: number): number {
  const w = e.where();
  return w.state === 'count'
    ? from - ((starts - ms) / 1000) * rate.value
    : w.media - ((performance.now() - ms) / 1000) * w.rate;
}
function tick(ms: number) {
  if (is.value !== 'playing') return;
  raf = requestAnimationFrame(tick);
  const now = heard(performance.now()),
    dt = Math.min(0.05, prev ? (ms - prev) / 1000 : 0),
    w = e.where();
  prev = ms;
  left.value = w.state === 'count' ? Math.max(0, count.n - Math.max(0, w.beat)) : 0;
  if (run.pass(now).length) sing(false);
  score.value = Math.round(run.score);
  streak.value = run.streak;
  along.value = Math.min(1, Math.max(0, now / map.sec(info.end)));
  road!.draw(run, now, beats, dt);
  roll.value?.move(now);
  if (w.state === 'done') void end();
}
async function end() {
  e.stop();
  cancelAnimationFrame(raf);
  const r = run.result(),
    old = best.value;
  record.value = !!old && r.score > old.score;
  result.value = r;
  is.value = 'end';
  void didIf('game');
  await keepGame(`${card.value!.id}:${way.value.id}`, r);
}
let stopped = 0;
function pause() {
  if (is.value !== 'playing') return false;
  // It goes on from a little before, so that there is time to get in; what was hit stays hit
  stopped = Math.max(0, Math.min(heard(performance.now()), map.sec(info.end) - 1));
  e.stop();
  cancelAnimationFrame(raf);
  is.value = 'paused';
  return true;
}
async function resume() {
  void e.unlock();
  if (gone.value) {
    gone.value = false;
    is.value = 'loading';
    if (!(await stage())) return;
    Object.assign(window, { __road: road });
  }
  await play(beats.findLast((b) => b <= stopped + 1e-3) ?? 0);
}

/* ── Fingers ── */
const held = new Map<number | string, number>();
function down(id: number | string, lane: number, ms: number) {
  if (is.value !== 'playing') return;
  held.set(id, lane);
  road!.press(lane);
  const x = run.tap(lane, heard(ms));
  if (!x) return;
  sing(true);
  road!.burst(lane, x.gem.midi, x.exact);
}
function up(id: number | string) {
  const lane = held.get(id);
  if (lane === undefined) return;
  held.delete(id);
  if (![...held.values()].includes(lane)) {
    road?.release(lane);
    run?.lift(lane);
  }
}
const touch = (x: PointerEvent) => {
  const r = canvas.value!.getBoundingClientRect();
  down(x.pointerId, road!.lane(x.clientX - r.left), x.timeStamp);
};
function key(x: KeyboardEvent) {
  if (x.repeat || x.ctrlKey || x.metaKey || x.altKey) return;
  if (x.key === 'Escape' && pause()) return x.preventDefault();
  if (is.value !== 'playing') return;
  const i = way.value.lanes === 1 && x.key.length === 1 ? 0 : keys.value.indexOf(x.key.toLowerCase());
  if (i < 0) return;
  x.preventDefault();
  down(x.code, i, x.timeStamp);
}
const keyUp = (x: KeyboardEvent) => up(x.code),
  hidden = () => document.hidden && pause();

const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
/** pixels from above that are covered by the points and the score */
const top = ref(0);
function size() {
  if (!wide.value || !road) return;
  const h = hud.value;
  top.value = h ? h.offsetTop + h.offsetHeight : 0;
  road.size(wide.value.clientWidth, wide.value.clientHeight, top.value);
  if (is.value === 'paused') road.draw(run, stopped, beats, 0);
}
const ro = new ResizeObserver(size);
/** Who is there: on the stage, whoever wrote it, and in the boxes, others */
function cast(): Cast {
  const c = card.value!,
    me = person(c.composer);
  return {
    people: Object.keys(FACES)
      .filter((k) => k !== me && k !== 'Traditional/')
      .sort(() => Math.random() - 0.5)
      .slice(0, 12)
      .flatMap((k) => portrait(k) ?? []),
    star: figure(c),
  };
}
/** The road, in its theatre if there is a graphics card and it is wanted. -> false if nobody is there any more */
async function stage(): Promise<boolean> {
  road?.end();
  road = null;
  again.value++;
  await nextTick();
  if (!alive) return false;
  const look: Look = {
    lanes: way.value.lanes,
    palette: card.value!.palette,
    name:
      way.value.lanes === 1
        ? undefined
        : (m) => tone(NOTES[(((m + (instrument.value.transpose ?? 0)) % 12) + 12) % 12]),
    keys: fine && way.value.lanes > 1 ? keys.value.map((k) => k.toUpperCase()) : undefined,
    calm,
  };
  deep.value = false;
  if (settings.theatre && !(window as unknown as { __flat?: boolean }).__flat)
    try {
      const { Hall } = await import('../ui/rain/hall');
      road = await Hall.open(
        canvas.value!,
        look,
        cast(),
        (line.value?.bars ?? []).map((q) => map.sec(q)),
        settings.quality === 'low',
        lost,
      );
      deep.value = true;
    } catch (x) {
      console.warn('The road is drawn flat:', x);
      again.value++;
      await nextTick();
    }
  if (!alive) {
    road?.end();
    return false;
  }
  road ??= new (await import('../ui/rain/flat')).Flat(canvas.value!, look);
  ro.disconnect();
  ro.observe(wide.value!);
  if (hud.value) ro.observe(hud.value);
  size();
  return true;
}
/** The graphics card may be taken away at any moment. One goes on from the pause, on a new road. */
const gone = ref(false);
function lost() {
  gone.value = true;
  pause();
}
async function start() {
  is.value = 'loading';
  await nextTick();
  await begin();
}
const guard = () => pause();
onMounted(() => {
  guards.add(guard);
  window.addEventListener('keydown', key);
  window.addEventListener('keyup', keyUp);
  document.addEventListener('visibilitychange', hidden);
  e.onInterrupt = () => pause();
});
onBeforeUnmount(() => {
  alive = false;
  road?.end();
  guards.delete(guard);
  ro.disconnect();
  cancelAnimationFrame(raf);
  window.removeEventListener('keydown', key);
  window.removeEventListener('keyup', keyUp);
  document.removeEventListener('visibilitychange', hidden);
  e.onInterrupt = () => {};
  e.unload();
});
useBusy(() => is.value === 'playing');
const harder = computed(() => WAYS[WAYS.indexOf(way.value) + 1]);
function step() {
  way.value = harder.value;
  void start();
}
const praise = computed(() =>
  !result.value
    ? ''
    : [t('It is a matter of practice'), t('Well done!'), t('Great!'), t('Bravo!')][result.value.stars],
);
</script>
<template>
  <div v-if="is === 'choose' || is === 'door'" class="screen">
    <div class="mid he">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ card ? card.title : t('Rain of notes') }}</h1>
      </header>
      <template v-if="!card">
        <p class="dim">
          {{
            t('The melody comes down the road, with the band if it has one. Tap each note when it arrives.')
          }}
        </p>
        <Pick :won="won" @choose="choose" />
      </template>
      <template v-else>
        <p class="dim">{{ [t(signed(card)), mmss(card.duration)].filter(Boolean).join(' · ') }}</p>
        <div class="ways" role="group" :aria-label="t('How')">
          <button
            v-for="w in WAYS"
            :key="w.id"
            class="panel press"
            :aria-pressed="w === way"
            @click="way = w"
          >
            <span class="ln" aria-hidden="true"><i v-for="k in w.lanes" :key="k" /></span
            ><span class="grow"
              ><b>{{ t(w.name) }}</b
              ><small>{{ t(w.says) }}</small></span
            ><Stars v-if="scoreOf(card.id, w.id)" :n="scoreOf(card.id, w.id)!.stars" :size="20" />
          </button>
        </div>
        <div v-if="e.canStretch" class="sp" role="group" :aria-label="t('Speed')">
          <button class="btn soft" :aria-pressed="slow" @click="slow = true">{{ t('Slow') }}</button><button
            class="btn soft"
            :aria-pressed="!slow"
            @click="slow = false"
          >
            {{ t('At its speed') }}
          </button>
        </div>
        <div class="panel op">
          <Toggle v-model="settings.roll" :label="t('The score, above')" /><Toggle
            v-model="settings.theatre"
            :label="t('The theatre')"
            :note="t('Without it, only the road is drawn: for a device that cannot keep up')"
          />
        </div>
        <button class="btn main big go" @click="start"><Icon name="play" :size="28" />{{ t('Play') }}</button>
        <p v-if="best" class="dim ct">
          {{ t('Your record: {0} points, {1}% of the notes', best.score, Math.round(best.hit * 100)) }}
        </p>
      </template>
    </div>
  </div>
  <div v-else class="stage">
    <div v-if="!deep" class="sky" aria-hidden="true"><Cover :card="card!" wide /></div>
    <div ref="wide" class="road" :class="{ dim: is !== 'playing' }">
      <canvas
        v-show="!gone"
        :key="again"
        ref="canvas"
        :aria-label="t('Tap here')"
        role="img"
        @pointerdown.prevent="touch"
        @pointerup="up($event.pointerId)"
        @pointercancel="up($event.pointerId)"
        @pointerleave="up($event.pointerId)"
        @contextmenu.prevent
      />
    </div>
    <div ref="hud" class="hud" :class="{ dim: is !== 'playing', scored: settings.roll && line }">
      <button class="btn round soft" :aria-label="t('Pause')" @click="pause() || back()">
        <Icon :name="is === 'playing' ? 'pause' : 'back'" />
      </button>
      <div class="ti">
        <b>{{ card!.title }}</b><i><i :style="{ transform: `scaleX(${along})` }" /></i>
      </div>
      <div class="sc num" aria-hidden="true">
        <b>{{ score }}</b><small :class="{ up: times(streak) > 1 }">×{{ times(streak) }}</small>
      </div>
      <Roll
        v-if="settings.roll && line && game"
        ref="roll"
        :key="`${card!.id} ${again}`"
        class="rl"
        :line="line"
        :run="game"
        :sec="(q) => map.sec(q)"
      />
    </div>
    <p v-if="is === 'playing' && left" class="cd num" aria-hidden="true">{{ left <= 4 ? left : '' }}</p>
    <p
      v-else-if="is === 'playing' && streak >= 10"
      :key="Math.floor(streak / 10)"
      class="st num"
      :style="{ top: `${top + 12}px` }"
      aria-hidden="true"
    >
      {{ t('{0} in a row', streak) }}
    </p>
    <div v-if="is !== 'playing'" class="box" role="dialog" aria-modal="true">
      <template v-if="is === 'loading'"
        ><h2>{{ t('Getting the music ready…') }}</h2>
        <p class="ld"><i :style="{ transform: `scaleX(${progress})` }" /></p
      ></template>
      <template v-else-if="is === 'failed'"
        ><h2>{{ t('This piece could not be opened') }}</h2>
        <button class="btn main" @click="back()">{{ t('Back') }}</button></template
      >
      <template v-else-if="is === 'paused'"
        ><h2>{{ t('Paused') }}</h2>
        <button class="btn main big" @click="resume"><Icon name="play" />{{ t('Go on') }}</button
        ><button class="btn soft" @click="start">{{ t('From the beginning') }}</button
        ><button class="btn quiet" @click="back()">{{ t('Leave') }}</button></template
      >
      <template v-else-if="result"
        ><Stars :n="result.stars" :size="58" pop />
        <h2>{{ praise }}</h2>
        <p class="pt num">
          {{ result.score }}<small>{{ record ? t('A new record!') : t('points') }}</small>
        </p>
        <p class="dim">
          {{ t('{0}% of the notes, and {1} in a row', Math.round(result.hit * 100), result.streak) }}
        </p>
        <button class="btn main" @click="start"><Icon name="play" />{{ t('Again') }}</button
        ><button v-if="harder && result.stars >= 2" class="btn soft" @click="step">
          {{ t('Harder: {0}', t(harder.name)) }}</button
        ><button class="btn soft" @click="go({ piece: card!.id, hero: null })">
          <Icon name="music" />{{ t('And now with your instrument') }}</button
        ><button class="btn quiet" @click="back()">{{ t('Another one') }}</button></template
      >
    </div>
  </div>
</template>
<style scoped>
.he {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 16px;
  align-content: start;
}
header {
  display: flex;
  align-items: center;
  gap: 14px;
}
h1 {
  font-size: clamp(24px, 4.5vw, 36px);
}
.panel {
  margin: 0;
}
.ways b,
.ways small {
  display: block;
}
small {
  color: var(--dim);
}
.ways {
  display: grid;
  gap: 10px;
}
.ways button {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 14px 18px;
  text-align: left;
}
.ways [aria-pressed='true'] {
  box-shadow: inset 0 0 0 3px var(--amber);
}
.ln {
  display: flex;
  justify-content: center;
  gap: 5px;
  flex: none;
  width: 46px;
  height: 34px;
}
.ln i {
  width: 4px;
  border-radius: 2px;
  background: var(--amber);
}
.sp {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}
.sp [aria-pressed='true'] {
  outline: 3px solid var(--amber);
  outline-offset: -3px;
}
.go {
  width: 100%;
}
.ct {
  text-align: center;
}
.stage {
  position: absolute;
  inset: 0;
  z-index: 5;
  overflow: hidden;
  background: #061820;
  /* the same in the children’s mode, whose texts are dark */
  color: var(--snow);
}
.sky {
  position: absolute;
  inset: 0 0 auto;
  height: 62%;
  opacity: 0.75;
  mask: linear-gradient(#0005, #000 30%, #0000);
}
.road {
  position: absolute;
  inset: 0;
  transition: opacity 0.3s;
}
.road.dim {
  opacity: 0.35;
}
canvas {
  display: block;
  width: 100%;
  height: 100%;
  touch-action: none;
  user-select: none;
}
.hud {
  position: absolute;
  inset: calc(10px + var(--st)) calc(14px + var(--sr)) auto calc(14px + var(--sl));
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
  pointer-events: none;
}
/* The points are read over any theatre */
.hud::before {
  content: '';
  position: absolute;
  z-index: -1;
  inset: -30px -40px auto;
  height: 150px;
  background: linear-gradient(#040a10d9, #040a1099 45%, #040a1000);
}
.rl {
  order: 1;
  margin-top: 4px;
  flex: 1 0 100%;
  height: clamp(84px, 13vh, 124px);
  transition: opacity 0.3s;
}
.hud.dim .rl {
  opacity: 0.25;
}
/* Lying down there is no height to spare: the score goes in the place of the title */
@media (max-height: 460px) {
  .hud {
    flex-wrap: nowrap;
  }
  .rl {
    order: 0;
    flex: 1;
    height: 70px;
  }
  .hud.scored .ti {
    display: none;
  }
}
.op {
  padding: 4px 18px;
}
.hud .btn {
  pointer-events: auto;
  background: #07161cb3 !important;
  color: var(--snow) !important;
  box-shadow: none !important;
}
.ti {
  flex: 1;
  min-width: 0;
}
.ti b {
  display: block;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.ti > i,
.ld {
  display: block;
  height: 5px;
  margin-top: 7px;
  border-radius: 3px;
  background: #ffffff26;
  overflow: hidden;
}
.ti i i,
.ld i {
  display: block;
  height: 100%;
  background: var(--amber);
  transform-origin: left;
}
.sc {
  text-align: right;
}
.sc b {
  font: 800 27px/1 var(--display);
}
.sc small {
  display: block;
  font-weight: 700;
}
.sc .up {
  color: var(--gold);
}
.cd,
.st {
  position: absolute;
  left: 0;
  right: 0;
  top: 42%;
  text-shadow: 0 4px 24px #000c;
  text-align: center;
  pointer-events: none;
  font: 800 92px/1 var(--display);
}
.st {
  text-shadow: 0 2px 8px #000c;
  font-size: 22px;
  color: var(--gold);
  animation: in 0.4s var(--ease);
}
@keyframes in {
  from {
    transform: scale(1.35);
  }
}
.box {
  position: absolute;
  inset: 0;
  margin: auto;
  width: min(400px, calc(100% - 32px));
  height: fit-content;
  max-height: calc(100% - 24px);
  overflow: auto;
  display: grid;
  justify-items: center;
  gap: 12px;
  padding: 28px 24px;
  border-radius: 30px;
  background: var(--bg2);
  color: var(--ink);
  text-align: center;
}
.box .btn {
  width: 100%;
}
.box h2 {
  font-size: 28px;
}
.ld {
  width: 100%;
}
.pt {
  font: 800 54px/1 var(--display);
}
.pt small {
  display: block;
  margin-top: 6px;
  font: 600 16px var(--body);
}
</style>
