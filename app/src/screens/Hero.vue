<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue';
import { AHEAD, type Look, type Road } from '../ui/rain/road';
import type { Cast } from '../ui/rain/hall';
import { engrave, heights, spelt, type Line } from '../ui/rain/line';
import { FACES, figure, portrait } from '../core/portraits';
import { person } from '../core/people';
import { chart, PLAY, Run, starsOf, WAYS, type Best, type Gem, type Way } from '../core/hero';
import { LIVES, starsAt, Survival } from '../core/survive';
import { keepGame, playable, scoreOf } from '../core/games';
import { didIf } from '../core/nursery';
import { NOTES } from '../audio/pitch';
import { bring } from '../audio/bring';
import { Ear, type Caught } from '../audio/ear';
import { engine } from '../audio/engine';
import { pieceFiles, pieceInfo } from '../core/content';
import { useBusy } from '../core/awake';
import { t, tone } from '../core/i18n';
import { signed } from '../core/catalog';
import { back, go, guards, route } from '../core/nav';
import { fitting, hush, kids, pieces, settings, speaker, timeSpeaker } from '../core/state';
import { instrument } from '../core/teachers';
import { mmss, TimeMap } from '../core/time';
import type { PieceCard, PieceInfo } from '../core/types';
import Cover from '../ui/Cover.vue';
import Finale from '../ui/rain/Finale.vue';
import Hearts from '../ui/rain/Hearts.vue';
import Faint from '../ui/Faint.vue';
import Icon from '../ui/Icon.vue';
import Overall from '../ui/Overall.vue';
import Pick from '../ui/Pick.vue';
import Roll from '../ui/rain/Roll.vue';
import Stars from '../ui/Stars.vue';
import Stave from '../ui/rain/Stave.vue';
import Tally from '../ui/rain/Tally.vue';
import Toggle from '../ui/Toggle.vue';
/** The melody of a work comes down the road, through a theatre, and is tapped as it arrives, with the band playing and the score above. What gets away is not heard. Or it is played, and the microphone says which notes have sounded. See docs/design/games.md. */
type Is = 'choose' | 'door' | 'loading' | 'playing' | 'paused' | 'end' | 'failed';
const card = shallowRef<PieceCard | null>(
    pieces.value.find((c) => c.id === route.hero && playable(c)) ?? null,
  ),
  is = ref<Is>(card.value ? 'door' : 'choose'),
  way = shallowRef<Way>(WAYS[kids.value ? 1 : 0]),
  slow = ref(false),
  progress = ref(0),
  /** the points and how far it is: they are written by hand, because they change in each picture and the page is not made again for that */ sum =
    ref<HTMLElement>(),
  bar = ref<HTMLElement>(),
  streak = ref(0),
  /** how hard it is now, in the way without an end, from 1; or 0 */ level = ref(0),
  lives = ref(LIVES),
  /** the stars that are already won */ stars = ref(0),
  /** beats that are left of the count */ left = ref(0),
  result = shallowRef<Best>(),
  record = ref(false),
  /** seconds that one has held out */ lasted = ref(0),
  /** what the score follows */ page = shallowRef<InstanceType<typeof Survival> | Run>(),
  wide = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  /** another canvas each time: one that was used for one thing does not serve for the other */ again =
    ref(0),
  /** the times that it has begun: the score begins with it */ begun = ref(0),
  line = shallowRef<Line>(),
  game = shallowRef<Run>(),
  roll = ref<InstanceType<typeof Roll>>(),
  tally = ref<InstanceType<typeof Tally>>(),
  stave = ref<InstanceType<typeof Stave>>(),
  /** the room that is left under the rings */ under = ref<{
    top: number;
    left: number;
    wide: number;
    tall: number;
  }>(),
  hud = ref<HTMLElement>(),
  /** there is a theatre around the road */ deep = ref(false);
/** With the instrument, if there is a way of hearing it */
const ways = Ear.possible ? [...WAYS, PLAY] : WAYS,
  played = computed(() => way.value === PLAY),
  deaf = ref(''),
  rate = computed(() => (slow.value ? 0.75 : 1)),
  best = computed(() => (card.value ? scoreOf(card.value.id, way.value.id) : undefined)),
  e = engine();

/* ── Choosing ── */
const won = (c: PieceCard) => Math.max(0, ...ways.map((w) => scoreOf(c.id, w.id)?.stars ?? 0));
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
  most: Run,
  endless: Survival | null = null,
  /** the beats of the recording */ pulse: number[] = [],
  road: Road | null = null,
  opened = '',
  /** what the engine has */ loaded = '',
  /** what the road was made for */ laid = '',
  beats: number[] = [],
  raf = 0,
  prev = 0,
  alive = true,
  from = 0,
  silent = false;
const LOUD = 0.75;
/** The melody is heard while it is being hit */
function sing(on: boolean) {
  if (on !== silent || played.value) return;
  silent = !on;
  // It is missed, but it does not go: many bands are very soft on the speaker of a phone, and some works have none
  e.volume('solo', on ? LOUD : e.hasBand ? 0.3 : 0.45);
}
async function begin() {
  void e.unlock();
  is.value = 'loading';
  hush(true);
  progress.value = 0;
  deaf.value = '';
  known = 0;
  if (!played.value) ear.close();
  else
    try {
      await e.unlock();
      await ear.open(e.ctx, e.output);
      if (!alive) return ear.close();
    } catch (x) {
      deaf.value = (x as Error).message;
      is.value = 'door';
      return;
    }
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
    const mine = `${opened} ${played.value}`;
    if (loaded !== mine) {
      loaded = '';
      const all = await bring(
        e,
        card.value!,
        info,
        map,
        f,
        () => alive,
        (p) => (progress.value = 0.6 + p * 0.35),
        played.value,
      );
      if (!all) return;
      loaded = mine;
    }
    if (slow.value) await e.prepare();
    if (!alive) return;
    endless = way.value.endless ? new Survival(work()) : null;
    level.value = endless ? 1 : 0;
    lives.value = LIVES;
    run = new Run(
      endless ? [] : chart(info.solo, sec, way.value, rate.value),
      way.value.near,
      // Without an end, all goes in the time of the player
      endless ? 1 : rate.value,
      endless ? [] : phrases(),
      played.value ? WAIT : 0,
      !settled(),
      endless?.tune,
    );
    // The theatre gets ready for the hardest that may come
    most = endless ? new Run(endless.most(), way.value.near, rate.value) : run;
    page.value = endless ?? run;
    written = new Map(line.value ? heights(line.value, run.tune, sec) : []);
    game.value = run;
    pulse = Array.from({ length: Math.floor(info.end / info.beat) + 1 }, (_, i) => map.sec(i * info.beat));
    beats = pulse;
    if (!(await stage())) return;
    if (endless) around(0);
    /* for the automatic checks */ Object.assign(window, {
      __run: run,
      __road: road,
      __endless: endless,
      __heard: heard,
    });
    streak.value = stars.value = shown = 0;
    told = '';
    tell(0, 0);
    await play(0);
  } catch {
    if (alive) is.value = 'failed';
  }
}
/** Where the beats and the bars are, from the turn before to the next one */
function around(now: number) {
  const s = endless!,
    n = s.at(now).n,
    all = [n - 1, n, n + 1].filter((k) => k >= 0 && (k <= n || s.turns[k])),
    // The end of a turn is the beginning of the next
    end = map.sec(info.end) - 0.02,
    put = (l: number[]) => all.flatMap((k) => l.filter((x) => x < end).map((x) => s.time(k, x)));
  beats = put(pulse);
  road!.lines(put((line.value?.bars ?? []).map(sec)));
  round = [n, s.turns.length];
}
let round = [0, 0];
/** What gets harder, and what it costs */
function survive(now: number, lost: boolean) {
  const s = endless!;
  // As far as one can see from here to the stage
  s.look(run, now, 5);
  const n = s.at(now).n;
  if (n !== round[0]) s.clean();
  if (n !== round[0] || s.turns.length !== round[1]) around(now);
  if (lost && s.fail(now) && settings.buzz) navigator.vibrate?.([30, 40, 60]);
  lives.value = s.lives;
}
/** What a dance is made over: the melody, and when something else sounds */
function work() {
  const bars = line.value?.bars ?? [],
    other = info.played?.[1] ?? info.second ?? [];
  return {
    id: card.value!.id,
    solo: info.solo,
    band: [...(info.band ?? []).map((n) => n[1]), ...other.map((n) => n[0])],
    bars: bars.length ? bars : Array.from({ length: Math.ceil(info.end / 4) }, (_, i) => i * 4),
    beat: info.beat,
    end: info.end,
    sec,
    rate: rate.value,
  };
}
/** Every four bars, a phrase */
function phrases(): number[] {
  const bars = line.value?.bars ?? [],
    all = bars.length ? bars : Array.from({ length: Math.ceil(info.end / 4) }, (_, i) => i * 4);
  return all.filter((_, i) => i % 4 === 0).map((q) => map.sec(q));
}
/** the points that are seen, which go after the ones there are */
let shown = 0,
  told = '';
function tell(points: number, along: number) {
  const s = String(Math.round(points));
  if (sum.value && told !== s) sum.value.textContent = told = s;
  if (bar.value) bar.value.style.transform = `scaleX(${along.toFixed(3)})`;
}
/** They are always the same functions: with others in each picture, the score would be made again each time */
const sec = (q: number) => map.sec(q),
  laneAt = (lane: number) => road!.spot(lane).x;
/** `when`: seconds of the recording; without an end, of the player */
async function play(when: number) {
  const turn = endless?.at(when),
    at = endless ? Math.max(0, endless.sec(when)) : when,
    speed = turn?.rate ?? rate.value,
    beats = pulse,
    next = beats.findIndex((b) => b >= at - 1e-3),
    i = Math.max(0, Math.min(next, beats.length - 2)),
    beat = Math.min(1.2, Math.max(0.3, (beats[i + 1] - beats[i]) / speed)),
    n = Math.max(4, Math.ceil(AHEAD / beat));
  from = when;
  first = turn?.n ?? 0;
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
        ? endless && {
            from: 0,
            to: map.sec(info.end),
            rate: endless.turn(first + k).rate,
            count: [],
            accents: 1,
            countLength: 0,
            tail: Math.min(1, Math.max(0.3, e.duration - map.sec(info.end) - 0.05)),
            clicks: card.value?.alone ? beats.map((b) => ({ at: b, strong: false, soft: true })) : [],
          }
        : {
            from: at,
            to: map.sec(info.end),
            rate: speed,
            count: Array.from({ length: n }, (_, j) => j * beat),
            accents: n,
            countLength: n * beat,
            tail: endless
              ? Math.min(1, Math.max(0.3, e.duration - map.sec(info.end) - 0.05))
              : Math.max(played.value ? 0.9 : 0.3, (e.duration - map.sec(info.end)) / rate.value - 0.05),
            // With nobody else, what gets away would leave nothing to go by
            clicks: card.value?.alone
              ? beats.filter((b) => b >= at - 1e-3).map((b) => ({ at: b, strong: false, soft: true }))
              : [],
          },
    speed !== 1,
  );
  if (!alive || !e.log[0]) return;
  hurry();
  count = { beat, n };
  if (played.value) listen(at);
  prev = 0;
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(tick);
}
/** Without an end, each turn goes a little faster. What that needs is got ready while it is counted in, and only if it is there: the music does not wait for it */
function hurry() {
  const s = endless;
  if (!s || s.quick || !e.canStretch) return;
  e.prepare().then(
    () => (s.quick = true),
    (x) => console.warn('It will not go faster:', x),
  );
}
let count = { beat: 0.5, n: 4 },
  /** the turn in which it began to play */ first = 0;
/** Whoever has set the speaker is believed, and nothing here corrects it: only what the microphone takes is still found out, the first time that it is used */
const settled = () => speaker.value.delay !== null && (!played.value || settings.micTakes !== null);

/* ── With the instrument ── */
const ear = new Ear(),
  /** what is heard: a semitone, or 0 */ hears = ref(0);
let fades = 0,
  /** what the speaker and the microphone take, over what was believed; it is seen in the playing */ known = 0;
/** seconds that a note may take to be known */
const WAIT = 0.25;
/** The notes that are still to come, from a second of the recording, are waited for by the microphone */
function listen(at: number) {
  const base = known,
    late = e.lag + (settings.micTakes ?? ear.latency) + base,
    of = run.gems.flatMap((g, i) => {
      if (g.is !== 'coming' || g.at < at - 0.05) return [];
      const when = (s: number) => e.log[0].play + (s - at) / rate.value + late,
        next = run.gems[i + 1]?.at ?? Infinity;
      return [
        { g, t0: when(g.at), t1: when(g.end > g.at ? g.end : Math.min(next, g.at + 0.6)), midi: g.midi },
      ];
    }),
    seen = (l: Caught[], note: number, shift: number) => {
      if (is.value !== 'playing') return;
      if (known !== base + shift) {
        // What sounded on time was heard late, and nothing was missed
        known = base + shift;
        run.wait = WAIT + Math.max(0, known);
        run.back();
      }
      for (const h of l) {
        const { g, t0 } = of[h.i];
        if (h.on) strike(g, g.at + (h.at - t0 - (known - base)) * rate.value);
        else {
          run.lift(g.lane);
          road!.release(g.lane);
        }
      }
      // It would blink between two notes
      clearTimeout(fades);
      fades = window.setTimeout(() => (hears.value = note), note ? 50 : 350);
    };
  hears.value = 0;
  ear.expect(
    of.map(({ t0, t1, midi }) => ({ t0, t1, midi })),
    12 * Math.log2(settings.a4 / 440),
    !settled(),
    seen,
  );
}
/** A note has sounded, at a moment of the recording: it is as if a finger had come down on it, and gone up again if it is short */
function strike(g: Gem, at: number) {
  const x = run.strike(g, at);
  if (!x) return;
  road!.press(g.lane);
  crushed(x);
  if (g.end <= g.at) setTimeout(() => run.down.has(g.lane) || road?.release(g.lane), 150);
}
const heardName = computed(() =>
  hears.value ? tone(NOTES[(((hears.value + (instrument.value.transpose ?? 0)) % 12) + 12) % 12]) : '',
);
/** Second of the recording that is heard at a moment of the page; without an end, of the player */
function heard(ms: number): number {
  const w = e.where(),
    ago = (performance.now() - ms) / 1000;
  if (endless)
    return w.state === 'count'
      ? from - (w.ahead ?? 0) - ago
      : endless.time(first + w.pass, w.media) - (w.state === 'done' ? 0 : ago);
  return w.state === 'count' ? from - ((w.ahead ?? 0) + ago) * w.rate : w.media - ago * w.rate;
}
function tick(ms: number) {
  if (is.value !== 'playing') return;
  raf = requestAnimationFrame(tick);
  // The moment of the picture, and not the one in which its turn has come: that one trembles
  const now = heard(ms),
    dt = Math.min(0.05, prev ? (ms - prev) / 1000 : 0),
    w = e.where();
  prev = ms;
  left.value = w.state === 'count' ? Math.max(0, count.n - Math.max(0, w.beat)) : 0;
  const row = run.streak;
  const got = run.pass(now);
  if (got.length) {
    // The tune is silent when a note of its own is missed, and not a beat
    if (got.some((g) => !g.beat)) sing(false);
    tally.value?.lost(row);
  }
  if (endless) survive(now, got.length > 0);
  shown =
    Math.abs(run.score - shown) < 1 ? run.score : shown + (run.score - shown) * (1 - Math.exp(-dt * 11));
  const media = endless ? endless.sec(now) : now;
  tell(shown, Math.min(1, Math.max(0, media / map.sec(info.end))));
  streak.value = run.streak;
  stars.value = starsOf(run.share);
  for (const n of run.told()) {
    tally.value?.tell(n, (lane) => road!.spot(lane));
    if (n.is === 'level') {
      level.value = n.level;
    }
    if (n.is === 'phrase' && endless?.whole(run.phrases[n.n].from)) lives.value = endless.lives;
    if (n.is === 'whole') {
      road!.whole(n.gem.lane, n.gem);
      if (played.value) road!.release(n.gem.lane);
    } else road!.cheer();
  }
  tally.value?.move();
  road!.draw(run, now, beats, dt);
  roll.value?.move(media);
  if (w.state === 'done' || (endless && !endless.lives)) void end();
}
async function end() {
  const until = is.value === 'paused' ? stopped : heard(performance.now());
  e.stop();
  cancelAnimationFrame(raf);
  const r = { ...run.result(), ...(endless && { level: endless.level, stars: starsAt(endless.level) }) },
    old = best.value;
  record.value = !!old && (endless ? r.level! > (old.level ?? 0) : r.score > old.score);
  lasted.value = endless ? until : 0;
  if (played.value && ear.on) {
    const lag = e.lag;
    void ear
      .loop()
      .then((x) => x.clear && timeSpeaker(x.delay, lag, ear.latency, speaker.value.delay !== null))
      .catch(() => {});
  }
  result.value = r;
  is.value = 'end';
  road!.bow(r.stars);
  prev = 0;
  raf = requestAnimationFrame(after);
  void didIf('game');
  await keepGame(`${card.value!.id}:${way.value.id}`, r);
}
/** The theatre goes on for a while after the end */
function after(ms: number) {
  if (is.value !== 'end' || !road) return;
  const dt = Math.min(0.05, prev ? (ms - prev) / 1000 : 0);
  prev = ms;
  road.draw(run, (endless ? lasted.value : map.sec(info.end)) + 9, [], dt);
  raf = requestAnimationFrame(after);
}
let stopped = 0;
function pause() {
  if (is.value !== 'playing') return false;
  // It goes on from a little before, so that there is time to get in; what was hit stays hit
  stopped = Math.max(0, Math.min(heard(performance.now()), endless ? Infinity : map.sec(info.end) - 1));
  e.stop();
  cancelAnimationFrame(raf);
  is.value = 'paused';
  return true;
}
async function resume() {
  void e.unlock();
  if (gone.value) {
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
  crushed(x);
  if (settings.buzz && typeof id === 'number') navigator.vibrate?.(x.exact ? 14 : 7);
}
function crushed(x: NonNullable<ReturnType<Run['tap']>>) {
  road!.burst(x.gem.lane, x.gem, x.exact);
  // There are too many beats to say something of each one: only what helps to get the next one
  if (!x.gem.beat || x.how === 'early' || x.how === 'late')
    tally.value?.word(road!.spot(x.gem.lane), x.how, x.points);
  if (!x.gem.beat) stave.value?.hit(x.gem);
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
  if (played.value) return;
  const r = canvas.value!.getBoundingClientRect();
  down(x.pointerId, road!.lane(x.clientX - r.left), x.timeStamp);
};
function key(x: KeyboardEvent) {
  if (x.repeat || x.ctrlKey || x.metaKey || x.altKey) return;
  if (x.key === 'Escape' && pause()) return x.preventDefault();
  if (is.value !== 'playing' || played.value) return;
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
  const u = road.under();
  under.value = { ...u, tall: Math.max(0, wide.value.clientHeight - u.top - 8) };
  if (is.value === 'paused') road.draw(run, stopped, beats, 0);
}
const ro = new ResizeObserver(size);
function fit() {
  ro.disconnect();
  ro.observe(wide.value!);
  if (hud.value) ro.observe(hud.value);
  size();
}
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
/** The name of a note, as the score writes it for the instrument at hand */
let written = new Map<Gem, number>();
const named = (g: Gem) => {
  const m = g.midi + (instrument.value.transpose ?? 0),
    y = written.get(g.of ?? g);
  return tone(y === undefined ? NOTES[((m % 12) + 12) % 12] : spelt(y, m));
};
/** The road, in its theatre if there is a graphics card and it is wanted. -> false if nobody is there any more */
async function stage(): Promise<boolean> {
  const plan = [card.value!.id, way.value.id, settings.theatre, settings.hall].join(' ');
  begun.value++;
  await nextTick();
  if (!alive) return false;
  // Another theatre each time is a lot for a tablet, that may not have done with the one before
  if (road && deep.value && laid === plan && canvas.value === road.el && !gone.value) {
    road.lines((line.value?.bars ?? []).map(sec));
    road.rewind();
    fit();
    return true;
  }
  laid = plan;
  gone.value = false;
  road?.end();
  road = null;
  again.value++;
  await nextTick();
  if (!alive) return false;
  const look: Look = {
    lanes: way.value.lanes,
    palette: card.value!.palette,
    name: way.value.lanes === 1 ? undefined : named,
    keys: fine && way.value.lanes > 1 && !played.value ? keys.value.map((k) => k.toUpperCase()) : undefined,
    calm,
  };
  deep.value = false;
  const flat = async () => {
    road?.end();
    road = null;
    again.value++;
    await nextTick();
  };
  if (settings.theatre && !(window as unknown as { __flat?: boolean }).__flat)
    try {
      const { Hall } = await import('../ui/rain/hall');
      road = await Hall.open(
        canvas.value!,
        look,
        cast(),
        (line.value?.bars ?? []).map((q) => map.sec(q)),
        settings.hall,
        // Who asked for few details in everything does not begin with all of them
        settings.quality === 'low' ? Math.max(2, settings.rung) : settings.rung,
        (r) => (settings.rung = r),
        lost,
      );
      deep.value = true;
      if (alive) {
        fit();
        if (!(await road.warm(most, beats)) && alive) {
          console.warn('The theatre is too much for this device');
          deep.value = false;
          await flat();
        }
      }
    } catch (x) {
      console.warn('The road is drawn flat:', x);
      deep.value = false;
      await flat();
    }
  if (!alive) {
    road?.end();
    return false;
  }
  road ??= new (await import('../ui/rain/flat')).Flat(canvas.value!, look);
  fit();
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
/** How the theatre is drawn */
const HALLS = [
  ['auto', 'Automatic', 'It is tried on this device, and has as much detail as it goes smoothly with'],
  ['moving', 'It goes by', 'The hall goes by as you play: for a device with a good graphics card'],
  ['still', 'It stands still', 'Only the notes move: the lightest one, for tablets and old phones'],
] as const;
const guard = () => pause(),
  canBuzz = !fine && 'vibrate' in navigator;
onMounted(() => {
  guards.add(guard);
  window.addEventListener('keydown', key);
  window.addEventListener('keyup', keyUp);
  document.addEventListener('visibilitychange', hidden);
  e.onInterrupt = () => pause();
});
onBeforeUnmount(() => {
  alive = false;
  hush(false);
  clearTimeout(fades);
  ear.close();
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
/** What is left for one more star */
const short = computed(() => {
  const r = result.value,
    n = game.value?.gems.length ?? 0,
    to = r && [0.5, 0.8, 0.95][r.stars];
  return r && to && !r.level ? Math.ceil(to * n - 1e-9) - game.value!.hits : 0;
});
const harder = computed(() => (played.value ? undefined : WAYS[WAYS.indexOf(way.value) + 1]));
function step() {
  way.value = harder.value!;
  void start();
}
const praise = computed(() =>
  !result.value
    ? ''
    : result.value.level
      ? t('Level {0}', result.value.level)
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
            v-for="w in ways"
            :key="w.id"
            class="panel press"
            :aria-pressed="w === way"
            @click="way = w"
          >
            <span class="ln" aria-hidden="true"
              ><Icon v-if="w === PLAY" name="mic" :size="32" /><template v-else
                ><i v-for="k in w.lanes" :key="k" /></template></span
            ><span class="grow"
              ><b>{{ t(w.name) }}</b
              ><small>{{ t(w.says) }}</small></span
            ><Stars v-if="scoreOf(card.id, w.id)" :n="scoreOf(card.id, w.id)!.stars" :size="20" />
          </button>
        </div>
        <p v-if="played" class="dim">
          {{
            t(
              'The less the microphone hears of the band, the better it hears you: headphones are ideal, or the speaker far away and you close by. When it is not sure of a note, it does not count it.',
            )
          }}
        </p>
        <p v-if="deaf" class="bad" role="alert">{{ t(deaf) }}</p>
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
            v-model="settings.stave"
            :label="t('Each note, on the stave')"
            :note="t('Under the keys, where it is written, as you hit it')"
          /><Toggle
            v-model="settings.theatre"
            :label="t('The theatre')"
            :note="t('Without it, only the road is drawn')"
          />
          <div v-if="settings.theatre" class="hl" role="group" :aria-label="t('The theatre')">
            <button
              v-for="[k, n] in HALLS"
              :key="k"
              class="chip"
              :aria-pressed="settings.hall === k"
              @click="
                settings.hall = k;
                settings.rung = 0;
              "
            >
              {{ t(n) }}
            </button>
            <small>{{ t(HALLS.find((h) => h[0] === settings.hall)![2]) }}</small>
          </div>
          <Toggle v-model="settings.applause" :label="t('Music and applause at the end')" /><Toggle
            v-if="canBuzz"
            v-model="settings.buzz"
            :label="t('Vibration')"
          />
        </div>
        <button class="btn soft" @click="fitting = true">
          <Icon name="speaker" />{{ t('Speaker') }}: {{ t(speaker.name) }}
        </button>
        <Faint />
        <button class="btn main big go" @click="start"><Icon name="play" :size="28" />{{ t('Play') }}</button>
        <p v-if="best" class="dim ct">
          {{
            best.level
              ? t('Your record: level {0}, and {1} points', best.level, best.score)
              : t('Your record: {0} points, {1}% of the notes', best.score, Math.round(best.hit * 100))
          }}
        </p>
      </template>
    </div>
  </div>
  <div v-else class="stage">
    <div v-if="!deep" class="sky" aria-hidden="true"><Cover :card="card!" wide /></div>
    <div ref="wide" class="road" :class="{ dim: is !== 'playing' && is !== 'end' }">
      <canvas
        v-show="!gone"
        :key="again"
        ref="canvas"
        :aria-label="played ? card!.title : t('Tap here')"
        role="img"
        @pointerdown.prevent="touch"
        @pointerup="up($event.pointerId)"
        @pointercancel="up($event.pointerId)"
        @pointerleave="up($event.pointerId)"
        @contextmenu.prevent
      />
    </div>
    <div
      v-show="is !== 'end'"
      ref="hud"
      class="hud"
      :class="{ dim: is !== 'playing', scored: settings.roll && line }"
    >
      <button class="btn round soft" :aria-label="t('Pause')" @click="pause() || back()">
        <Icon :name="is === 'playing' ? 'pause' : 'back'" />
      </button>
      <div class="ti" :class="{ hears: played }">
        <b v-if="played"
          ><Icon name="mic" :size="20" />{{ heardName ? t('I hear {0}', heardName) : t('I am listening') }}</b
        ><b v-else>{{ level ? t('Level {0}', level) : card!.title }}</b
        ><i><i ref="bar" style="transform: scaleX(0)" /></i>
      </div>
      <div class="sc num" aria-hidden="true">
        <b ref="sum">0</b
        ><span v-if="level" class="lf"
          ><i>{{ level }}</i
          ><Hearts :n="lives" :of="LIVES" /></span
        ><Stars v-else :n="stars" :size="19" />
      </div>
      <Roll
        v-if="settings.roll && line && page"
        ref="roll"
        :key="`${card!.id} ${begun}`"
        class="rl"
        :line="line"
        :run="page"
        :sec="sec"
      />
    </div>
    <p v-if="is === 'playing' && left" class="cd num" aria-hidden="true">{{ left <= 4 ? left : '' }}</p>
    <Stave
      v-if="settings.stave && line && game && under && is !== 'loading'"
      v-show="is === 'playing'"
      ref="stave"
      :key="`s${card!.id} ${begun}`"
      v-bind="under"
      :line="line"
      :run="game"
      :sec="sec"
      :at="laneAt"
      :name="named"
    />
    <Tally v-if="is === 'playing'" ref="tally" :streak="streak" :top="top" :single="way.lanes === 1" />
    <Finale
      v-if="is === 'end' && result && game"
      :e="e"
      :run="game"
      :stars="result.stars"
      :praise="praise"
      :record="record"
      :calm="calm"
      @star="road?.cheer()"
      ><p v-if="result.level" class="nx">
        {{ t('You held out for {0}', mmss(lasted)) }}
      </p>
      <p v-if="short > 0" class="nx">
        {{
          short === 1
            ? t('One more note, and you have another star')
            : t('{0} more notes, and you have another star', short)
        }}
      </p>
      <button class="btn main" @click="start"><Icon name="play" />{{ t('Again') }}</button
      ><button v-if="harder && result.stars >= 2" class="btn soft" @click="step">
        {{ t('Harder: {0}', t(harder.name)) }}</button
      ><button class="btn soft half" @click="go({ piece: card!.id, hero: null })">
        <Icon name="music" />{{ t('Play it on the stand') }}</button
      ><button class="btn soft half" @click="back()">{{ t('Another one') }}</button></Finale
    >
    <div v-else-if="is !== 'playing'" class="box" role="dialog" aria-modal="true">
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
        ><button v-if="level" class="btn soft" @click="end">{{ t('Finish here') }}</button
        ><button class="btn soft" @click="start">{{ t('From the beginning') }}</button><Overall /><button
          class="btn quiet"
          @click="back()"
        >
          {{ t('Leave') }}
        </button></template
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
  .hud.scored .ti:not(.hears) {
    display: none;
  }
}
.op {
  padding: 4px 18px;
}
.hl {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 2px 0 12px;
}
.hl small {
  flex: 1 0 100%;
}
.hud .btn {
  pointer-events: auto;
  background: #07161cb3 !important;
  color: var(--snow) !important;
  box-shadow: none !important;
}
.lf {
  display: flex;
  align-items: center;
  gap: 6px;
}
/* The level is where the title was, but for lying down, where there is no title */
.lf > i {
  display: none;
  font: 800 19px/1 var(--display);
}
@media (max-height: 460px) {
  .lf > i {
    display: block;
  }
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
.ti b svg {
  margin-right: 6px;
  vertical-align: -4px;
}
.bad {
  color: var(--amber);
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
  will-change: transform;
}
.sc {
  text-align: right;
}
.sc b {
  font: 800 27px/1 var(--display);
}
.sc :deep(.s) {
  display: flex;
  justify-content: flex-end;
  gap: 1px;
  margin-top: 4px;
}
.cd {
  position: absolute;
  left: 0;
  right: 0;
  top: 42%;
  text-shadow: 0 4px 24px #000c;
  text-align: center;
  pointer-events: none;
  font: 800 92px/1 var(--display);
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
.nx {
  margin: 0;
  text-align: center;
  color: #ffd777;
  font-weight: 700;
}
</style>
