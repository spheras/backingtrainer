<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue';
import { engine } from '../audio/engine';
import { voice } from '../audio/voice';
import cloth from '../assets/cloth.webp';
import wood from '../assets/floor.webp';
import { useBusy } from '../core/awake';
import { folk } from '../core/catalog';
import { phrasedBy, pieceFiles, pieceInfo, pieceScore } from '../core/content';
import { keepGame, playable, scoreOf } from '../core/games';
import { starsOf, type Best } from '../core/hero';
import { t } from '../core/i18n';
import { back, go, guards, route } from '../core/nav';
import { kids, pieces, profile, settings, speaker } from '../core/state';
import { mmss, TimeMap } from '../core/time';
import type { PieceCard, PieceInfo } from '../core/types';
import {
  akin,
  Floor,
  passing,
  Round,
  same,
  stretches,
  tear,
  WAYS,
  type Is as Place,
  type Scrap,
  type Way,
} from '../core/wind';
import Icon from '../ui/Icon.vue';
import Pick from '../ui/Pick.vue';
import Stars from '../ui/Stars.vue';
import Toggle from '../ui/Toggle.vue';
import Glued from '../ui/wind/Glued.vue';
import { columns, layPage, openPage, type Opened, type Page } from '../ui/wind/page';
import type { Painter } from '../ui/wind/painter';
import { leastOf, planOf, Room, widthOf, type Hand, type Moment, type Plan } from '../ui/wind/room';
import { Rustle } from '../ui/wind/sounds';
import { stuff } from '../ui/wind/stuff';
/** A work sounds and never stops. Its page is on the floor, in pieces, and the one that sounds has to be found. See docs/design/games.md. */
type State = 'choose' | 'door' | 'loading' | 'playing' | 'paused' | 'end' | 'failed';
/** Works to begin with: slow, short, and with pieces that nobody takes one for another. The songs, for children. */
const FIRST = [
    'emperor-hymn',
    'scarborough-fair',
    'amazing-grace',
    'sakura',
    'swan-lake-theme',
    'canon-easy',
  ],
  FIRST_KIDS = ['oda-alegria', 'martinillo', 'si-fuera-pajaro', 'first-noel'];
const card = shallowRef<PieceCard | null>(
    pieces.value.find((c) => c.id === route.wind && playable(c)) ?? null,
  ),
  is = ref<State>(card.value ? 'door' : 'choose'),
  progress = ref(0),
  says = ref(''),
  hands = shallowRef<Hand[]>([]),
  plan = shallowRef<Plan>(),
  page = shallowRef<Page>(),
  /** how each piece of the page ended */ leaf = shallowRef<Place[]>([]),
  round = shallowRef<Round>(),
  first = shallowRef<Best>(),
  /** the gaps were tried again */ mended = ref(false),
  /** where the example puts its finger */ finger = shallowRef<Hand>(),
  wide = ref<HTMLElement>(),
  canvas = ref<HTMLCanvasElement>(),
  /** another canvas, if the first one was no use */ again = ref(0),
  /** at the end, the piece that sounds */ listening = ref(-1);
const id = (w: Way) => `wind-${w.id}`,
  mine = () =>
    Object.entries(profile.value?.games ?? {}).flatMap(([k, x]) => {
      const w = WAYS.find((y) => k.endsWith(`:${id(y)}`));
      return w ? [{ w, x }] : [];
    }),
  /** nobody has played it yet here */ fresh = computed(() => !mine().length),
  /** where one was the last time */ usual = () => mine().sort((a, b) => b.x.at - a.x.at)[0]?.w ?? WAYS[0],
  way = shallowRef<Way>(usual()),
  best = computed(() => (card.value ? scoreOf(card.value.id, id(way.value)) : undefined)),
  won = (c: PieceCard) => Math.max(0, ...WAYS.map((w) => scoreOf(c.id, id(w))?.stars ?? 0)),
  e = engine();

/* ── What a game needs ── */
let info: PieceInfo,
  map: TimeMap,
  opened: Opened,
  scraps: Scrap[] = [],
  strangers: Scrap[] = [],
  other: { card: PieceCard; page: Page } | null = null,
  floor: Floor,
  room: Room | null = null,
  rustle: Rustle | null = null,
  runs: { from: number; to: number }[] = [],
  ready: { card: string; way: Way } | null = null,
  raf = 0,
  prev = 0,
  alive = true;
const LOUD = 0.86,
  /** seconds in which the page is seen whole, before the wind and the music */ LEAD = 3.4,
  /** and of those, the ones that it takes the pieces to fall */ FALL = 2.3,
  /** without a page to tear */ SHORT = 1.7,
  /** between two gaps */ BREATH = 0.8;
const still = matchMedia('(prefers-reduced-motion: reduce)'),
  calm = () => still.matches || !settings.breeze,
  light = () => getComputedStyle(document.documentElement).colorScheme.includes('light'),
  edge = (k: string) => parseFloat(getComputedStyle(wide.value!).getPropertyValue(`padding-${k}`)) || 0,
  edges = () => ({ top: edge('top'), right: edge('right'), bottom: edge('bottom'), left: edge('left') });
const dpr = () => Math.min(settings.quality === 'low' ? 1 : 2, devicePixelRatio || 1);

/** A few pieces of another work, that could be of this one. Without them it can be played all the same. */
async function strange(): Promise<void> {
  strangers = [];
  other = null;
  const me = card.value!,
    kin = (a: string, b: string) => a.split(/[-:]/)[0] === b.split(/[-:]/)[0],
    l = pieces.value
      .filter((c) => playable(c) && !kin(c.id, me.id) && c.duration < 240 && (!kids.value || c.kids))
      .sort((a, b) => akin(b, me) - akin(a, me))
      .slice(0, 8),
    c = l[Math.floor(Math.random() * l.length)];
  if (!c) return;
  try {
    const [i, score] = await Promise.all([pieceInfo(c), pieceScore(c)]),
      m = new TimeMap(i.map.q, i.map.t),
      o = await openPage(c, score, i.beat),
      // So many bars as in this one, whatever they last
      size = scraps.map((s) => s.to - s.from + 1).sort((a, b) => a - b)[scraps.length >> 1],
      all = tear(o.parsed.bars, i.solo, (q) => m.sec(q), { bars: size, secs: 0 }),
      few = passing(all, scraps);
    if (few.length) {
      other = { card: c, page: await layPage(o, all, Math.min(2, all.length)) };
      strangers = few;
    }
  } catch {
    /* it is only to make it harder */
  }
}
async function load() {
  const c = card.value!;
  progress.value = 0;
  info = await pieceInfo(c);
  const f = await pieceFiles(c, (p) => (progress.value = p * 0.5));
  if (!alive) return;
  map = new TimeMap(info.map.q, info.map.t);
  opened = await openPage(c, f.score.slice(0), info.beat);
  scraps = tear(opened.parsed.bars, info.solo, (q) => map.sec(q), way.value);
  if (!alive) return;
  if (ready?.card !== c.id) {
    await e.load(f.backing, f.solo, info.duration);
    if (!alive) return;
    if (!f.solo) {
      const x = await voice(
        await phrasedBy(c, info.played?.[0] ?? info.solo),
        (q) => map.sec(q),
        e.ctx,
        info.duration,
        (p) => (progress.value = 0.5 + p * 0.4),
      );
      if (!alive) return;
      await e.join(x);
    }
  }
  progress.value = 0.92;
  await strange();
  ready = { card: c.id, way: way.value };
}
/** The graphics card, or a flat canvas if there is none. A canvas that was asked for one thing does not serve for the other. */
async function brush(): Promise<Painter> {
  const s = await stuff();
  if (!(window as unknown as { __flat?: boolean }).__flat)
    try {
      return new (await import('../ui/wind/gl')).Gl(canvas.value!, s);
    } catch (x) {
      console.warn('The room is drawn flat:', x);
      again.value++;
      await nextTick();
    }
  return new (await import('../ui/wind/flat')).Flat(canvas.value!, s);
}
/** The room, with what is on the page. A canvas that was used once is not used again: its card may have let go of it. */
async function furnish(): Promise<boolean> {
  room?.end();
  room = null;
  again.value++;
  await nextTick();
  const p = await brush();
  if (!alive) {
    p.end();
    return false;
  }
  const x = (room = new Room(p, {
    morning: light(),
    calm: calm(),
    title: card.value!.title,
    under: t(folk(card.value!) ? card.value!.subtitle : card.value!.composer),
  }));
  x.changed = () => (hands.value = x.hands);
  x.lands = (glued) => (glued ? rustle?.stick() : rustle?.settle());
  slowed = gone = false;
  await lay();
  return alive && !!room;
}
/** The graphics card may be taken away at any moment: when the tablet sleeps, or another app wants it. One goes on from the pause, in a new room. */
let gone = false;
function lost() {
  if (!room || is.value === 'end') return;
  gone = true;
  pause();
}
let laying = 0;
/** Everything in its place for the screen there is. It is done again when it is turned, and the music goes on meanwhile. */
async function lay() {
  const n = ++laying,
    el = wide.value;
  if (!el || !room) return;
  const w = el.clientWidth,
    h = el.clientHeight,
    px = widthOf(w, h, edges()),
    cols = columns(opened, scraps, px, leastOf(w, h)),
    p = page.value?.cols === cols && laidFor === scraps ? page.value : await layPage(opened, scraps, cols);
  if (n !== laying || !alive || !room) return;
  laidFor = scraps;
  page.value = p;
  plan.value = planOf(p, w, h, edges());
  const placed = round.value!.is.flatMap((x, i) => (x === 'given' || x === 'glued' ? i : []));
  await room.lay(
    p,
    scraps,
    plan.value,
    room.detail && slowed ? room.detail : dpr(),
    way.value.floor,
    other?.page ?? null,
    placed,
  );
}
let laidFor: Scrap[] | null = null,
  slowed = false;

/* ── The game ── */
/** The example: the first piece goes to its place by itself, and the second one ends up stirring */
let example = false,
  teach = -1,
  help = -1,
  torn = true,
  told = { lost: 0, wait: 0 },
  sayTill = 0,
  shown: Scrap | null = null;
function say(text: string, seconds = 0) {
  says.value = text;
  sayTill = seconds ? performance.now() + seconds * 1000 : 0;
}
async function start(show = false, gaps?: number[]) {
  void e.unlock();
  e.stop();
  cancelAnimationFrame(raf);
  room?.end();
  room = null;
  listening.value = -1;
  finger.value = undefined;
  is.value = 'loading';
  say('');
  await nextTick();
  try {
    if (ready?.card !== card.value!.id || ready.way !== way.value) await load();
    if (!alive) return;
    const r = (round.value = new Round(scraps, way.value, gaps));
    if (!gaps) {
      mended.value = false;
      first.value = undefined;
      leaf.value = [];
    } else for (const [i, x] of leaf.value.entries()) if (x === 'lost') r.is[i] = 'coming';
    example = !gaps && (show || fresh.value);
    teach = help = -1;
    if (example) {
      const l = r.is.flatMap((x, i) => (x === 'coming' ? i : []));
      [teach = -1, help = -1] = l;
    }
    told = { lost: 0, wait: 0 };
    rustle ??= new Rustle(e.ctx, e.output);
    rustle.on = settings.rustle;
    floor = new Floor(r, way.value, strangers);
    if (!(await furnish())) return;
    torn = !!gaps;
    if (!gaps) await room!.whole();
    // The first ones are cut before they are needed
    for (const s of scraps.filter((x) => r.is[x.i] === 'coming').slice(0, way.value.floor + 2))
      await room!.prepare(s);
    await play(
      gaps ? stretches(gaps, scraps.length) : [[0, scraps.length - 1]],
      gaps ? SHORT : calm() ? 2.4 : LEAD,
    );
    if (gaps) deal();
  } catch (x) {
    console.warn(x);
    if (alive) is.value = 'failed';
  }
  /* for the automatic checks */
  (window as unknown as { __wind: object }).__wind = {
    get round() {
      return round.value;
    },
    get floor() {
      return floor;
    },
    scraps,
    same,
    now: () => at(performance.now()),
    get room() {
      return room;
    },
    get strangers() {
      return strangers;
    },
  };
}
/** The stretches of the page that are going to sound, one after another */
async function play(l: [from: number, to: number][], lead: number, from?: number) {
  runs = l.map(([a, b], i) => ({
    from: !i && from !== undefined ? from : a ? scraps[a].at : 0,
    to: scraps[b].until,
  }));
  e.delay = speaker.value.delay;
  e.tuning = settings.a4 / 440;
  e.volume('band', Math.min(0.7, Math.max(0.3, settings.volBand)));
  e.volume('solo', LOUD);
  is.value = 'playing';
  await e.start((n) => {
    const r = runs[n];
    if (!r) return null;
    const end = n === runs.length - 1;
    return {
      ...r,
      rate: 1,
      count: [],
      accents: 1,
      countLength: n ? BREATH : lead,
      // What was sounding last can still be looked for a moment
      tail: end ? Math.max(2.7, e.duration - r.to - 0.05) : 0.3,
      clicks: [],
    };
  }, false);
  prev = 0;
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(tick);
}
/** Second of the recording that is heard at a moment of the page; before the music, how many seconds are left for it, under 0 */
function at(ms: number): number {
  const w = e.when(ms),
    run = w && runs[w.pass];
  if (!run) return -9;
  const pace = e.log[w.pass]?.rate ?? 1;
  return w.pass || w.at >= 0 || run.from > 0 ? run.from + w.at * pace : w.at;
}
function deal() {
  const { come, go: off } = floor.fill();
  for (const s of off) room?.leave(s, Math.random() * 0.3);
  come.forEach((s, i) => void room?.arrive(s, -1, false, undefined, i * 0.18));
  // And the next ones, cut while there is time
  const next = scraps.find((s) => round.value!.is[s.i] === 'coming' && !floor.on.has(s));
  if (next) setTimeout(() => void room?.prepare(next).catch(() => {}), 700);
}
function rip() {
  torn = true;
  rustle?.tear();
  rustle?.wind(1);
  const { come } = floor.fill(),
    stay = new Set(round.value!.is.flatMap((x, i) => (x === 'given' ? i : [])));
  room!.tear(come, stay);
  if (example) say(t('The wind has torn the page. The music will not wait for it.'));
}
/** Puts a piece in a place of the page */
function put(s: Scrap, slot: number, soon: boolean, tick = true) {
  const real = scraps[slot];
  room?.glue(s, slot, soon, tick);
  // Of two that sound the same, the one that is left on the floor is the other
  floor.take(floor.on.has(real) ? real : s);
  rustle?.lift();
}
function touch(s: Scrap, ms: number) {
  if (is.value !== 'playing' || !torn || !floor.on.has(s)) return;
  const now = at(ms),
    r = round.value!,
    was = r.sounding(now),
    x = r.touch(s, now);
  /* for the automatic checks */
  ((window as unknown as { __touches?: object[] }).__touches ??= []).push({
    is: x.is,
    slot: x.is === 'glued' ? x.at : -1,
    now,
    was,
  });
  if (x.is === 'glued') {
    put(s, x.at, x.soon);
    if (x.at === teach) finish();
    else if (x.at === help) {
      help = -1;
      say(t('That was the one. Now, on your own.'), 3);
    } else say('');
    deal();
  } else if (x.is === 'wrong') {
    rustle?.no();
    if (x.stranger) {
      say(t('That one is from another work: {0}', other?.card.title ?? ''), 2.6);
      floor.take(s);
      room?.leave(s);
      deal();
    } else {
      room?.shake(s);
      say(t('Not that one. Keep listening.'), 1.6);
    }
  } else if (told.wait++ < 2) {
    room?.shake(s);
    say(t('Its moment has not come yet'), 1.6);
  }
}
/** The example is over */
function finish() {
  finger.value = undefined;
  shown = null;
  teach = -1;
  if (help >= 0) say(t('Now you: which piece is sounding?'));
}
const lying = (i: number) =>
  [...floor.on].find((s) => s === scraps[i]) ?? [...floor.on].find((s) => same(s, scraps[i])) ?? null;
let moment: Moment = { k: -1, q: 0, upto: 0, along: 0, open: false, shown: null, stirs: null },
  frames: number[] = [];
function look(now: number) {
  const r = round.value!,
    k = now < 0 ? -1 : r.sounding(now),
    s = scraps[k],
    open = r.open(now),
    upto = s ? Math.min(1, Math.max(0, (now - s.at) / (s.until - s.at))) : 0;
  shown = null;
  let stirs: Scrap | null = null;
  if (s && teach > k && upto > 0.1 && says.value !== t('The beginning is already in its place. Listen.'))
    say(t('The beginning is already in its place. Listen.'));
  if (s && teach === k) {
    shown = lying(k);
    if (!says.value.startsWith(t('Listen: this is the piece that is sounding')))
      say(t('Listen: this is the piece that is sounding'));
    if (upto > 0.55 && shown && !finger.value) finger.value = hands.value.find((h) => h.scrap === shown);
    if (upto > 0.68 && shown) {
      r.give(k);
      put(shown, k, false);
      finish();
      deal();
    }
  } else if (help === k && s && upto > 0.5) stirs = lying(k);
  else if (way.value.helps && open.length) {
    const i = open[0],
      x = scraps[i];
    if (now > x.at + (x.until - x.at) * 0.85) stirs = lying(i);
  }
  moment = {
    k,
    q: map.pos(Math.max(0, now)),
    upto,
    along: Math.min(1, Math.max(0, now) / scraps[scraps.length - 1].until),
    open: r.is[k] === 'coming',
    shown,
    stirs,
  };
}
function tick(ms: number) {
  if (is.value !== 'playing' && is.value !== 'paused') return;
  raf = requestAnimationFrame(tick);
  const dt = prev ? (ms - prev) / 1000 : 0;
  prev = ms;
  if (!room) return;
  if (is.value === 'playing') {
    const now = at(performance.now()),
      r = round.value!;
    if (!torn && now > -FALL) rip();
    const lost = r.pass(now);
    for (const i of lost) {
      const s = lying(i);
      if (s) {
        // If another one that sounds the same is there, it is that one that goes: there will be a place for this one
        floor.take(s);
        room.leave(s);
      }
      if (i === help) help = -1;
      if (told.lost++ < 2) say(t('The wind has taken it. Listen to the next one.'), 2.6);
      else if (!sayTill) say('');
    }
    if (lost.length) {
      room.gust(0.9);
      rustle?.wind(0.8);
      deal();
    }
    look(now);
    if (sayTill && performance.now() > sayTill) {
      sayTill = 0;
      says.value = '';
    }
    if (e.where().state === 'done') return void end();
  }
  room.frame(moment, Math.min(0.05, dt));
  // A device that cannot keep up draws fewer pixels: the wind has to be smooth
  frames.push(dt);
  if (frames.length >= 50) {
    const mid = [...frames].sort((a, b) => a - b)[25];
    frames = [];
    if (mid > 0.026 && room.detail > 1) {
      slowed = true;
      room.size(plan.value!.w, plan.value!.h, Math.max(1, room.detail * 0.72));
    }
  }
}
async function end() {
  e.stop();
  cancelAnimationFrame(raf);
  const r = round.value!;
  r.pass(Infinity);
  leaf.value = r.is.map((x, i) => (x === 'given' && leaf.value[i] ? leaf.value[i] : x));
  const whole = leaf.value.filter((x) => x === 'glued' || x === 'given').length,
    stars = starsOf(r.share),
    was = first.value,
    b: Best = {
      score: Math.round((100 * whole) / leaf.value.length),
      hit: was?.hit ?? r.share,
      streak: Math.max(was?.streak ?? 0, r.longest),
      stars: was?.stars ?? stars,
      at: Date.now(),
    };
  mended.value = !!was;
  first.value = b;
  is.value = 'end';
  room?.end();
  room = null;
  hands.value = [];
  await keepGame(`${card.value!.id}:${id(way.value)}`, b);
}
function pause() {
  if (is.value !== 'playing') return false;
  const now = at(performance.now()),
    w = e.when(performance.now()),
    s = scraps[round.value!.sounding(now)];
  // It goes on from the beginning of the piece that was sounding, which is what one was listening to
  stopped = { run: w?.pass ?? 0, at: now < 0 || !s ? null : Math.max(s.at, runs[w?.pass ?? 0]?.from ?? 0) };
  e.stop();
  is.value = 'paused';
  return true;
}
let stopped: { run: number; at: number | null } = { run: 0, at: null };
async function resume() {
  const left = runs
    .slice(stopped.run)
    .map((r) => [scrapAt(r.from), scrapAt(r.to - 0.01)] as [number, number]);
  if (rustle) rustle.on = settings.rustle;
  if (gone) {
    is.value = 'loading';
    if (!(await furnish())) return;
    if (torn) for (const s of floor.on) void room!.arrive(s, -1, false, undefined, 0);
    else await room!.whole();
  } else if (room) room.looks.calm = calm();
  await play(left, stopped.at === null ? (torn ? SHORT : LEAD) : 0.9, stopped.at ?? undefined);
}
const scrapAt = (x: number) => round.value!.sounding(x);

/** The page that is left, for whatever width it is looked at with */
const onTable = (px: number, least: number) => layPage(opened, scraps, columns(opened, scraps, px, least));

/* ── Listening to the page, once it is over ── */
async function listen(i: number) {
  if (listening.value === i) return hush();
  await e.unlock();
  await play([[i, scraps.length - 1]], 0.05);
  cancelAnimationFrame(raf);
  is.value = 'end';
  listening.value = i;
  const follow = () => {
    if (listening.value < 0 || is.value !== 'end') return;
    if (e.where().state === 'done') return hush();
    listening.value = Math.max(i, round.value!.sounding(at(performance.now())));
    raf = requestAnimationFrame(follow);
  };
  raf = requestAnimationFrame(follow);
}
function hush() {
  e.stop();
  cancelAnimationFrame(raf);
  listening.value = -1;
}

/* ── Fingers and keys ── */
function key(x: KeyboardEvent) {
  if (x.repeat || x.ctrlKey || x.metaKey || x.altKey) return;
  if (x.key === 'Escape' && pause()) return x.preventDefault();
  const h = /^[1-9]$/.test(x.key) && hands.value.find((y) => y.spot === +x.key - 1);
  if (h) touch(h.scrap, x.timeStamp);
}
const fine = matchMedia('(hover: hover) and (pointer: fine)').matches,
  hidden = () => document.hidden && (pause() || (listening.value >= 0 && hush())),
  guard = () => pause();
let turning = 0;
const ro = new ResizeObserver(() => {
  clearTimeout(turning);
  turning = window.setTimeout(() => {
    const p = plan.value,
      el = wide.value;
    if (room && p && el && (el.clientWidth !== p.w || el.clientHeight !== p.h)) void lay();
  }, 160);
});
watch(wide, (el) => {
  ro.disconnect();
  if (el) ro.observe(el);
});
onMounted(() => {
  guards.add(guard);
  window.addEventListener('keydown', key);
  document.addEventListener('visibilitychange', hidden);
  e.onInterrupt = () => pause();
});
onBeforeUnmount(() => {
  alive = false;
  guards.delete(guard);
  ro.disconnect();
  clearTimeout(turning);
  cancelAnimationFrame(raf);
  window.removeEventListener('keydown', key);
  document.removeEventListener('visibilitychange', hidden);
  e.onInterrupt = () => {};
  e.unload();
  room?.end();
});
useBusy(() => is.value === 'playing');
const gaps = computed(() => leaf.value.flatMap((x, i) => (x === 'lost' ? i : []))),
  placed = computed(() => leaf.value.length - gaps.value.length),
  harder = computed(() => WAYS[WAYS.indexOf(way.value) + 1]);
function step() {
  way.value = harder.value;
  void start();
}
const words = computed(() => {
  const r = round.value;
  if (!r) return '';
  if (!gaps.value.length)
    return mended.value
      ? t('It took another try, and there are no gaps left.')
      : !r.wrong
        ? t('Every piece in time, and without touching a wrong one.')
        : r.wrong === 1
          ? t('Every piece in time. Once you touched another one.')
          : t('Every piece in time. {0} times you touched another one.', r.wrong);
  return placed.value * 2 < leaf.value.length
    ? t('The wind was quicker this time. Listen to the page from any gap, and try again.')
    : t('The wind took the others. Touch a gap to hear what was there.');
});
const choose = (c: PieceCard) => void go({ wind: c.id });
</script>
<template>
  <div v-if="is === 'choose' || is === 'door'" class="screen">
    <div class="mid wi">
      <header>
        <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
        <h1>{{ card ? card.title : t('The score in the wind') }}</h1>
      </header>
      <template v-if="!card">
        <p class="dim">
          {{
            t(
              'A work sounds and never stops. Its page is on the floor, in pieces: listen, and touch the one that is sounding.',
            )
          }}
        </p>
        <Pick :won="won" :first="fresh ? (kids ? FIRST_KIDS : FIRST) : []" @choose="choose" />
      </template>
      <template v-else>
        <p class="dim">
          {{
            [t(folk(card) ? card.subtitle : card.composer), mmss(card.duration)].filter(Boolean).join(' · ')
          }}
        </p>
        <div class="ways" role="group" :aria-label="t('How')">
          <button
            v-for="w in WAYS"
            :key="w.id"
            class="panel press"
            :aria-pressed="w === way"
            @click="way = w"
          >
            <span class="pcs" :class="w.id" aria-hidden="true"><i v-for="k in w.floor" :key="k" /></span
            ><span class="grow"
              ><b>{{ t(w.name) }}</b
              ><small>{{ t(w.says) }}</small></span
            ><Stars v-if="scoreOf(card.id, id(w))" :n="scoreOf(card.id, id(w))!.stars" :size="20" />
          </button>
        </div>
        <button class="btn main big go" @click="start()">
          <Icon name="play" :size="28" />{{ t('Play') }}
        </button>
        <button v-if="!fresh" class="btn soft" @click="start(true)">
          <Icon name="eye" />{{ t('Show me how it goes first') }}
        </button>
        <p v-if="best" class="dim ct">
          {{
            best.score === 100
              ? t('You have already put this page together, whole')
              : t('Your best page: {0}% of it', best.score)
          }}
        </p>
        <div class="panel op">
          <Toggle v-model="settings.breeze" :label="t('Wind and light that move')" /><Toggle
            v-model="settings.rustle"
            :label="t('Noise of paper')"
          />
        </div>
      </template>
    </div>
  </div>
  <div v-else-if="is === 'end'" class="screen done" :style="{ '--cloth': `url(${cloth})` }">
    <div class="after">
      <section class="wd">
        <Stars v-if="!mended" :n="first!.stars" :size="44" pop />
        <h2>
          {{
            gaps.length ? t('{0} of {1} pieces in their place', placed, leaf.length) : t('The page is whole')
          }}
        </h2>
        <p class="dim">{{ words }}</p>
        <div class="bt">
          <button v-if="gaps.length" class="btn main" @click="start(false, gaps)">
            <Icon name="wind" />{{ gaps.length === 1 ? t('Try the gap again') : t('Try the gaps again') }}
          </button>
          <button v-if="!gaps.length && harder" class="btn main" @click="step">
            {{ t('Harder: {0}', t(harder.name)) }}
          </button>
          <button class="btn soft" @click="start()"><Icon name="loop" />{{ t('Again') }}</button>
          <button class="btn soft" @click="back()"><Icon name="library" />{{ t('Another work') }}</button>
          <button class="btn soft" @click="go({ piece: card!.id, wind: null })">
            <Icon name="music" />{{ t('And now with your instrument') }}
          </button>
        </div>
      </section>
      <section class="fd">
        <div class="hd">
          <h3>{{ card!.title }}</h3>
          <button class="btn hear" @click="listening < 0 ? listen(0) : hush()">
            <Icon :name="listening < 0 ? 'play' : 'pause'" />{{ listening < 0 ? t('Listen') : t('Stop') }}
          </button>
        </div>
        <Glued :is="leaf" :lay="onTable" :now="listening" @play="listen" />
      </section>
    </div>
  </div>
  <div v-else class="stage" :style="{ '--wood': `url(${wood})` }">
    <div ref="wide" class="room" :class="{ off: is !== 'playing' }">
      <canvas
        v-show="is !== 'loading' || room"
        :key="again"
        ref="canvas"
        aria-hidden="true"
        @webglcontextlost="lost"
      />
      <template v-if="plan && is === 'playing'">
        <button
          v-for="h in hands"
          :key="`${h.spot} ${h.scrap.i} ${strangers.includes(h.scrap)}`"
          class="hand"
          :aria-label="t('Piece {0}', h.spot + 1)"
          :data-i="strangers.includes(h.scrap) ? 'x' : h.scrap.i"
          :style="{
            left: h.x + 'px',
            top: h.y + 'px',
            width: Math.max(44, h.w) + 'px',
            height: Math.max(44, h.h) + 'px',
            transform: `translate(-50%, -50%) rotate(${h.rot}rad)`,
          }"
          @pointerdown.prevent="touch(h.scrap, $event.timeStamp)"
          @click="$event.detail === 0 && touch(h.scrap, $event.timeStamp)"
          @pointerenter="fine && room?.hover(h.scrap)"
          @pointerleave="fine && room?.hover(null)"
          @contextmenu.prevent
        >
          <span v-if="fine" class="no num" aria-hidden="true">{{ h.spot + 1 }}</span>
        </button>
        <i
          v-if="finger"
          class="fg"
          aria-hidden="true"
          :style="{ left: finger.x + 'px', top: finger.y + 'px' }"
        />
        <button
          class="ps"
          :aria-label="t('Pause')"
          :style="{
            left: plan.head.x + 4 + 'px',
            top: plan.head.y + (plan.head.h - 44) / 2 - 2 + 'px',
          }"
          @click="pause()"
        >
          <Icon name="pause" />
        </button>
        <p
          class="sy"
          role="status"
          :style="{
            left: plan.says.x + 'px',
            top: plan.says.y + 'px',
            width: plan.says.w + 'px',
            height: plan.says.h + 'px',
          }"
        >
          <span v-if="says" :key="says">{{ says }}</span>
        </p>
      </template>
    </div>
    <div v-if="is !== 'playing'" class="box" role="dialog" aria-modal="true">
      <template v-if="is === 'loading'"
        ><h2>{{ t('Looking for the page…') }}</h2>
        <p class="ld"><i :style="{ transform: `scaleX(${progress})` }" /></p
      ></template>
      <template v-else-if="is === 'failed'"
        ><h2>{{ t('This piece could not be opened') }}</h2>
        <button class="btn main" @click="back()">{{ t('Back') }}</button></template
      >
      <template v-else
        ><h2>{{ t('Paused') }}</h2>
        <button class="btn main big" @click="resume"><Icon name="play" />{{ t('Go on') }}</button
        ><button class="btn soft" @click="start()">{{ t('From the beginning') }}</button>
        <Toggle v-model="settings.breeze" :label="t('Wind and light that move')" /><Toggle
          v-model="settings.rustle"
          :label="t('Noise of paper')"
        />
        <button class="btn quiet" @click="back()">{{ t('Leave') }}</button></template
      >
    </div>
  </div>
</template>
<style scoped>
.wi {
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
.op {
  padding: 6px 18px;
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
.ways b,
.ways small {
  display: block;
}
small {
  color: var(--dim);
}
.ways [aria-pressed='true'] {
  box-shadow: inset 0 0 0 3px var(--amber);
}
/* As many scraps of paper as there will be on the floor */
.pcs {
  position: relative;
  flex: none;
  width: 58px;
  height: 46px;
}
.pcs i {
  position: absolute;
  left: 13px;
  top: 14px;
  width: 30px;
  height: 14px;
  background:
    repeating-linear-gradient(#0000 0 2.5px, #6b5a4699 2.5px 3.2px) 0 2px / 100% 10px no-repeat,
    #f4ead4;
  clip-path: polygon(
    0 12%,
    22% 0,
    48% 9%,
    76% 0,
    100% 14%,
    96% 52%,
    100% 90%,
    70% 100%,
    38% 91%,
    12% 100%,
    3% 60%
  );
}
.pcs i:nth-child(1) {
  transform: translate(-12px, -12px) rotate(-7deg);
}
.pcs i:nth-child(2) {
  transform: translate(13px, -3px) rotate(8deg);
}
.pcs i:nth-child(3) {
  transform: translate(-10px, 8px) rotate(4deg);
}
.pcs i:nth-child(4) {
  transform: translate(12px, 15px) rotate(-6deg);
}
.pcs i:nth-child(5) {
  transform: translate(10px, -15px) rotate(-3deg);
}
.pcs.storm i {
  width: 19px;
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
  background: #5b3d25 var(--wood) center / 660px;
}
.room {
  position: absolute;
  inset: 0;
  padding: var(--st) var(--sr) var(--sb) var(--sl);
  transition: opacity 0.3s;
}
.room.off {
  opacity: 0.55;
}
canvas {
  position: absolute;
  inset: 0;
  display: block;
  width: 100%;
  height: 100%;
}
.hand {
  position: absolute;
  touch-action: none;
  border-radius: 6px;
}
.hand:focus-visible {
  outline: 3px solid #ffd27a;
  outline-offset: 4px;
}
.no {
  position: absolute;
  left: -9px;
  top: -12px;
  min-width: 26px;
  padding: 2px 0;
  border-radius: 13px;
  background: #2a180cd9;
  color: #ffe9c4;
  font: 700 15px/22px var(--body);
}
.ps {
  position: absolute;
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  color: #2a1f17;
}
.sy {
  position: absolute;
  display: grid;
  place-items: center;
  margin: 0;
  padding: 0 14px;
  text-align: center;
  color: #fff6e2;
  font: 700 clamp(17px, 2.4vmin, 23px) / 1.1 var(--display);
  pointer-events: none;
}
.sy span {
  padding: 5px 16px 6px;
  border-radius: 10px;
  background: #1d0f0699;
  animation: say 0.25s var(--ease);
}
@keyframes say {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
}
/* The finger of the example */
.fg {
  position: absolute;
  width: 58px;
  height: 58px;
  margin: -29px;
  border: 4px solid #c22a17;
  border-radius: 50%;
  background: #c22a1726;
  pointer-events: none;
  animation: press 0.7s var(--ease) both;
}
@keyframes press {
  from {
    opacity: 0;
    transform: scale(1.9);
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
  text-align: center;
}
.box .btn {
  width: 100%;
}
.box h2 {
  font-size: 28px;
}
.ld {
  display: block;
  width: 100%;
  height: 5px;
  margin-top: 7px;
  border-radius: 3px;
  background: rgb(var(--ink-rgb) / 15%);
  overflow: hidden;
}
.ld i {
  display: block;
  height: 100%;
  background: var(--amber);
  transform-origin: left;
}
@media (max-height: 460px) and (min-width: 600px) {
  .box {
    grid-template-columns: 1fr 1fr;
    align-items: center;
    width: min(640px, calc(100% - 32px));
    padding: 18px 24px;
  }
  .box h2,
  .box .ld,
  .box .btn:only-of-type {
    grid-column: 1 / -1;
  }
}
/* When it is over */
.after {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 22px;
  max-width: 1180px;
  margin-inline: auto;
}
.wd {
  display: grid;
  justify-items: center;
  align-content: start;
  gap: 10px;
  text-align: center;
}
.wd h2 {
  font-size: clamp(26px, 5vw, 36px);
}
.bt {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 10px;
  margin-top: 8px;
}
.fd {
  align-self: start;
  padding: 12px;
  border-radius: 8px;
  background: #2f525c var(--cloth) center / 420px;
  box-shadow: 0 6px 22px #0006;
}
.hd {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 4px 10px 6px;
  color: #f1f5ee;
}
.hd h3 {
  flex: 1;
  min-width: 0;
  font-size: 20px;
}
.hear {
  background: #0c2027a6;
  color: #f7f0e1;
}
@media (min-width: 900px), (orientation: landscape) and (min-width: 640px) {
  .after {
    grid-template-columns: minmax(230px, 1fr) minmax(0, 2.3fr);
    align-items: start;
  }
  .wd {
    position: sticky;
    top: 0;
  }
  .bt {
    display: grid;
    width: 100%;
  }
  .bt .btn {
    width: 100%;
    white-space: normal;
  }
}
@media (prefers-reduced-motion: reduce) {
  .sy span,
  .fg {
    animation: none;
  }
}
</style>
