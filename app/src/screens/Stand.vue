<script lang="ts">
/** said once, not in every piece */
let warned = false;
/** The movements of a work that went by without a word: whoever says at the end how it went has played them too */
let passed: Session[] = [];
</script>
<script setup lang="ts">
import { plural, t, tone } from '../core/i18n';
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, shallowRef, watch } from 'vue';
import type { Bar, PieceCard, PieceInfo, Rating, Session, Take } from '../core/types';
import { TimeMap, barAt, clamp, clicksOf, countIn, clickable } from '../core/time';
import { download, phrasedBy, pieceFiles, pieceInfo } from '../core/content';
import { moveName } from '../core/works';
import { following as nextDrill, ground } from '../core/exercises';
import {
  kids,
  dropSession,
  patchState,
  pieces,
  profile,
  rate as saveRating,
  record,
  restock,
  saveState,
  settings,
  timeSpeaker,
  speaker,
  stateOf,
  states,
  toast,
  works,
} from '../core/state';
import { useBusy } from '../core/awake';
import { engine, type PassPlan, type Where } from '../audio/engine';
import { layoutScore, loadScore, type Parsed } from '../score/client';
import { Director } from '../fx/director';
import { rgb, type Staff } from '../fx';
import { SCALE, channels, colours, leadStyle, pageStyle, paperOf, inkOf, toneOf } from '../fx/looks';
import { BarLight, Cursor, Frame } from '../fx/cursor';
import { voice } from '../audio/voice';
import { drone } from '../audio/drone';
import type { Facts, Raw } from '../core/recording';
import PrintSheet from '../ui/PrintSheet.vue';
import RecordingSheet from '../ui/RecordingSheet.vue';
import { Ear, type Expected, type Heard, type Place, type Report } from '../audio/ear';
import { DEAD, diary, stumbles } from '../audio/mic';
import { fileName, wav } from '../core/recording';
import { saveFile } from '../core/save';
import { along, lead, returns, type Step } from '../core/trail';
import { friend } from '../core/friends';
import { NOTES } from '../audio/pitch';
import { LATE, arrow, brackets, circle, ratingFor } from '../core/verdict';
import { attach, hearing, note } from '../core/heard';
import { interval } from '../core/instruments';
import { after as nextInClass, start as onto, type Item } from '../core/agenda';
import { following, placed as whereIs } from '../core/coach';
import {
  briefing,
  command,
  measured,
  news,
  order,
  pace,
  SIGNS,
  teaching,
  today,
  verdict,
} from '../core/teacher';
import { phrase } from '../core/teachers';
import { hardest, nextRate } from '../core/practice';
import { FLUTE, instrument, phrases, trembles } from '../core/teachers';
import { fingers } from '../core/touch';
import { back, guards, route, swap } from '../core/nav';
import Beat from '../ui/Beat.vue';
import Icon from '../ui/Icon.vue';
import Hearing from '../ui/Hearing.vue';
import Options, { type Option, type Way } from '../ui/Options.vue';
import Sheet from '../ui/Sheet.vue';
import ConcertA from '../ui/ConcertA.vue';
import Overall from '../ui/Overall.vue';
import Slider from '../ui/Slider.vue';
import Toggle from '../ui/Toggle.vue';
import SpeakerSheet from '../ui/SpeakerSheet.vue';
import Graphics from '../ui/Graphics.vue';
import Tray from '../ui/Tray.vue';
import { jotter } from '../ui/jotter';
import Results from './Results.vue';
import Face from '../ui/Face.vue';
import Advice from '../ui/Advice.vue';
import Leading from '../ui/Leading.vue';
import NoteSign from '../ui/NoteSign.vue';
import Tour, { type Stop } from '../ui/Tour.vue';
import Drum from '../ui/Drum.vue';
import OctaveKeys from '../ui/OctaveKeys.vue';
import Told from '../ui/train/Told.vue';
import Trial from '../ui/exam/Trial.vue';
import { reading } from '../ui/reading';
import { altered, signature, written } from '../core/filter';
import { stretch } from '../core/reader';
import { climbOf, paceOf, practice, studyToday } from '../core/training';
import { sheetFor, SPEED } from '../core/theory';
import { partIn } from '../core/exam/course';

const props = defineProps<{ card: PieceCard }>();
const e = engine();
const view = ref<HTMLElement>(),
  paper = ref<HTMLElement>(),
  score = ref<HTMLElement>(),
  glass = ref<HTMLElement>(),
  line = ref<HTMLElement>(),
  marks = ref<HTMLElement>();
const phase = ref<'loading' | 'ready' | 'playing' | 'failed'>('loading'),
  progress = ref(0),
  error = ref(''),
  count = ref(0),
  counting = ref(false),
  sheet = ref<
    | ''
    | 'speed'
    | 'mix'
    | 'view'
    | 'speaker'
    | 'loop'
    | 'rounds'
    | 'signs'
    | 'ear'
    | 'taken'
    | 'print'
    | 'options'
    | 'help'
  >('');
const info = shallowRef<PieceInfo>(),
  parsed = shallowRef<Parsed>(),
  done = shallowRef<Session | null>(null);
/** What is read here with a finger, instead of being played: its rhythm or its notes (docs/design/training.md) */
const hand = route.hand,
  /** the notes are asked for: nothing on the page may say their names */ blind = hand === 'reading',
  /** it is being listened to, and not played: with the guide, from beginning to end, and nothing is written down */ only =
    ref(route.listen && !hand),
  /** it has been heard to the end */ heardOut = ref(false),
  st = stateOf(props.card.id),
  startRate = hand ? 1 : clamp(st.rate, 0.4, 1.3);
const part = ref<1 | 2>(props.card.duo && st.part === 2 ? 2 : 1),
  rate = ref(startRate),
  pos = ref(0),
  loop = ref<[number, number] | null>(null),
  picking = ref<0 | 1 | 2>(0),
  ramp = reactive({ on: false, every: 2 }),
  live = ref(startRate),
  lap = ref(0);
/** Children read the notes by their colours too */
const hue = computed(() => (blind ? 'none' : kids.value && settings.hue === 'none' ? 'names' : settings.hue)),
  rider = ref<HTMLElement>();
const page = computed(() => paperOf(settings.paper)),
  night = computed(() => !!page.value.night),
  cols = computed(() => colours(hue.value, page.value));
const dress = computed(() => ({
  ...pageStyle(page.value),
  ...leadStyle(page.value),
  '--tone': toneOf(settings.tone),
  '--tone-rgb': channels(toneOf(settings.tone)),
  '--lit': inkOf(settings.tone, page.value),
  ...Object.fromEntries(cols.value.map((c, i) => ['--c' + i, c])),
}));
const rects = shallowRef<{ x: number; y: number; w: number; h: number; s: number }[]>([]),
  tags = shallowRef<{ x: number; y: number; t: string }[]>([]);
let map: TimeMap,
  stage: Director | null = null,
  cursor: Cursor | null = null,
  frame: Frame | null = null,
  barLight: BarLight | null = null,
  alive = true,
  raf = 0,
  fullBar = 4;
/** Quarters in a beat, as the piece is felt, and in each click of the metronome, which the player may want otherwise */
const beat = ref(1),
  click = ref(st.click ?? 0),
  clicked = computed(() => (ticks.value.includes(click.value) ? click.value : beat.value)),
  ticks = ref<number[]>([]);
function setClick(x: number) {
  click.value = x;
  void patchState(props.card.id, { click: x === beat.value ? undefined : x });
}

/** The scores of other people have this long to be drawn */
const patience = props.card.library ? 20_000 : 0;
/* ── Loading ─────────────────────────────────────────── */
/** Of a duet, the voice that one does not play */
async function accompany() {
  const i = info.value!,
    l = i.played?.[1] ?? i.second;
  if (!l) return;
  const other = await voice(
    await phrasedBy(props.card, l, part.value === 2 ? 1 : 2),
    (q) => map.sec(q),
    e.ctx,
    i.duration,
  );
  if (alive) await e.join(other, 'backing');
}
function retry() {
  phase.value = 'loading';
  progress.value = 0;
  void open();
}
async function open() {
  try {
    let i = await pieceInfo(props.card, part.value);
    if (part.value === 2 && i.second)
      i = { ...i, solo: i.second, second: i.solo, played: i.played?.slice().reverse() };
    info.value = i;
    notes = null;
    const tr = (profile.value?.transpose ?? 0) + (i.up ?? 0),
      name = interval(tr);
    const f = await pieceFiles(props.card, (p) => (progress.value = p * 0.8), part.value);
    if (!alive) return;
    map = new TimeMap(i.map.q, i.map.t);
    const [p] = await Promise.all([
      loadScore({ data: f.score, transpose: name, beat: i.beat }, patience),
      e.load(f.backing, f.solo, i.duration),
    ]);
    if (!alive) return;
    given = !!f.solo;
    await accompany();
    if (!alive) return;
    if (props.card.made && settings.drone) await hum();
    progress.value = 0.95;
    parsed.value = p;
    await jot.load(props.card.id, part.value, p, tr, i.up);
    fullBar = (p.meter[0] * 4) / p.meter[1];
    beat.value = i.beat;
    if (hand === 'rhythm' && e.canStretch)
      rate.value = live.value = Math.max(paceOf(i, i.beat), finger.r.trial ? SPEED[finger.r.trial.grade] : 0);
    ticks.value = clickable(fullBar);
    // Looked at, and not taken for granted: there may be no room left, or an older piece may have gone to make it
    if (!props.card.made) void restock();
    if (route.loop)
      loop.value = [clamp(route.loop[0], 0, p.bars.length - 1), clamp(route.loop[1], 0, p.bars.length - 1)];
    pos.value = loop.value ? p.bars[loop.value[0]].q : 0;
    volumes();
    await layout();
    if (!alive) return;
    phase.value = 'ready';
    draw();
    if (!route.flowing) passed = [];
    if (only.value) hark();
    else if (route.flowing) void play(0);
    if (!route.flowing && after.value) void download(after.value).catch(() => {});
    if (!e.canStretch && rate.value !== 1) {
      rate.value = live.value = 1;
      toast(t('The speed cannot be changed on this page: it needs an https address'));
    }
  } catch (x) {
    if (alive) {
      phase.value = 'failed';
      error.value =
        navigator.onLine === false
          ? t('There is no connection, and this piece has not been downloaded yet.')
          : (x as Error)?.name === 'EncodingError'
            ? t('This device could not open its music. Close other pages or apps, and try again.')
            : x instanceof Error
              ? x.message
              : String(x);
    }
  }
}
/** What the guide sounds like: a piece for the flute is played with the instrument of whoever teaches */
const leads = computed(() =>
  props.card.instrument === FLUTE.name ? instrument.value.name : props.card.instrument,
);
/* ── The page: one SVG per line of music, measured once ── */
interface Point {
  q: number;
  end: number;
  rest: boolean;
  x: number;
  s: number;
  els: SVGElement[];
  all: SVGElement[];
  box: [number, number, number, number];
  sides: [number, number];
  y: number;
  hue: number;
  /** of the note, with its sharp or flat */ name: string;
}
interface Sys {
  t: number;
  b: number;
  r: number;
  l: number;
  y: number[];
  th: number;
}
let heads: { g: SVGElement; name: number; high: number }[] = [],
  pts: Point[] = [],
  sys: Sys[] = [],
  /** how high the music goes in each bar */
  over: number[] = [],
  W = 0,
  H = 0,
  lay = 0,
  ox = 0;
async function layout() {
  const n = ++lay,
    w = score.value?.clientWidth;
  if (!w || !parsed.value) return;
  const small = Math.min(w, view.value!.clientHeight) < 480,
    zoom = settings.zoom * (small ? 1.05 : w > 1000 ? 1.5 : 1.3) * (kids.value ? 1.15 : 1);
  const r = await layoutScore({ width: w, zoom }, patience);
  if (n !== lay || !alive) return;
  paper.value!.style.transform = '';
  score.value!.innerHTML = r.systems.map((s) => `<div class="sys">${s}</div>`).join('');
  await nextTick();
  measure();
  settle();
  if (jot.on) jot.see();
}
/** What was under the eye stays there, although everything is somewhere else */
function settle() {
  if (keep) {
    const k = rects.value[keep.bar],
      y = keep.y;
    keep = null;
    if (k && phase.value !== 'playing') {
      anim++;
      view.value!.scrollTop = paper.value!.offsetTop + k.y + k.h / 2 - y;
    } else manual = 0;
  }
}
function measure() {
  const P = paper.value!.getBoundingClientRect(),
    V = view.value!.getBoundingClientRect(),
    box = new Map<Element, DOMRect>();
  const R = (el: Element) => {
    let r = box.get(el);
    if (!r) box.set(el, (r = el.getBoundingClientRect()));
    return r;
  };
  W = V.width;
  H = V.height;
  ox = P.left - V.left;
  const divs = [...score.value!.querySelectorAll<HTMLElement>('.sys')],
    byId = new Map<string, SVGElement>();
  sys = divs.map((d) => {
    d.querySelectorAll<SVGElement>('g[id]').forEach((g) => byId.set(g.id, g));
    const l = [...d.querySelectorAll('g.staff>path')].map(R),
      y = [...new Set(l.map((r) => Math.round((r.top + r.height / 2 - P.top) * 4) / 4))]
        .sort((a, b) => a - b)
        .filter((v, i, a) => !i || v - a[i - 1] > 2);
    const m = d.querySelector<SVGPathElement>('g.staff>path'),
      th = +(m?.getAttribute('stroke-width') ?? 13) * (m?.getScreenCTM()?.a ?? 0.1);
    return {
      t: Math.min(...l.map((r) => r.top)) - P.top,
      b: Math.max(...l.map((r) => r.bottom)) - P.top,
      y: y.slice(0, 5),
      th,
      l: Math.min(...l.map((r) => r.left)) - P.left,
      r: Math.max(...l.map((r) => r.right)) - P.left,
    };
  });
  const where = (g: Element) => divs.indexOf(g.closest('.sys') as HTMLElement);
  const p = parsed.value!,
    names: typeof tags.value = [],
    dashes = new Map<Element, SVGElement[]>();
  const inBar = (g: Element) => {
    const m = g.closest('g.measure');
    if (!m) return [];
    let l = dashes.get(m);
    if (!l) dashes.set(m, (l = [...m.querySelectorAll<SVGElement>('.lineDash,.ledgerLines path')]));
    return l;
  };
  pts = [];
  for (const ev of p.events) {
    const els = ev.ids.map((i) => byId.get(i)).filter(Boolean) as SVGElement[];
    if (!els.length) continue;
    const heads = els.map((g) => g.querySelector('.notehead') ?? g),
      r = R(heads[0]),
      s = where(els[0]),
      top = Math.min(...heads.map((h) => R(h).top)),
      bot = Math.max(...heads.map((h) => R(h).bottom)),
      // The dots of a chord hang from it, and not from its notes
      beside = els
        .flatMap((g) => [...(g.closest('g.chord') ?? g).querySelectorAll('g.accid, g.dots ellipse')])
        .map(R)
        .filter((x) => x.width);
    // The beam goes with its last note, and the short lines above or below the staff with the note that sits on them
    const beams = els
      .map((g) => g.closest('g.beam'))
      .filter((b, i) => b && [...b.querySelectorAll('g.note')].pop() === els[i])
      .flatMap((b) => [...b!.children].filter((c) => c.localName === 'polygon')) as SVGElement[];
    const short = ev.rest
      ? []
      : els.flatMap((g, i) => {
          const h = R(heads[i]),
            x = h.left + h.width / 2;
          return inBar(g).filter((d) => {
            const b = R(d);
            return b.left < x && b.right > x && b.width < h.width * 2.5;
          });
        });
    pts.push({
      q: ev.q,
      end: ev.end,
      rest: ev.rest,
      x: r.left + r.width / 2 - P.left,
      s,
      els,
      all: [...new Set([...els, ...beams, ...short])],
      box: [r.left - P.left, r.right - P.left, top - P.top, bot - P.top],
      sides: [
        Math.min(r.left, ...beside.map((x) => x.left)) - P.left,
        Math.max(r.right, ...beside.map((x) => x.right)) - P.left,
      ],
      y: r.top + r.height / 2 - P.top,
      hue: 0,
      name: ev.rest || !p.names[ev.ids[0]] ? '' : p.names[ev.ids[0]] + (p.signs[ev.ids[0]] ?? ''),
    });
  }
  const seen = new Set<string>(),
    under = sys.map((s) => s.b + 12);
  for (const [, g] of byId)
    if (g.classList.contains('note')) {
      const s = where(g);
      if (s >= 0) under[s] = Math.max(under[s], R(g).bottom - P.top + 7);
    }
  for (const ev of p.events)
    if (!ev.rest)
      for (const id of ev.ids) {
        const g = byId.get(id);
        if (!g || seen.has(id) || !p.names[id]) continue;
        seen.add(id);
        const r = R(g.querySelector('.notehead') ?? g);
        names.push({
          x: r.left + r.width / 2 - P.left,
          y: under[where(g)],
          t: p.names[id] + (p.signs[id] ?? ''),
        });
      }
  tags.value = names;
  low = under;
  heads = Object.entries(p.names).flatMap(([id, n]) => {
    const g = byId.get(id),
      s = g && sys[where(g)];
    if (!s) return [];
    const r = R(g.querySelector('.notehead') ?? g);
    return [
      {
        g,
        name: SCALE.indexOf(n),
        high: Math.round((s.b - (r.top + r.height / 2 - P.top)) / ((s.b - s.t) / 8 || 1)),
      },
    ];
  });
  paint();
  finger.repaint();
  rects.value = p.bars.map((b) => {
    const g = byId.get(b.id);
    if (!g) return { x: 0, y: 0, w: 0, h: 0, s: 0 };
    const l = [...g.querySelectorAll('g.staff>path')].map(R),
      s = where(g),
      x = Math.min(...l.map((r) => r.left)) - P.left;
    return { x, y: sys[s].t, w: Math.max(...l.map((r) => r.right)) - P.left - x, h: sys[s].b - sys[s].t, s };
  });
  over = p.bars.map((b, i) =>
    Math.min(
      rects.value[i].y,
      ...pts.filter((x) => x.q >= b.q - 1e-6 && x.q < b.end - 1e-6).map((x) => x.box[2]),
    ),
  );
  jot.lay(pts, sys, score.value!);
  cursor!.layout(pts, sys, p.end, beat.value);
  frame!.layout(pts, sys);
  lastSys = -1;
  stage?.size(W, H);
  for (const g of gone) for (const x of pts.find((k) => k.q === g.q)?.all ?? []) x.classList.add('ash');
  drawn.value++;
  draw(true);
}
/** Gives every note its colour, by its name or by how high it is in this piece */
function paint() {
  const l = heads.map((h) => h.high),
    lo = Math.min(...l),
    up = Math.max(1, Math.max(...l) - lo),
    of = new Map<Element, number>();
  for (const h of heads) {
    const c = hue.value === 'height' ? Math.round(((h.high - lo) / up) * 6) : h.name;
    of.set(h.g, c);
    for (let i = 0; i < 7; i++) h.g.classList.toggle('c' + i, i === c);
  }
  for (const p of pts) p.hue = of.get(p.els[0]) ?? -1;
}
let rt = 0;
const relayout = () => {
  clearTimeout(rt);
  rt = window.setTimeout(() => {
    if (phase.value !== 'loading') void layout();
  }, 140);
};
const ro = new ResizeObserver(relayout);
// The names need room between the lines, and then everything is somewhere else
watch(() => [settings.zoom, settings.names, settings.nameNow], relayout);
watch(
  () => phase.value === 'ready' && e.canStretch && (sheet.value === 'speed' || rate.value !== 1),
  (y) => {
    if (y) void e.prepare().catch(() => {});
  },
); // before it is needed, but only if it is going to be

/* ── What the player writes on the score (ui/jotter.ts) ── */
const jot = jotter(
  (p) => {
    const y = paper.value!.offsetTop + p.y - view.value!.scrollTop;
    if (y > 150 && y < H - 260) return;
    manual = performance.now() + 1500;
    glide(paper.value!.offsetTop + p.y - H * 0.4);
  },
  () => profile.value,
);
function jots() {
  if (jot.on) jot.leave();
  else if (phase.value === 'ready') {
    sheet.value = '';
    picking.value = 0;
    jot.enter();
  }
}
function wipe() {
  jot.wipe();
  sheet.value = '';
  toast(t('Your marks on this piece have been deleted'), t('Undo'), () => alive && jot.undo());
}
// The marks need air between the lines, so these move apart, but not the one under the eye
watch(
  () => jot.seen,
  async () => {
    if (phase.value === 'loading' || !pts.length) return;
    const V = view.value!.getBoundingClientRect(),
      y = V.top + V.height * 0.4,
      b = barUnder(V.left + V.width / 2, y),
      r = rects.value[b],
      P = paper.value!.getBoundingClientRect();
    if (r && view.value!.scrollTop > 8) keep = { bar: b, y: P.top + r.y + r.h / 2 - V.top };
    manual = performance.now() + 1500;
    await nextTick();
    measure();
    jot.draw();
    settle();
  },
);

/* ── Fingers ─────────────────────────────────────────── */
let keep: { bar: number; y: number } | null = null,
  zoom0 = 1,
  held = -1;
const size = ref(0),
  small = (z: number) => Math.round(clamp(z, 0.7, 1.7) * 20) / 20;
/** The bar under a point of the screen, or the nearest one in that line */
function barUnder(cx: number, cy: number): number {
  const P = paper.value!.getBoundingClientRect(),
    x = cx - P.left,
    y = cy - P.top;
  if (!sys.length) return -1;
  let s = 0;
  sys.forEach((k, i) => {
    if (Math.abs(y - (k.t + k.b) / 2) < Math.abs(y - (sys[s].t + sys[s].b) / 2)) s = i;
  });
  let b = -1,
    d = Infinity;
  rects.value.forEach((r, i) => {
    if (!r.w || r.s !== s) return;
    const k = Math.max(0, r.x - x, x - r.x - r.w);
    if (k < d - 1e-6) {
      d = k;
      b = i;
    }
  });
  return b;
}
const touch = {
  pinch(x: number, y: number) {
    const V = view.value!.getBoundingClientRect(),
      P = paper.value!.getBoundingClientRect();
    zoom0 = settings.zoom;
    size.value = zoom0;
    keep = { bar: barUnder(x, y), y: y - V.top };
    manual = performance.now() + 4000;
    anim++;
    paper.value!.style.transformOrigin = `${x - P.left}px ${y - P.top}px`;
  },
  spread(k: number) {
    if (!size.value) return;
    const z = clamp(zoom0 * k, 0.7, 1.7);
    size.value = z;
    paper.value!.style.transform = `scale(${(z / zoom0).toFixed(3)})`;
  },
  release() {
    const z = small(size.value || zoom0);
    size.value = 0;
    manual = performance.now() + 1500;
    if (z === settings.zoom) {
      keep = null;
      paper.value!.style.transform = '';
    } else settings.zoom = z;
  },
  hold(x: number, y: number) {
    if (phase.value !== 'ready' || kids.value || done.value || jot.on || led.value) return false;
    const b = barUnder(x, y);
    if (b < 0) return false;
    held = b;
    picking.value = 0;
    loop.value = [b, b];
    return true;
  },
  drag(x: number, y: number) {
    const b = barUnder(x, y);
    if (b < 0 || held < 0) return;
    const v = view.value!,
      V = v.getBoundingClientRect();
    if (y > V.bottom - 70) v.scrollTop += 8;
    else if (y < V.top + 70) v.scrollTop -= 8;
    if (loop.value![0] !== Math.min(held, b) || loop.value![1] !== Math.max(held, b))
      loop.value = [Math.min(held, b), Math.max(held, b)];
  },
  drop() {
    if (held < 0) return;
    held = -1;
    manual = performance.now() + 1500;
    setLoop(loop.value);
    learnt();
  },
};
const coarse = matchMedia('(pointer:coarse)').matches,
  learnt = () => {
    settings.shown = true;
  };

/* ── Drawing ─────────────────────────────────────────── */
/** Below its line, always at the same height, so that the eye knows where to look. By hand: Vue would go over the whole stand at every note */
const said = ref<HTMLElement>(),
  saying = computed(() => !blind && settings.nameNow && !settings.names && !kids.value);
let low: number[] = [];
function say(p: Point | null) {
  const l = said.value;
  if (!l) return;
  l.classList.toggle('off', !p?.name);
  if (!p?.name) return;
  l.firstElementChild!.textContent = tone(p.name);
  l.style.transform = `translate(${p.x}px,${low[p.s]}px)`;
}
let lit: Point | null = null,
  lastSys = -1,
  manual = 0,
  anim = 0,
  smooth = 0,
  idx = 0;
function draw(jump = false, dt = 0) {
  if (!pts.length || !map) return;
  const w = phase.value === 'playing' ? where() : null,
    q = w ? map.pos(w.media) : pos.value,
    free = !!w && trail() !== null; // whoever leads is the player: nothing is ahead of them
  if (idx >= pts.length || pts[idx].q > q) idx = 0;
  while (idx + 1 < pts.length && pts[idx + 1].q <= q + 1e-6) idx++;
  const a = pts[idx],
    moving = w?.state === 'play',
    speed = moving ? (map.pos(w!.media + 0.1) - q) * 10 * w!.rate : 0,
    b = pts[idx + 1];
  if (settings.cursor === 'frame') {
    marks.value!.classList.toggle(
      'near',
      free && !!lit && lit.s === a.s && Math.abs(pts.indexOf(lit) - idx) < 4,
    );
    frame!.draw(
      a,
      b && !(loop.value && b.q >= parsed.value!.bars[loop.value[1]].end - 1e-6) ? b : null,
      sys,
      q,
      free ? 0 : speed,
      hue.value !== 'none' && a.hue >= 0 ? cols.value[a.hue] : '',
    );
  } else if (settings.cursor === 'measure') {
    const i = parsed.value!.bars.findIndex((k) => q < k.end - 1e-6);
    barLight!.draw(rects.value.at(i));
  } else if (free) {
    // It is told where it is at each note, and gets there without a jerk
    const by = q - smooth;
    smooth = by < 0 || by > 1.5 ? q : smooth + by * (1 - Math.exp(-dt / 0.045));
    cursor!.draw(smooth, by > 0.02 || steps.at(-1)?.quiet === false ? speed : 0, dt);
  } else cursor!.draw(q, speed, dt);
  const on = moving && !a.rest && !(trailing.value && waiting.value) ? a : null;
  if (on !== lit) {
    lit?.els.forEach((g) => g.classList.remove('on'));
    on?.els.forEach((g) => g.classList.add('on'));
    lit = on;
    if (saying.value) say(on);
  }
  const frac = clamp(q / parsed.value!.end, 0, 1);
  if (line.value) line.value.style.transform = `scaleX(${frac})`;
  if (rider.value) rider.value.style.transform = `translateX(${(frac * (W - 64)).toFixed(1)}px)`;
  let far = Math.min(idx + 2, pts.length - 1);
  // At the pace of the player there has to be time to read what comes
  if (free) while (far < pts.length - 1 && map.sec(pts[far].q) < w!.media + 0.7 * w!.rate) far++;
  const c = pts[far];
  const back = loop.value
      ? parsed.value!.bars[loop.value[1]].end
      : left.value && more.value
        ? round.value!.to
        : Infinity,
    next = w && c.q >= back - 1e-3 ? a : c;
  if ((jump || next.s !== lastSys) && performance.now() > manual) {
    lastSys = next.s;
    glide(paper.value!.offsetTop + sys[next.s].t - H * (H < 420 ? 0.26 : 0.3), jump && !w);
  }
}
const hands = () => {
  manual = performance.now() + 4000;
  anim++;
};
function glide(to: number, now = false) {
  const v = view.value!,
    from = v.scrollTop,
    t = performance.now(),
    id = ++anim;
  to = clamp(to, 0, v.scrollHeight - v.clientHeight);
  if (now || Math.abs(to - from) < 2 || matchMedia('(prefers-reduced-motion:reduce)').matches) {
    v.scrollTop = to;
    return;
  }
  const f = () => {
    if (id !== anim) return;
    const k = Math.min(1, (performance.now() - t) / 700),
      x = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
    v.scrollTop = from + (to - from) * x;
    if (k < 1) requestAnimationFrame(f);
  };
  requestAnimationFrame(f);
}

/* ── Effects: they are told what sounds; what they do with it is their business ── */
let bi = 0,
  si = 0,
  top = 0,
  gone: { q: number; els: SVGElement[]; back: number }[] = [],
  strung = false,
  out = 0;
const ungone = () => {
  gone = [];
  score.value?.querySelectorAll('.ash').forEach((g) => g.classList.remove('ash'));
};
function sound(w: ReturnType<typeof e.where>) {
  if (!stage?.on || w.state !== 'play') return;
  const V = view.value!.getBoundingClientRect(),
    up = paper.value!.offsetTop - top,
    L = loop.value,
    hued = hue.value !== 'none',
    sec = (q: number) => (w.media - map.sec(q)) / w.rate;
  // An effect that takes the notes away may wait some bars, so that they can still be read; never so many that a short passage ends first
  const late = stage.info?.eats
    ? fullBar * (L ? Math.min(settings.late, (L[1] - L[0] + 1) / 2) : settings.late)
    : 0;
  for (; si < pts.length && sec(pts[si].q + late) >= 0; si++) {
    const p = pts[si],
      age = sec(p.q + late),
      life = (map.sec(p.end) - map.sec(p.q)) / w.rate,
      y = up + p.y;
    if (p.rest) continue;
    if (age < 0.3 && y > -90 && y < H + 90)
      stage.note({
        els: p.all,
        hue: hued && p.hue >= 0 ? rgb(cols.value[p.hue]) : undefined,
        left: V.left,
        top: V.top,
        x: ox + p.x,
        y,
        life,
        age,
      });
    if (stage.info?.eats) {
      for (const g of p.all) {
        g.classList.remove('back');
        g.classList.add('ash');
      }
      gone.push({
        q: p.q,
        els: p.all,
        back: L || kids.value ? w.media + (Math.max(0.5, life * 1.08) + 0.3) * w.rate : Infinity,
      });
    }
  }
  // In a passage that repeats, the notes are needed again: they come back as soon as their smoke has gone
  while (gone.length && gone[0].back <= w.media)
    for (const g of gone.shift()!.els) {
      g.classList.remove('ash');
      g.classList.add('back');
    }
  const B = info.value!.band;
  while (bi < B.length && sec(B[bi][1]) > 0.3) bi++;
  for (; bi < B.length && sec(B[bi][1]) >= 0; bi++) stage.band(0.1);
}
/** The lines of the staffs on screen, for the effects that move them */
function lines() {
  const on = !!stage?.info?.staffs && phase.value === 'playing' && performance.now() > manual;
  if (on !== strung) {
    strung = on;
    score.value?.classList.toggle('strung', on);
    if (!on) stage?.staffs([]);
  }
  if (!on) return;
  const up = paper.value!.offsetTop - top,
    l: Staff[] = [];
  for (const s of sys)
    if (s.b + up > -60 && s.t + up < H + 60)
      l.push({ x0: ox + s.l, x1: ox + s.r, th: s.th, y: s.y.map((y) => y + up) });
  stage!.staffs(l);
}
function animate(w: ReturnType<typeof e.where>, dt: number, ms: number) {
  if (!stage) return;
  const t = view.value!.scrollTop;
  if (t !== top) {
    stage.shift(t - top);
    top = t;
  }
  sound(w);
  lines();
  stage.frame(dt);
  if (ms) stage.watch(ms);
  if (settings.fps && fps.value !== stage.fps) fps.value = stage.fps;
}
/** The smoke goes with the music, not at once */
function still() {
  if (!stage) return;
  lines();
  if (!stage.on) return;
  const id = ++out;
  glass.value?.classList.add('off');
  setTimeout(() => {
    if (id === out) {
      stage?.clear();
      glass.value?.classList.remove('off');
    }
  }, 320);
}
const fps = ref(0),
  look = () => {
    const p = props.card.palette;
    stage?.look({
      night: night.value,
      hued: hue.value !== 'none',
      ink: rgb(page.value.ink),
      palette: [rgb(p[0]), rgb(p[1]), rgb(p[2])],
    });
  };
async function effects() {
  if (!stage) return;
  ungone();
  const id = settings.fx,
    ok = await stage.use(id);
  look();
  lines();
  if (!ok && alive && settings.fx === id) {
    settings.fx = 'none';
    toast(t('This device cannot show that effect'));
  }
}
function theatre() {
  stage = new Director(glass.value!);
  stage.grade(settings.quality, settings.detail);
  stage.onLevel = (d) => {
    settings.detail = d;
  };
  stage.onGiveUp = () => {
    ungone();
    settings.fx = 'none';
    toast(t('I have turned the effects off to keep the music smooth'));
  };
  void effects();
}
watch(() => settings.fx, effects);
watch(
  () => [settings.paper, hue.value],
  () => {
    look();
    paint();
    draw();
  },
);
watch(
  () => settings.cursor,
  () => draw(),
);
watch(
  () => settings.quality,
  (q) => stage?.grade(q, settings.detail),
);

/* ── The ear: it listens while playing and speaks when it is over ── */
const ear = new Ear(),
  hears = computed(() => !hand && settings.ear),
  /** the guide sounds: what the microphone would take is the guide, and nobody is judged by that */ rests =
    computed(() => hears.value && solo.value),
  micError = ref(''),
  report = shallowRef<Report | null>(null),
  thinking = ref(false),
  told = shallowRef<{ q: number; h: Heard }[]>([]);
/** In a duet, which voice is the player's */
function swapVoice() {
  if (phase.value === 'playing') pause();
  if (phase.value !== 'ready') return;
  const at = pos.value;
  part.value = part.value === 1 ? 2 : 1;
  wanted.value = false;
  forget();
  drop();
  done.value = null;
  void patchState(props.card.id, { part: part.value });
  phase.value = 'loading';
  void open().then(() => {
    if (alive && phase.value === 'ready' && !loop.value) {
      pos.value = at;
      draw();
    }
  });
}
/** The solo is for the player: the guide is silent, and not even made, until it is asked for */
const wanted = ref(false),
  making = ref(false),
  made = ref(0),
  sings = computed(() => !!info.value?.solo.length),
  solo = computed(() => wanted.value && settings.volSolo > 0.02);
let unwanted = false,
  /** the guide came recorded, and is not made here */ given = false,
  /** it was made to be played in another way */ stale = false,
  resume = false,
  /** the music was waiting for the guide to begin */ due = false,
  /** the guide has sounded in this take */ clouded = false;
/** Not that long: the player goes on without it */
function without() {
  unwanted = true;
  making.value = false;
  wanted.value = false;
  if (resume) void play();
}
function setSolo(on = !solo.value) {
  wanted.value = on;
  if (on && settings.volSolo <= 0.02) settings.volSolo = 0.7;
  if (on) void conjure();
  if (rests.value && !warned) {
    warned = true;
    toast(t('While the guide sounds, I do not listen to you'));
  }
}
watch(solo, (on) => {
  if (on && phase.value === 'playing') clouded = true;
});
async function conjure() {
  if ((e.hasSolo && !stale) || making.value || led.value) return;
  // The music waits for it, and goes on from the same bar
  resume = phase.value === 'playing' || due;
  due = false;
  if (resume) halt();
  making.value = true;
  made.value = 0;
  unwanted = stale = false;
  try {
    const i = info.value!,
      x = await voice(
        await phrasedBy(props.card, i.played?.[0] ?? i.solo, part.value),
        (q) => map.sec(q),
        e.ctx,
        i.duration,
        (f) => (made.value = f),
      );
    if (alive) {
      made.value = 1;
      await e.join(x);
      if (rate.value !== 1) await e.prepare();
    }
  } catch {
    wanted.value = false;
    if (alive) toast(t('The guide flute could not be prepared'));
  } finally {
    if (!unwanted) making.value = false;
  }
  if (resume && alive && !unwanted && phase.value === 'ready') void play();
}
/** The guide, and the other voice of a duet, are made again */
watch(
  () => [settings.phrasing, settings.vibrato],
  async () => {
    if (given || !info.value) return;
    stale = true;
    if (info.value.second) {
      const go = phase.value === 'playing';
      if (go) halt();
      await accompany();
      if (rate.value !== 1) await e.prepare();
      if (go && alive && !wanted.value && phase.value === 'ready') void play();
    }
    if (wanted.value && alive) void conjure();
  },
);
let micAt = 0,
  judged = 0;
async function open_ear(): Promise<boolean> {
  if (ear.silent || ear.spoilt) ear.close(); // from the beginning: whoever had it may have let it go
  micError.value = '';
  micAt = performance.now();
  try {
    await e.unlock();
    await ear.open(e.ctx, e.output, phase.value !== 'playing');
    micAt = performance.now();
    ear.lab(settings.lab);
    if (!alive || !(settings.ear || led.value)) {
      ear.close();
      return false;
    }
    return true;
  } catch (x) {
    micError.value = (x as Error).message;
    settings.ear = false;
    return false;
  }
}
watch(
  () => settings.ear,
  (v) => {
    if (v && solo.value) {
      setSolo(false);
      toast(t('The guide is silent now: I could not tell it from you'));
    }
    volumes();
    if (v) void open_ear();
    else if (!led.value) ear.close();
  },
);
/* ── Listening back: only what the microphone took, with the score going by. Until another take begins or the piece is left. ── */
interface Kept {
  sound: AudioBuffer;
  /** moment of the audio clock where it begins */ at: number;
  run: (typeof e.log)[number];
  /** second of the recording where it was stopped */ end: number;
  level: number;
  /** how the clock of the microphone went */ health: Facts['health'];
  /** what is written beside it, if it is saved */ about: Omit<Facts, 'notes' | 'report'>;
  /** when the score followed the player: where they were at each second of the take */ steps?: Step[];
}
/** The last take, for whoever wants to send it to be looked at (core/recording.ts) */
const taken = shallowRef<{ raw: Raw; facts: Facts } | null>(null);
watch(
  () => settings.lab,
  (on) => {
    ear.lab(on);
    if (!on) taken.value = null;
  },
);
const kept = shallowRef<Kept | null>(null),
  /** Listening back instead of playing: until it is left, everything that plays, plays the take */
  review = ref(false),
  replaying = ref(false);
let takes = 0,
  late = 0,
  rest = 0;
function drop() {
  takes++;
  kept.value = taken.value = null;
  review.value = false;
  late = 0;
}
/** Called when stopping, before the engine forgets when each pass sounded */
async function saveTake() {
  const now = e.ctx.currentTime,
    id = ++takes,
    runs = laps().map((run) => ({
      run,
      end: Math.min(run.to, run.from + (now - e.lag - run.play) * run.rate),
    })),
    most = Math.max(0, ...runs.map((r) => r.end - r.run.from)),
    last = runs.reverse().find((r) => r.end - r.run.from >= most * 0.6);
  if (!ear.on || clouded || !last || most < 2) return;
  try {
    await new Promise((ok) => setTimeout(ok, 450)); // the last of it is still on its way
    const t = await ear.take(last.run.play - 0.5, now + 0.4);
    if (id !== takes || !alive || !t.x.length) return;
    // Opened when the music was already sounding, it is heard from there
    const { run } = last,
      before = Math.max(0, t.at - run.play) * run.rate;
    kept.value = {
      ...last,
      run: before > 0.1 ? { ...run, from: run.from + before, play: t.at } : run,
      ...sounding(t),
    };
  } catch {
    /* the microphone was closed meanwhile: there is nothing to listen to */
  }
}
function sounding({ x, at, rate, health }: Awaited<ReturnType<Ear['take']>>) {
  const sound = e.ctx.createBuffer(1, x.length, rate),
    y = sound.getChannelData(0),
    loud = [];
  for (let i = 0; i < x.length; i++) y[i] = x[i] / 32768;
  // Microphones hear from very little to a lot: all takes are heard at the same strength, whatever a knock may do
  for (let i = 0; i < x.length; i += 23) loud.push(Math.abs(y[i]));
  const peak = loud.sort((a, b) => a - b)[Math.floor(loud.length * 0.995)];
  return { sound, at, health, about: facts(1), level: Math.min(16, 0.4 / Math.max(peak, 1e-4)) };
}
/** The take as a file that any player opens: only who played, as loud as it is heard here */
function saveKept() {
  const k = kept.value;
  if (!k) return;
  const mic = Int16Array.from(
      k.sound.getChannelData(0),
      (v) => Math.max(-1, Math.min(1, v * k.level)) * 32767,
    ),
    x: Facts = {
      ...k.about,
      rate: k.run.speed,
      notes: [],
      report: report.value,
      health: k.health,
      output: stumbles(e.ctx),
    };
  void saveFile(fileName(x), wav({ mic, rate: k.sound.sampleRate }, x), 'audio/wav');
}
function listen(at?: number) {
  const k = kept.value;
  if (!k || phase.value !== 'ready' || making.value) return;
  jot.leave();
  sheet.value = '';
  done.value = null;
  // From the beginning, unless a bar was touched
  const chosen = at ?? (review.value || pos.value !== rest ? pos.value : null),
    s =
      chosen === null
        ? k.run.from
        : k.steps
          ? (k.steps.find((x) => x.i >= 0 && tune()[x.i].q >= chosen - 1e-3)?.t ?? k.run.from)
          : map.sec(chosen),
    a = s >= k.run.from - 0.01 && s < k.end - 0.5 ? s : k.run.from,
    media = k.steps ? along(k.steps, a, tune()) : a;
  review.value = true;
  // Nobody is listened to now, and an open microphone takes from the sound; `play` opens it again
  if (!thinking.value) ear.close();
  from = barAt(parsed.value!.bars, map.pos(media + 0.001));
  plans = [{ from: media, to: k.steps ? Infinity : k.end } as PassPlan];
  phase.value = 'playing';
  replaying.value = true;
  e.delay = speaker.value.delay;
  e.replay(
    k.sound,
    k.run.play + (a - k.run.from) / k.run.rate + (k.steps ? 0 : late || e.lag) - k.at,
    { from: a, to: k.end, rate: k.run.rate, speed: k.run.speed },
    k.level,
  );
  roll(k.run.speed);
}
const forget = () => {
  finger.clear();
  judged++;
  report.value = null;
  told.value = [];
  thinking.value = false;
};
/** What goes with a recording that is saved */
const facts = (speed: number): Omit<Facts, 'notes' | 'report'> => ({
  format: 1,
  piece: props.card.id,
  title: props.card.title,
  at: new Date().toISOString(),
  rate: speed,
  a4: settings.a4,
  sounding: {
    guide: solo.value,
    drone: !!props.card.made && settings.drone,
    band: props.card.made ? settings.volDrone : settings.volBand,
    click: settings.click ? settings.volClick : 0,
  },
  mic: { name: ear.name, settings: ear.track },
  trail: [...diary],
  output: stumbles(e.ctx),
  device: { agent: navigator.userAgent, rate: e.ctx.sampleRate, lag: e.lag, instrument: instrument.value.id },
});
/** With the speaker in the microphone it is known how long both of them take */
let timed = false;
function clocked(loop: number) {
  if (timed || kids.value) return;
  timed = true;
  timeSpeaker(loop, e.lag, ear.latency);
}
/** Judges the last time through, up to now. Called before the engine forgets it. */
async function assess(): Promise<Report | null> {
  const solo = info.value?.solo ?? [],
    now = e.ctx.currentTime - e.lag - 0.15,
    takes = sess.takes,
    top = ear.top,
    id = ++judged;
  lost = false;
  if (!ear.on || clouded || !solo.length) return null;
  const of = (l: (typeof e.log)[number]) =>
    solo.flatMap(([q, d, midi]) => {
      const a = map.sec(q),
        b = map.sec(q + d),
        t1 = l.play + (Math.min(b, l.to) - l.from) / l.rate;
      return a >= l.from - 0.02 && a < l.to - 0.02 && t1 < now
        ? [{ q, n: { t0: l.play + (a - l.from) / l.rate, t1, midi } as Expected }]
        : [];
    });
  const since = ear.since,
    runs = laps().map((l) => ({ l, x: of(l).filter((x) => x.n.t0 >= since) })),
    full = Math.max(0, ...runs.map((r) => r.x.length)),
    last = runs.reverse().find((r) => r.x.length >= full * 0.6);
  if (!last || last.x.length < 5) return null;
  thinking.value = true;
  try {
    await new Promise((ok) => setTimeout(ok, 450));
    const both = settings.lab ? ear.take(last.l.start - 0.3, now + 0.6, true) : null,
      about = facts(last.l.speed);
    const r = await ear.judge(
      last.x.map((x) => x.n),
      last.l.start - 0.3,
    );
    attach(
      takes,
      { rate: last.l.speed, from: barAt(parsed.value!.bars, map.pos(last.l.from + 0.01)).i },
      hearing(
        info.value!,
        last.x.map((x) => x.q),
        r,
        (q) => barAt(parsed.value!.bars, q).i,
        settings.a4,
      ),
    );
    if (id !== judged || !alive) return null;
    const b = await both;
    if (b?.y)
      taken.value = {
        raw: { mic: b.x, ref: b.y, rate: b.rate, at: b.at },
        facts: {
          ...about,
          notes: last.x.map(({ q, n }) => ({ q, ...n, t0: n.t0 - b.at, t1: n.t1 - b.at })),
          report: r,
          late: b.at > last.l.play + 0.5,
          health: b.health,
        },
      };
    if (r.leak) clocked(r.delay);
    if (r.deaf && top <= DEAD) {
      lost = true;
      ear.spoil();
    }
    report.value = r;
    late = r.deaf ? 0 : r.delay;
    told.value = r.deaf ? [] : last.x.map((x, i) => ({ q: x.q, h: r.notes[i] }));
    return r;
  } catch {
    return null;
  } finally {
    if (id === judged) thinking.value = false;
  }
}
/** Bars with mistakes count as bars that resist */
function resist() {
  const p = parsed.value!,
    bars = new Set(
      told.value.filter((t) => t.h.v === 'wrong' || t.h.v === 'missing').map((t) => barAt(p.bars, t.q).i),
    );
  if (!bars.size) return;
  const s = stateOf(props.card.id),
    h = { ...s.heat };
  for (const b of bars) h[b] = (h[b] ?? 0) + 1;
  void saveState({ ...s, heat: h });
}
const drawn = ref(0),
  off = (h: Heard) => h.v === 'ok' && Math.abs(h.off ?? 0) > LATE;
const pencil = computed(() => {
  void drawn.value;
  return kids.value
    ? []
    : told.value.flatMap(({ q, h }) => {
        const p =
          h.v === 'wrong' || h.v === 'missing' || off(h)
            ? pts.find((k) => !k.rest && Math.abs(k.q - q) < 0.01)
            : null;
        if (!p) return [];
        const w = p.box[1] - p.box[0],
          y = p.y,
          seed = Math.round(q * 24) + 7,
          up = y > (sys[p.s].t + sys[p.s].b) / 2;
        return [
          h.v === 'wrong'
            ? {
                q,
                d: circle(p.x, y, w * 1.25, w * 1.1, seed),
                x: p.x,
                y: up ? y + w * 2.5 : y - w * 1.6,
                t: NOTES[(((h.midi! + (profile.value?.transpose ?? 0)) % 12) + 12) % 12],
              }
            : h.v === 'missing'
              ? { q, d: brackets(p.x, y, w * 1.15, w * 1.15, seed), x: 0, y: 0, t: '' }
              : {
                  q,
                  d: arrow(p.x, up ? y + w * 1.9 : y - w * 1.9, h.off! > 0 ? 1 : -1, seed),
                  x: 0,
                  y: 0,
                  t: '',
                },
        ];
      });
});
const early = computed(() => told.value.filter((t) => off(t.h) && t.h.off! < 0).length),
  tardy = computed(() => told.value.filter((t) => off(t.h) && t.h.off! > 0).length);

/* ── Playing ─────────────────────────────────────────── */
useBusy(() => phase.value === 'playing');
let from: Bar,
  sess = fresh(),
  prev = 0,
  lastPass = 0,
  plans: (PassPlan | null)[] = [];
function fresh() {
  return {
    seconds: 0,
    min: Infinity,
    max: 0,
    start: Infinity,
    loops: 0,
    rate: 1,
    takes: [] as Take[],
    back: {} as Record<number, number>,
    /** times that the microphone listened, and whether somebody was playing in any, as far as is known */ mute: 0,
    loud: false,
  };
}
/** Every time through is written down, up to the bar where it ended: a passage taken from 60 to 90 % is more than its last lap */
function noteLap(n: number, to: number, whole = false) {
  const L = loop.value,
    a = L ? L[0] : from.i;
  if (to >= a) note(sess.takes, { rate: rateOf(n), from: a, to, whole, at: Date.now() });
}
const TARGET = 1;
function rateOf(n: number) {
  return ramp.on && loop.value
    ? Math.max(
        rate.value,
        Math.min(TARGET, Math.round((rate.value + Math.floor(n / ramp.every) * 0.05) * 100) / 100),
      )
    : rate.value;
}
/* A whole piece can be played round and round, if the way back was recorded (`round`, in core/types.ts). What happens at the end of a round is decided
   just before it comes: until then the player may change their mind. */
/** how many rounds; 0, until they say so */
const rounds = ref(1),
  /** what the player has said, while it sounds, about the end of this round */
  wish = ref<boolean | null>(null),
  /** the last one goes to its end already */
  ending = ref(false),
  round = computed(() => {
    const r = info.value?.round;
    return r && !hand && !only.value && r.until > 0 && r.until < r.to && r.to < (parsed.value?.end ?? 0)
      ? r
      : null;
  }),
  more = computed(() => wish.value ?? (rounds.value === 0 || lap.value + 1 < rounds.value)),
  turning = computed(
    () =>
      phase.value === 'playing' &&
      !!round.value &&
      !loop.value &&
      !replaying.value &&
      !trailing.value &&
      !counting.value,
  );
/* As on paper: a sign where the tune ends, with where to go from there, and another one where the ending begins. They are there only if they are going to
   be used. And, because whoever plays is reading and not counting, the last bars before it say what comes, and show the beginning */
const NEAR = 4,
  /** bars until the end of this round, when they are few: from then on it is decided */
  left = ref(0),
  /** the beginning, as it is written, to read it before being there */
  ahead = shallowRef<string[]>([]),
  signs = computed(() => {
    const r = round.value;
    if (
      !r ||
      loop.value ||
      (rounds.value === 1 && !(phase.value === 'playing' && (lap.value || wish.value))) ||
      trailing.value ||
      review.value
    )
      return [];
    const z = barAt(parsed.value!.bars, r.to).i,
      a = rects.value[z - 1],
      b = rects.value[z];
    return a?.w && b?.w
      ? [
          { x: a.x + a.w, y: over[z - 1], end: true },
          { x: b.x, y: over[z], end: false },
        ]
      : [];
  });
watch(
  () => left.value > 0 && more.value,
  (on) => {
    if (!on) return;
    const s = rects.value[barAt(parsed.value!.bars, tuneQ()).i]?.s ?? 0,
      all = [...score.value!.querySelectorAll('.sys')];
    ahead.value = all
      .slice(s, s + (W < 640 && H >= 700 ? 2 : 1))
      .map((d) => d.innerHTML.replace(/(<g[^>]*?) id="[^"]*"/g, '$1'));
  },
);
const roundsSaid = (n: number) => (n ? plural(n, 'round', 'rounds') : t('Until I stop'));
/** The rounds as they were played: the end of the last one goes with it */
const laps = () =>
  e.log.reduce<(typeof e.log)[number][]>((l, x) => {
    if (x.on && l.length) l[l.length - 1] = { ...l[l.length - 1], to: x.to };
    else l.push(x);
    return l;
  }, []);
function plan(n: number): PassPlan | null {
  if (plans[n] !== undefined) return plans[n];
  const x = laid(n),
    r = loop.value ? null : round.value;
  if (!r) return (plans[n] = x);
  const Z = map.sec(r.to),
    was = plans[n - 1];
  if (n === 0) {
    if (!x || x.from >= Z - 1.5) ending.value = true;
    else {
      x.to = Z;
      x.tail = 0.3;
      x.clicks = x.clicks.filter((c) => c.at < Z - 1e-3);
    }
    return (plans[0] = x);
  }
  if (!was || was.to > Z + 1e-3 || ending.value) return (plans[n] = null);
  const on = more.value,
    [a, z] = on ? [0, r.to] : [r.to, parsed.value!.end];
  if (!on) ending.value = true;
  return (plans[n] = {
    from: map.sec(a),
    to: map.sec(z),
    rate: rateOf(n),
    count: [],
    accents: 1,
    countLength: 0,
    tail: on ? 0.3 : Math.max(0.3, (info.value!.duration - map.sec(z)) / rateOf(n) - 0.05),
    clicks: knocks(map.sec(a), map.sec(z)),
    join: on ? { at: r.at, until: map.sec(r.until) } : 'on',
  });
}
/** The metronome between two seconds of the recording */
const knocks = (from: number, to: number) =>
  parsed
    .value!.bars.flatMap((b) =>
      clicksOf(b, fullBar, beat.value, clicked.value).map(({ q, soft }, k) => ({
        at: map.sec(q),
        soft,
        strong: k === 0 && (b.i > 0 || b.end - b.q >= fullBar - 1e-6),
      })),
    )
    .filter((c) => c.at >= from - 1e-3 && c.at < to - 1e-3);
function laid(n: number): PassPlan | null {
  const p = parsed.value!,
    L = loop.value,
    a = L ? p.bars[L[0]] : from,
    z = L ? p.bars[L[1]].end : p.end;
  if (!L && n > 0) return null;
  const r = rateOf(n),
    first = p.events.find((x) => !x.rest)?.q ?? 0,
    intro = a.i === 0 && first >= fullBar - 1e-6,
    // A bar of one click is not a count
    pulse = Math.min(clicked.value, beat.value);
  const c = countIn(
    map,
    p.bars,
    a,
    n === 0 ? (intro || only.value ? 0 : settings.countIn) : settings.loopBreath ? 1 : 0,
    r,
    fullBar,
    pulse,
  );
  const A = map.sec(a.q),
    Z = map.sec(z),
    clicks = p.bars
      .filter((b) => b.q >= a.q - 1e-6 && b.q < z - 1e-6)
      .flatMap((b) =>
        clicksOf(b, fullBar, beat.value, clicked.value).map(({ q, soft }, k) => ({
          at: map.sec(q),
          soft,
          strong: k === 0 && (b.i > 0 || b.end - b.q >= fullBar - 1e-6),
        })),
      );
  return {
    from: Math.max(0, A),
    to: Z,
    rate: r,
    count: c.beats.map((b) => b.at),
    accents: Math.max(1, Math.round(fullBar / pulse)),
    countLength: c.length,
    tail: L ? 0.3 : Math.max(0.3, ((info.value!.round ? info.value!.duration : e.duration) - Z) / r - 0.05),
    clicks,
  };
}
/** ms with nobody touching a score that does not sound */
const DOZE = 12000;
let readying = false,
  lowered = false,
  lost = false;
/** Before the first note the microphone has to be hearing: once there is music it is not asked for again */
async function prick(): Promise<void> {
  const slow = setTimeout(() => toast(t('Preparing the microphone…')), 700);
  readying = true;
  try {
    const ok = await open_ear();
    if (ok) await ear.ready();
    if (!ok) {
      toast(t(micError.value || 'The microphone could not be opened'));
      if (led.value) setLed(false);
    } else if (!led.value && ear.silent) {
      ear.close();
      toast(t('Nothing comes in through the microphone. In the tuner you can try it and see why.'));
    } else if (!led.value && ear.call && !lowered) {
      lowered = true;
      toast(
        t(
          'This device only hears you as in a call, and turns the music down. Without “Listen to me play” it sounds as always.',
        ),
      );
    }
  } finally {
    clearTimeout(slow);
    readying = false;
  }
}
async function play(at?: number) {
  if (review.value) return listen(at);
  if (phase.value !== 'ready' || picking.value || coming.value || making.value || readying) return;
  const p = parsed.value!;
  jot.leave();
  sheet.value = '';
  done.value = null;
  forget();
  drop();
  heardOut.value = false;
  if ((rests.value && !led.value) || only.value) ear.close(); // there is nothing to listen to
  if (!only.value && (led.value || (hears.value && !rests.value)) && sings.value) {
    await prick();
    if (!alive || phase.value !== 'ready') return;
  }
  if (hand) {
    await e.unlock().catch(() => {});
    if (!alive || phase.value !== 'ready') return;
    if (!finger.timed()) return spell(at ?? pos.value);
  }
  if (led.value) return pursue(at ?? pos.value);
  clouded = solo.value;
  tried.value = !only.value;
  ended.value = null;
  stops.value = [];
  from = barAt(p.bars, at ?? pos.value);
  if (!loop.value && from.i === p.bars.length - 1) from = p.bars[0];
  plans = [];
  wish.value = null;
  left.value = 0;
  ending.value = false;
  lap.value = 0;
  const slow = rate.value !== 1 || (ramp.on && !!loop.value && rate.value < TARGET);
  try {
    phase.value = 'playing';
    e.delay = speaker.value.delay;
    e.tuning = settings.a4 / 440;
    volumes();
    await e.start(plan, slow, settings.wait);
  } catch (x) {
    phase.value = 'ready';
    toast(t('The audio could not be started: ') + (x instanceof Error ? x.message : x));
    return;
  }
  if (!alive || phase.value !== 'playing') {
    e.stop();
    return;
  }
  ear.clear();
  if (hand) finger.begin(plan(0)!, e.log[0].rate);
  roll(rateOf(0));
  sess.rate = live.value;
}
/** From here on the page moves with the sound */
function roll(speed: number) {
  prev = 0;
  lastPass = 0;
  lap.value = 0;
  live.value = speed;
  idx = 0;
  lastSys = -1;
  manual = 0;
  seek();
  out++;
  glass.value?.classList.remove('off');
  stage?.clear();
  ungone();
  cancelAnimationFrame(raf);
  raf = requestAnimationFrame(tick);
}
/** Where the tune begins */
const tuneQ = () => parsed.value!.events.find((x) => !x.rest)?.q ?? 0,
  silentBars = computed(() => (parsed.value ? barAt(parsed.value.bars, tuneQ()).i : 0));
function seek(q = map.pos(plans[lastPass]?.from ?? 0)) {
  bi = 0;
  si = 0;
  while (si < pts.length && pts[si].q < q - 1e-3) si++;
  top = view.value!.scrollTop;
}
function tick(t: number) {
  if (phase.value !== 'playing') return;
  raf = requestAnimationFrame(tick);
  const w = where(),
    q = map.pos(w.media),
    ms = prev ? t - prev : 0,
    dt = Math.min(0.1, ms / 1000);
  prev = t;
  if (w.state === 'count') {
    counting.value = true;
    count.value =
      w.beat < 0 ? 0 : (w.beat % Math.max(1, Math.round(fullBar / Math.min(clicked.value, beat.value)))) + 1;
  } else counting.value = false;
  const turn = turning.value && round.value && w.state === 'play' ? round.value.to : 0;
  if (q < turn - 1e-3) {
    const n = barAt(parsed.value!.bars, turn).i - barAt(parsed.value!.bars, q).i;
    left.value = n <= NEAR ? n : 0;
  } else left.value = 0;
  if (w.pass !== lastPass && plans[w.pass]?.join) {
    // Another round, or the end of this one: nothing stops
    const { join } = plans[w.pass]!;
    if (join !== 'on') {
      noteLap(lastPass, parsed.value!.bars.length - 1, from.i <= barAt(parsed.value!.bars, tuneQ()).i);
      from = parsed.value!.bars[0];
      lap.value++;
      wish.value = null;
      sess.loops++;
      idx = 0;
      lastSys = -1;
    }
    lastPass = w.pass;
    if (join !== 'on') {
      seek();
      ungone();
    }
  } else if (w.pass !== lastPass) {
    if (hand) {
      if (finger.lap()) return void conclude();
      finger.begin(plan(w.pass)!, w.rate);
    } else if (loop.value) noteLap(lastPass, loop.value[1]);
    lastPass = w.pass;
    lap.value = w.pass;
    live.value = w.speed;
    sess.rate = w.speed;
    sess.loops++;
    if (!hand) heat(...loop.value!);
    idx = 0;
    lastSys = -1;
    seek();
    ungone();
  }
  const busy = !trailing.value || (!waiting.value && !idle());
  if (
    busy &&
    !replaying.value &&
    !only.value &&
    w.state === 'play' &&
    w.media < (plans[w.pass]?.to ?? Infinity)
  ) {
    sess.seconds += dt;
    sess.start = Math.min(sess.start, from.q);
    sess.min = Math.min(sess.min, q);
    sess.max = Math.max(sess.max, q);
  }
  draw(false, dt);
  animate(w, dt, ms);
  if (hand) finger.pass(performance.now());
  if (trailing.value) return watchful();
  if (w.state !== 'done') return;
  if (replaying.value) {
    halt();
    const k = kept.value!;
    pos.value = barAt(
      parsed.value!.bars,
      map.pos((k.steps ? along(k.steps, 0.1, tune()) : k.run.from) + 0.001),
    ).q;
    draw();
    if (ended.value) close_review();
  } else void finish();
}
function halt() {
  if (phase.value !== 'playing') return;
  const w = where(),
    q = map.pos(w.media);
  if (trailing.value) {
    trailing.value = false;
    if (!hand) ear.leave();
  }
  e.stop();
  cancelAnimationFrame(raf);
  phase.value = 'ready';
  counting.value = false;
  lit?.els.forEach((g) => g.classList.remove('on'));
  say(null);
  lit = null;
  ungone();
  still();
  const back = replaying.value;
  replaying.value = false;
  if (back) live.value = rate.value;
  pos.value =
    loop.value && !back
      ? parsed.value!.bars[loop.value[0]].q
      : w.state === 'count'
        ? from.q
        : barAt(parsed.value!.bars, q).q;
  draw();
  rest = pos.value;
}
function pause() {
  if (phase.value !== 'playing') return;
  if (hand) return void conclude();
  if (only.value) return map.pos(where().media) >= parsed.value!.end - 1e-3 ? void finish() : halt();
  if (replaying.value || trailing.value) {
    if (trailing.value) void saveTrail();
    halt();
    return;
  }
  const w = e.where(),
    q = map.pos(w.media),
    b = barAt(parsed.value!.bars, q);
  if (!loop.value && q >= parsed.value!.end - 1e-3) {
    void finish();
    return;
  } // only the last note was still ringing
  if (w.state === 'play') noteLap(w.pass, b.i);
  const s = sess;
  if (ear.on && !clouded) s.mute++;
  else s.loud = true;
  if (ear.on && alive && !document.hidden)
    void assess().then((r) => {
      if (!r?.nobody) s.loud = true;
      if (r?.deaf)
        toast(
          lost
            ? t('Nothing came in through the microphone. Play it again: I will ask for it in another way')
            : r.nobody
              ? t('I have not heard you play')
              : t('I could not hear you well this time. Try headphones, or get closer to the microphone'),
        );
      else if (r) resist();
    });
  void saveTake();
  halt();
  if (sess.seconds > 3 && !loop.value) heat(b.i, b.i);
}
/** What the teacher asks for before the first note. Then they are quiet. */
const hint = ref('');
let briefed = false;
watch(phase, (x) => {
  if (x === 'playing') hint.value = '';
  const p = parsed.value,
    i = info.value;
  if (x !== 'ready' || briefed || only.value || !p || !i) return;
  briefed = true;
  if (hand) return;
  if (!kids.value && (settings.shown || !coarse)) void nextTick(guided);
  measured(i.id, i.bars);
  if (teaching.value && kids.value) hint.value = route.lesson ? phrase('kidReady') : '';
  else if (teaching.value && (!loop.value || pending.value))
    hint.value = briefing(
      i,
      (q) => barAt(p.bars, q).i + 1,
      (q) => map.sec(q),
      route.lesson,
    );
});
const toggle = () => (phase.value === 'playing' ? pause() : void play());
function heat(a: number, b: number) {
  const s = stateOf(props.card.id),
    h = { ...s.heat };
  for (let i = a; i <= b; i++) h[i] = (h[i] ?? 0) + 1;
  void saveState({ ...s, heat: h });
}

/** One session is one visit to the stand, or one time through the piece */
async function closeSession(completed: boolean, unsure = false): Promise<Session | null> {
  const s = sess,
    p = parsed.value;
  sess = fresh();
  if (hand || only.value) return null; // nobody has played it
  if (!p || !profile.value || (s.seconds < 8 && !completed)) return null;
  return record({
    profile: profile.value.id,
    piece: props.card.id,
    title: props.card.title,
    at: Date.now(),
    seconds: Math.round(s.seconds),
    rate: s.rate,
    from: barAt(p.bars, Math.min(s.min, p.end)).i,
    to: barAt(p.bars, s.max).i,
    completed,
    solo: solo.value,
    loops: s.loops,
    takes: s.takes,
    ...(Object.keys(s.back).length ? { back: s.back } : {}),
    ...(unsure || (!completed && s.mute && !s.loud) ? { unsure: true } : {}),
  });
}
async function finish() {
  if (hand) return conclude(true);
  if (only.value) return heard();
  const p = parsed.value!,
    first = p.events.find((x) => !x.rest)?.q ?? 0,
    own = trailing.value,
    whole =
      !loop.value && sess.start <= barAt(p.bars, first).q + 1e-6 && (!own || steps.length > pts.length * 0.4);
  if (own) void saveTrail();
  else {
    noteLap(lastPass, loop.value?.[1] ?? p.bars.length - 1, whole);
    void saveTake();
  }
  const verdict = own ? Promise.resolve(null) : assess();
  halt();
  rest = pos.value = 0;
  lastSys = -1;
  manual = 0;
  draw();
  // Having reached the end proves nothing: it may have sounded for nobody. Children are not asked.
  const listened = !own && ear.on && !clouded,
    s = await closeSession(whole, whole ? !own && !kids.value : listened),
    more = whole && after.value;
  if (more && s) passed.push(s);
  if (whole && s && !more) ended.value = done.value = s;
  if (more) {
    await verdict;
    if (alive) {
      coming.value = more;
      leaving = window.setTimeout(proceed, 5000);
    }
  }
  const r = await verdict;
  if (!r || r.deaf) {
    if (r && lost)
      toast(t('Nothing came in through the microphone. Play it again: I will ask for it in another way'));
    if (s && !whole && !r?.nobody) await saveRating(s);
    return;
  }
  resist();
  if (s && whole) {
    const x = { ...s, unsure: undefined, accuracy: r.accuracy, rating: ratingFor(r.accuracy) };
    await saveRating(x);
    passed = passed.filter((y) => y.id !== s.id);
    if (!more) vouch();
    if (done.value?.id === s.id) done.value = x;
    if (ended.value?.id === s.id) ended.value = x;
  } else if (s) await saveRating(s);
}
/** The player says that this was played, and with it the movements that led here */
function vouch() {
  for (const s of passed) void saveRating(s);
  passed = [];
}
async function confirm() {
  const s = done.value;
  if (!s) return;
  ended.value = done.value = { ...s, unsure: undefined };
  await saveRating(s);
  vouch();
}
/** It was only being listened to: it is taken away, and nothing is left of it */
function unplayed() {
  const l = [...passed, ...(done.value ? [done.value] : [])];
  passed = [];
  done.value = ended.value = null;
  tried.value = false;
  forget();
  for (const s of new Map(l.map((x) => [x.id, x])).values()) void dropSession(s);
  toast(t('It is not written down as played'));
}
/* ── Only listening ──────────────────────────────────── */
/** What the player had chosen, to give it back afterwards */
let had: { rate: number; loop: [number, number] | null; guide: boolean } | null = null;
function hark() {
  if (phase.value !== 'ready' || making.value || hand) return;
  if (review.value) close_review();
  if (!had) {
    void closeSession(false);
    had = { rate: rate.value, loop: loop.value, guide: wanted.value };
  }
  only.value = true;
  done.value = ended.value = null;
  forget();
  picking.value = 0;
  loop.value = null;
  rate.value = live.value = 1;
  pos.value = 0;
  draw();
  if (settings.volSolo <= 0.02) settings.volSolo = 0.7;
  wanted.value = sings.value;
  if (!sings.value || (e.hasSolo && !stale)) return void play(0);
  due = true;
  void conjure();
}
/** To the end: and now, perhaps, it is their turn */
function heard() {
  halt();
  pos.value = 0;
  lastSys = -1;
  manual = 0;
  draw();
  if (after.value) {
    coming.value = after.value;
    leaving = window.setTimeout(proceed, 2500);
  } else heardOut.value = true;
}
function mine() {
  if (phase.value === 'playing') halt();
  only.value = heardOut.value = false;
  route.listen = false;
  const x = had;
  had = null;
  wanted.value = !!x?.guide;
  rate.value = live.value = x?.rate ?? startRate;
  loop.value = x?.loop ?? null;
  pos.value = loop.value ? parsed.value!.bars[loop.value[0]].q : 0;
  lastSys = -1;
  draw();
}
/** In a whole work, the movement that follows: after a breath it starts by itself */
const work = computed(() => works.value.find((w) => w.moves?.some((m) => m.id === props.card.id)) ?? null),
  after = computed(() => {
    const l = work.value?.moves;
    return route.suite && l ? (l[l.findIndex((m) => m.id === props.card.id) + 1] ?? null) : null;
  }),
  coming = shallowRef<PieceCard | null>(null);
let leaving = 0;
/** The last time through to the end, until something else is played: what was said of it can be come back to */
const ended = shallowRef<Session | null>(null),
  tried = ref(false);
function close_review() {
  review.value = false;
  if (ended.value) done.value = ended.value;
}
/** Going back to a place that resisted, as a part of the class */
const pending = computed(() =>
  route.lesson && !kids.value && loop.value
    ? today.value.steps.find((s) => !!s.bars && s.piece === props.card.id && `${s.bars}` === `${loop.value}`)
    : undefined,
);
/** In class nobody is left without knowing what comes now: whenever nothing sounds, the teacher says it, and a button does it */
const turn = computed<{ says: string; label: string; icon: string; go: () => void } | null>(() => {
  const i = info.value,
    s = ended.value,
    r = report.value && !report.value.deaf ? report.value : null;
  if (only.value || !teaching.value || !route.lesson || !i || phase.value !== 'ready' || led.value)
    return null;
  if (kids.value)
    return tried.value && !ended.value
      ? { says: phrase('kidStopped'), label: t('Go on from here'), icon: 'play', go: () => void play() }
      : null;
  if (review.value)
    return { says: phrase('heard'), label: t('Go on with the class'), icon: 'class', go: close_review };
  if (s && !s.rating)
    return {
      says: t('And how did it go? Be honest: it is for you.'),
      label: t('Tell how it went'),
      icon: 'class',
      go: () => (done.value = s),
    };
  if (s) {
    const o = verdict(s, i.bars),
      next = upcoming.value;
    return {
      says: order(o, s.rating!),
      label: command(o, next),
      icon: SIGNS[o.do],
      go: () =>
        o.do !== 'on'
          ? again(o.rate, o.do === 'bars' ? o.bars : undefined)
          : next
            ? onward(next)
            : void back(),
    };
  }
  if (pending.value && (lap.value > 0 || r) && !report.value?.nobody) {
    const slow = nextRate(rate.value, 'lost'),
      next = upcoming.value,
      ok = !r || r.accuracy >= 0.9;
    // Slower once, and that is all: it is one more day, and there will be others
    if (!ok && slow >= Math.max(0.5, (pending.value.rate ?? pace(i.id)) - 0.16))
      return {
        says: phrase('slower', Math.round(slow * 100)),
        label: t('Again at {0}%', Math.round(slow * 100)),
        icon: 'loop',
        go: () => again(slow, loop.value!),
      };
    const won = ok
      ? news(i.id, { piece: i.id, at: Date.now(), takes: sess.takes, completed: false, rate: sess.rate })
      : pending.value.kind !== 'recall'
        ? `${phrase('enough')} ${phrase('given')}`
        : phrase('placeStill', whereIs({ piece: i.id, bars: pending.value.bars! }, true));
    return {
      says: ok ? `${won} ${phrase('on')}`.trim() : won,
      label: command({ do: 'on' }, next),
      icon: SIGNS.on,
      go: () => (next ? onward(next) : void back()),
    };
  }
  if (loop.value && lap.value > 0 && !report.value?.nobody) {
    const slow = nextRate(rate.value, 'lost');
    return r && r.accuracy < 0.85 && slow < rate.value
      ? {
          says: phrase('slower', Math.round(slow * 100)),
          label: t('Again at {0}%', Math.round(slow * 100)),
          icon: 'loop',
          go: () => again(slow, loop.value!),
        }
      : { says: phrase('whole'), label: t('Now, the whole thing'), icon: 'play', go: () => again() };
  }
  if (!tried.value) return null;
  // Where it went wrong this time, if that was heard. One slip is nothing.
  const bad: Record<number, number> = {};
  for (const x of told.value)
    if (x.h.v === 'wrong' || x.h.v === 'missing') {
      const b = barAt(parsed.value!.bars, x.q).i;
      bad[b] = (bad[b] ?? 0) + 3; // once is enough: there is no other time to compare with
    }
  const bars = r && !loop.value && r.wrong + r.missing > 1 ? hardest(bad, i.bars) : null;
  if (bars) {
    const o = { do: 'bars', bars, rate: Math.min(rate.value, 0.9) } as const;
    return {
      says: order(o, 'some'),
      label: command(o),
      icon: 'loop',
      go: () => again(o.rate, bars),
    };
  }
  return { says: phrase('stopped'), label: t('Go on from here'), icon: 'play', go: () => void play() };
});
const onward = (x: Item) => void onto(x, true);
const upcoming = computed(() =>
  route.lesson ? (kids.value ? null : nextInClass(props.card.id)) : undefined,
);

/* ── What each button does: the first times, and in the options for whoever asks ── */
const STOPS: Stop[] = [
  {
    id: 'options',
    at: '.ctl .mn1',
    name: 'Options',
    says: 'Everything else is here: that the score follows you, listening to the piece, repeating a passage, the guide, the metronome, the volumes and the microphone. What you turn on is seen on the score, and is turned off there with a touch.',
  },
  {
    id: 'speed',
    at: '.ctl .sp1',
    name: 'Speed',
    says: 'Slower or faster, without changing the pitch. Go down until it comes out, and climb from there.',
  },
];
const HELP: Record<string, string> = {
  band: 'The band goes at the speed that you choose, and you go with it.',
  follow:
    'The score listens to you and goes where you go, at your own pace. Nothing else sounds: it is the best way to study something new.',
  hark: 'The whole piece with your part, at its speed, while you follow it on the page. It is not written down as played.',
  loop: 'Choose the first bar and the last one of what resists you, and it goes round and round, also speeding up by itself.',
  guide:
    'It plays your part, to learn how it goes. While it sounds I do not listen to you, so take it away when you know the tune.',
  click:
    'It marks the beat along with the music, also in the middle of the piece. How loud it is and how often it knocks, in the volumes.',
  drone: 'A held note under the exercise, to hear whether you are in tune.',
  mix: 'How loud each thing sounds, the metronome, how many clicks it gives in each bar, and the count before beginning.',
  ear: 'The microphone listens to you while you play. When you stop, the score shows which notes came out different, and you can hear yourself.',
  pencil: 'Breaths, fingerings, circles and words, as on paper. They stay in this score.',
};
/** The way of playing, of the three */
const ways = computed<Way[]>(() =>
  phase.value !== 'ready' || hand || !sings.value || only.value || review.value || done.value
    ? []
    : [
        {
          id: 'band',
          icon: 'music',
          name: e.hasBand && !props.card.made ? t('With the band') : t('At a set speed'),
          on: !led.value,
          go: () => shut(() => led.value && setLed(false)),
        },
        {
          id: 'follow',
          icon: 'follow',
          name: t('Follow me'),
          on: led.value,
          go: () => shut(() => !led.value && setLed(true)),
        },
        ...(props.card.made
          ? []
          : [{ id: 'hark', icon: 'ear', name: t('Just listen'), on: false, go: () => shut(hark) }]),
      ],
);
function shut(then: () => void) {
  sheet.value = '';
  then();
}
/** What else can be asked for now: what does not belong here is not in the list */
const groups = computed(() => {
  const ready = phase.value === 'ready' && !done.value,
    own = !hand && !only.value && !review.value,
    door = (id: typeof sheet.value, icon: string, name: string, value?: string): Option => ({
      id,
      icon,
      name,
      value,
      go: () => (sheet.value = id),
    }),
    sound: (Option | false)[] = [
      ready &&
        !only.value &&
        !review.value &&
        !led.value &&
        !f.trial && {
          id: 'loop',
          icon: 'loop',
          name: t('Repeat'),
          value: loop.value || (round.value && rounds.value !== 1) ? label.value : '',
          go: again_and_again,
        },
      own &&
        sings.value &&
        !led.value && {
          id: 'guide',
          icon: solo.value ? 'music' : 'nomusic',
          name: props.card.instrument === 'Solo' ? t('The guide') : t('{0} guide', t(leads.value)),
          on: solo.value,
          go: () => {
            setSolo();
            if (making.value) sheet.value = ''; // how it goes is told on the score
          },
        },
      ready &&
        own &&
        !!props.card.duo && {
          id: 'voice',
          icon: 'swap',
          name: t('Change parts'),
          value: t('Part {0}', part.value),
          go: () => void swapVoice(),
        },
      !led.value && {
        id: 'click',
        icon: 'metronome',
        name: t('Metronome'),
        on: settings.click,
        go: () => (settings.click = !settings.click),
      },
      !!props.card.made &&
        !led.value &&
        own && {
          id: 'drone',
          icon: 'fork',
          name: t('Drone'),
          on: settings.drone,
          go: () => setDrone(!settings.drone),
        },
      door('mix', 'volume', t('Volumes and count-in')),
    ],
    page: (Option | false)[] = [
      own &&
        !!info.value?.solo.length &&
        door('ear', 'mic', t('Listen to me play'), settings.ear && !rests.value ? t('Yes') : ''),
      own && !jot.on && { id: 'pencil', icon: 'pencil', name: t('Write on the score'), go: jots },
      door('view', 'text', t('Size and look')),
      !hand && door('print', 'file', t('Print it or save it as a PDF')),
      door('speaker', 'speaker', t('Speaker and delay')),
      !hand && door('help', 'help', t('What each button does')),
    ];
  return [
    { title: t('How it sounds'), rows: sound.filter((x) => !!x) },
    ...(ready ? [{ title: t('Microphone and score'), rows: page.filter((x) => !!x) }] : []),
  ];
});
/** What is on, on the score: it is known without opening anything, and goes away with a touch */
const chips = computed(() => {
  const ready = phase.value === 'ready',
    l: (Option | false)[] = [
      ready &&
        !led.value &&
        !f.trial &&
        !!(loop.value || (round.value && rounds.value !== 1)) && {
          id: 'loop',
          icon: 'loop',
          name: label.value,
          go: again_and_again,
        },
      led.value && {
        id: 'follow',
        icon: 'follow',
        name: t('Follow me'),
        on: true,
        go: () => setLed(false),
      },
      solo.value &&
        !led.value && {
          id: 'guide',
          icon: 'music',
          name: t('Guide'),
          on: true,
          go: () => setSolo(false),
        },
      settings.click &&
        !led.value && {
          id: 'click',
          icon: 'metronome',
          name: t('Metronome'),
          on: true,
          go: () => (settings.click = false),
        },
      !!props.card.made &&
        settings.drone &&
        !led.value && {
          id: 'drone',
          icon: 'fork',
          name: t('Drone'),
          on: true,
          go: () => setDrone(false),
        },
      ready &&
        !!props.card.duo &&
        part.value === 2 && {
          id: 'voice',
          icon: 'swap',
          name: t('Part {0}', 2),
          on: true,
          go: () => void swapVoice(),
        },
      ready &&
        settings.ear &&
        !rests.value &&
        !led.value && {
          id: 'ear',
          icon: 'mic',
          name: t('I listen to you'),
          go: () => (sheet.value = 'ear'),
        },
    ];
  return l.filter((x) => !!x);
});
/** From the passage that is chosen, or how many rounds, or choosing one */
function again_and_again() {
  if (loop.value) sheet.value = 'loop';
  else if (round.value) sheet.value = 'rounds';
  else pick();
}
const helped = computed(() =>
  [...ways.value, ...groups.value.flatMap((g) => g.rows)].flatMap((x) =>
    HELP[x.id] ? [{ ...x, says: t(HELP[x.id]) }] : [],
  ),
);
const stops = shallowRef<Stop[]>([]);
/** One each time the stand is opened, until all have been told */
function guided() {
  const l = STOPS.filter((s) => !settings.told.includes(s.id) && document.querySelector(s.at));
  stops.value = l.slice(0, 1).map((s) => ({ ...s, name: t(s.name), says: t(s.says) }));
}
function seen(all: boolean) {
  const [now, ...rest] = stops.value;
  if (now && !settings.told.includes(now.id)) settings.told = [...settings.told, now.id];
  stops.value = all ? [] : rest;
}
function proceed() {
  clearTimeout(leaving);
  if (coming.value && alive && led.value) void patchState(coming.value.id, { follow: true });
  if (coming.value && alive)
    void swap({
      piece: coming.value.id,
      stand: true,
      suite: true,
      flowing: true,
      listen: only.value,
      loop: null,
    });
}
function stay() {
  clearTimeout(leaving);
  coming.value = null;
}
function again(r?: number, passage?: [number, number]) {
  done.value = null;
  if (r) setRate(r);
  if (passage) setLoop(passage);
  else {
    loop.value = null;
    pos.value = 0;
  }
  void play();
}

/* ── The score follows the player (audio/follow.ts): nothing sounds, and the time is theirs ── */
/** Chosen for this piece. Children do not have it: they are not asked for the microphone */
const chosen = ref(!!st.follow),
  led = computed(() => !hand && !only.value && chosen.value && sings.value && !kids.value),
  trailing = ref(false),
  /** the microphone is open and gives nothing */ deaf = ref(false),
  /** listening, and nothing has been played yet */ waiting = ref(false);
let steps: Step[] = [],
  since = 0,
  notes: ReturnType<typeof lead> | null = null;
/** The notes of the player, with their seconds in the recording: the measure of what is long and what is short */
const tune = () =>
  (notes ??= lead(info.value!.solo, map, parsed.value!.bars).filter(
    // With a finger, a chord is its highest note
    (n, i, l) => !hand || !l.some((x, k) => Math.abs(x.q - n.q) < 1e-3 && (x.midi - n.midi || i - k) > 0),
  ));
/** The way of the player through the score, now or in the take that is being heard again */
const trail = () => (trailing.value ? steps : replaying.value ? (kept.value?.steps ?? null) : null);
function where(): Where {
  const l = trail();
  if (!l) return e.where();
  const w = trailing.value ? null : e.where(),
    t = w ? w.media : e.ctx.currentTime,
    media = along(l, t, tune());
  return {
    state: w?.state === 'done' ? 'done' : 'play',
    media,
    pass: 0,
    rate: 1 / (l.findLast((s) => s.t <= t) ?? l[0]).pace,
    speed: 1,
    beat: -1,
  };
}
function setLed(on: boolean) {
  if (phase.value === 'playing') pause();
  chosen.value = on;
  void patchState(props.card.id, { follow: on || undefined });
  micError.value = '';
  if (on) {
    loop.value = null;
    // Better to know now than with the instrument at the lips
    void open_ear().then((ok) => {
      if (ok || !alive || !chosen.value) return;
      toast(t(micError.value || 'The microphone could not be opened'));
      setLed(false);
    });
  } else if (!settings.ear) ear.close();
  lastSys = -1;
  draw();
}
/** The note of the player where a bar begins, or the first one after it */
function firstOf(q: number) {
  const i = tune().findIndex((n) => n.q >= q - 1e-3);
  return i < 0 ? tune().length - 1 : i;
}
function pursue(at: number) {
  const p = parsed.value!;
  from = barAt(p.bars, at);
  if (from.i === p.bars.length - 1) from = p.bars[0];
  const i = firstOf(from.q),
    now = e.ctx.currentTime;
  settings.led = true;
  phase.value = 'playing';
  trailing.value = waiting.value = true;
  deaf.value = false;
  since = now;
  steps = [{ t: now, on: now, i: i - 1, wait: i, pace: 1.1, quiet: true }];
  zone.value = null;
  smooth = tune()[i].q;
  ear.clear();
  ear.follow(tune(), i, placed);
  plans = [{ from: tune()[i].t0, to: Infinity } as PassPlan];
  roll(1);
}
function placed(x: Place) {
  if (!trailing.value || x.at <= since) return; // it was on its way when they said where they are going
  const was = steps.at(-1)!,
    same = x.i === was.i;
  if (!same) waiting.value = false;
  const bars = parsed.value!.bars,
    z = x.zone?.map((i) => barAt(bars, tune()[i].q).i);
  if (z?.[0] !== zone.value?.[0] || z?.[1] !== zone.value?.[1]) zone.value = z ? [z[0], z[1]] : null;
  steps.push({
    t: x.at,
    on: same ? was.on : x.at,
    i: x.i,
    ...(same && was.wait !== undefined ? { wait: was.wait } : {}),
    pace: x.pace,
    quiet: x.quiet,
  });
  if (x.i < was.i) {
    // What an effect took away is needed again
    seek(tune()[x.i].q);
    ungone();
  }
}
/** The player touches a bar while playing: they go on from there */
function send(bar: number) {
  const b = parsed.value!.bars[clamp(bar, 0, parsed.value!.bars.length - 1)],
    i = firstOf(b.q),
    now = e.ctx.currentTime;
  from = b;
  zone.value = null;
  if (hand) finger.go(i);
  else ear.go(i);
  waiting.value = true;
  since = now;
  steps.push({ t: now, on: now, i: i - 1, wait: i, pace: steps.at(-1)!.pace, quiet: true });
  seek(b.q);
  ungone();
}
/** Whoever had the microphone may have let it go */
async function retry_ear() {
  pause();
  await play();
}
/** Nobody has played for a while: that time is not practice */
const idle = () => {
  const s = steps.at(-1)!;
  return s.quiet && e.ctx.currentTime - s.t > 4;
};
/** What only happens here: the end, and the ways of losing the microphone */
function watchful() {
  if (hand) return;
  const s = steps.at(-1)!;
  if (deaf.value !== ear.silent) deaf.value = ear.silent;
  if ((!ear.on && !ear.silent) || e.ctx.state !== 'running') {
    pause();
    toast(t('The sound was interrupted'));
  } else if (s.i === tune().length - 1 && s.quiet && e.ctx.currentTime - s.t > 1.2) {
    const l = steps.filter((x) => !x.quiet).map((x) => 1 / x.pace);
    sess.rate = Math.round(clamp(l.sort((a, b) => a - b)[l.length >> 1] ?? 1, 0.4, 1.3) * 100) / 100;
    void finish();
  }
}
/** The take, with the way of the player through the score, to listen back to it. And what the teacher remembers of it: where they went back from. */
async function saveTrail() {
  for (const i of returns(steps)) {
    const b = barAt(parsed.value!.bars, tune()[i].q).i;
    sess.back[b] = (sess.back[b] ?? 0) + 1;
  }
  const id = ++takes,
    now = e.ctx.currentTime,
    way = steps,
    first = way.find((s, k) => k && !s.quiet),
    s = way.at(-1)!,
    until = Math.min(now, s.quiet ? s.t + 1.5 : now);
  if (!ear.on || !first || until - first.t < 2) return;
  try {
    await new Promise((ok) => setTimeout(ok, 250));
    const x = await ear.take(first.t - 0.8, until + 0.2, settings.lab);
    if (id !== takes || !alive || !x.x.length) return;
    // The mark comes a moment after the note: listening back there is no need to wait for it
    const start = Math.max(x.at, first.t - 0.8),
      end = until - start,
      y = way.map((s) => ({ ...s, t: s.t - start - 0.08, on: s.on - start - 0.08 }));
    kept.value = {
      ...sounding(x),
      run: { n: 0, start, play: start, from: 0, to: end, rate: 1, speed: 1 },
      end,
      steps: y,
    };
    if (x.y)
      taken.value = {
        raw: { mic: x.x, ref: x.y, rate: x.rate, at: x.at },
        facts: {
          ...facts(1),
          sounding: null,
          notes: tune().map(({ q, t0, t1, midi }) => ({ q, t0, t1, midi })),
          steps: way.map((s) => ({ t: s.t - x.at, i: s.i, quiet: s.quiet })),
          report: null,
        },
      };
  } catch {
    /* the microphone was closed meanwhile */
  }
}

/* ── Read with a finger (ui/reading.ts): the rhythm in time with the music; the notes, and then the score waits for each one ── */
/** How each note is painted now. A new layout brings new ones, still clean */
const stained = new WeakMap<object, string>();
const finger = reading(hand, {
    id: props.card.id,
    tune,
    up: () => (profile.value?.transpose ?? 0) + (info.value?.up ?? 0),
    when: (stamp) => e.when(stamp)?.at ?? null,
    named: (q) => {
      const p = pts.find((x) => !x.rest && Math.abs(x.q - q) < 0.01),
        name = p?.name;
      if (!name) return null;
      const printed = p!.els.some((g) => g.querySelector('g.accid path, g.accid use')),
        up = (profile.value?.transpose ?? 0) + (info.value!.up ?? 0);
      return {
        name,
        signed: !printed && altered(signature(written(info.value!.keyName, up)) ?? 0).includes(name),
      };
    },
    stain: (how) => {
      const at = new Map([...how].map(([q, h]) => [Math.round(q * 100), h]));
      for (const p of pts) {
        const h = (!p.rest && at.get(Math.round(p.q * 100))) || '';
        // With each touch only one changes, and a long work has thousands
        if ((stained.get(p) ?? '') === h) continue;
        stained.set(p, h);
        for (const x of ['exact', 'good', 'off', 'no'])
          for (const g of p.els) g.classList.toggle(`h-${x}`, x === h);
      }
    },
  }),
  f = finger.r,
  /** where it resisted most */ passage = computed(() =>
    f.result && parsed.value ? stretch(parsed.value.bars, f.result.bad) : null,
  ),
  /** the climb is measured when it is over, so that no picture is lost */ usual = { rate: 0 };
/** The notes, one by one, from a bar or along a passage: whoever reads has the time that they need */
function spell(at: number) {
  const p = parsed.value!,
    L = loop.value;
  from = L ? p.bars[L[0]] : barAt(p.bars, at);
  if (!L && from.i === p.bars.length - 1) from = p.bars[0];
  const l = tune(),
    i = firstOf(from.q),
    z = L ? l.findIndex((n) => n.q >= p.bars[L[1]].end - 1e-3) : -1,
    now = e.ctx.currentTime;
  phase.value = 'playing';
  trailing.value = true;
  waiting.value = false;
  since = now;
  steps = [{ t: now, on: now, i: i - 1, wait: i, pace: 1, quiet: true }];
  zone.value = null;
  smooth = l[i].q;
  plans = [{ from: l[i].t0, to: Infinity } as PassPlan];
  finger.spell(i, z < 0 ? l.length : z);
  roll(1);
}
async function press(pc: number) {
  const stamp = performance.now();
  if (f.result) return;
  if (phase.value === 'ready') await play();
  if (phase.value !== 'playing') return;
  const n = finger.key(pc, stamp);
  if (n === null) return;
  const now = e.ctx.currentTime,
    over = finger.read();
  steps.push({ t: now, on: now, i: n, pace: 1, quiet: true, ...(!over && { wait: n + 1 }) });
  if (over) setTimeout(() => phase.value === 'playing' && void finish(), 500);
}
/** It is over, or it was left there: how it went, and the notes that went wrong between brackets */
async function conclude(last = false) {
  const said = finger.end(last);
  halt();
  if (last && !loop.value) {
    pos.value = 0;
    lastSys = -1;
    manual = 0;
    draw();
  }
  await said;
  if (alive) told.value = (f.result?.bad ?? []).map((q) => ({ q, h: { v: 'missing' } as Heard }));
}
/** Only the bars that resisted, slower, round and round until they come out */
function insist() {
  const l = passage.value;
  if (!l) return;
  usual.rate = rate.value;
  f.part = true;
  setLoop(l);
  if (finger.timed() && e.canStretch) setRate(rate.value - 0.15);
  void play();
}
function entire(at = 0) {
  if (f.part) setRate(usual.rate);
  f.part = false;
  setLoop(null);
  pos.value = at;
  void play(at);
}
const other = computed(() => (hand === 'rhythm' ? 'reading' : 'rhythm'));
/** With the instrument, from the page of the piece */
const toPlay = (piece: string) => void swap({ piece, stand: false, hand: null, train: null });
/* ── Controls ────────────────────────────────────────────────────────────────────────────── */
/** Under an exercise there may be a drone, which takes the place of the band */
async function hum() {
  const i = info.value!,
    { tonic, fifth } = ground(i.id);
  if (!e.hasBand) await e.join(drone(tonic, fifth, e.ctx.sampleRate, i.duration, map.sec(i.end)), 'backing');
}
async function setDrone(on: boolean) {
  settings.drone = on;
  if (on) await hum();
}
function volumes() {
  e.volume('band', !props.card.made ? settings.volBand : settings.drone ? settings.volDrone : 0);
  e.volume('solo', solo.value ? settings.volSolo : 0);
  const click = hand ? finger.timed() && f.tick : settings.click && !only.value;
  e.volume('click', click ? settings.volClick : 0);
}
watch(
  () => [
    solo.value,
    only.value,
    settings.volBand,
    settings.volDrone,
    settings.drone,
    settings.volSolo,
    settings.volClick,
    settings.click,
    f.tick,
    f.strict,
  ],
  volumes,
);
function setRate(r: number) {
  rate.value = live.value = Math.round(clamp(r, 0.4, 1.3) * 100) / 100;
  if (!hand) void patchState(props.card.id, { rate: rate.value });
}
function setLoop(l: [number, number] | null) {
  loop.value = l ? [Math.min(...l), Math.max(...l)] : null;
  if (loop.value) pos.value = parsed.value!.bars[loop.value[0]].q;
  if (!hand) void patchState(props.card.id, { loop: loop.value ?? undefined });
  lastSys = -1;
  draw();
}
function pick() {
  sheet.value = '';
  picking.value = 1;
  loop.value = null;
}
let first = 0,
  last = { x: 0, y: 0, t: -1e4 };
function tap(ev: MouseEvent) {
  if (trailing.value) {
    const b = barUnder(ev.clientX, ev.clientY);
    manual = performance.now() + 1500;
    if (b >= 0) send(b);
    return;
  }
  if (phase.value === 'playing') {
    pause();
    return;
  }
  if (phase.value !== 'ready') return;
  const P = paper.value!.getBoundingClientRect(),
    x = ev.clientX - P.left,
    y = ev.clientY - P.top,
    p = parsed.value!;
  if (jot.on) {
    jot.tap(x, y);
    return;
  }
  let s = 0;
  sys.forEach((k, i) => {
    if (Math.abs(y - (k.t + k.b) / 2) < Math.abs(y - (sys[s].t + sys[s].b) / 2)) s = i;
  });
  const hit = rects.value
    .map((r, i) => ({ r, i }))
    .filter(({ r }) => r.w && r.s === s && x >= r.x - 14 && x <= r.x + r.w + 4)
    .map((z) => z.i);
  if (!hit.length) return;
  const twice =
    !picking.value &&
    Math.hypot(ev.clientX - last.x, ev.clientY - last.y) < 34 &&
    ev.timeStamp - last.t < 380;
  last = { x: ev.clientX, y: ev.clientY, t: twice ? -1e4 : ev.timeStamp };
  manual = performance.now() + 1500; // the page stays under the finger
  if (twice) {
    learnt();
    void play();
    return;
  }
  if (review.value) {
    listen(p.bars[hit[0]].q);
    return;
  }
  const b = hit.find((i) => i >= (picking.value === 2 ? first : barAt(p.bars, pos.value).i)) ?? hit[0];
  if (picking.value === 1) {
    first = b;
    loop.value = [b, b];
    picking.value = 2;
  } else if (picking.value === 2) {
    picking.value = 0;
    setLoop([first, b]);
  } else {
    if (loop.value && (b < loop.value[0] || b > loop.value[1])) loop.value = null;
    pos.value = p.bars[b].q;
    draw();
  }
}
function step(d: number) {
  const p = parsed.value;
  if (!p) return;
  if (trailing.value) return send(barAt(p.bars, map.pos(where().media)).i + d);
  const was = phase.value === 'playing';
  if (was) pause();
  const b = barAt(p.bars, pos.value).i;
  pos.value = p.bars[clamp(b + d, 0, p.bars.length - 1)].q;
  loop.value = null;
  draw();
}
function key(ev: KeyboardEvent) {
  if (coming.value && (ev.key === ' ' || ev.key === 'Enter')) {
    ev.preventDefault();
    proceed();
    return;
  }
  if (done.value && ev.key === 'Escape') {
    ev.preventDefault();
    done.value = null;
    return;
  }
  if (jot.on && !sheet.value && jot.key(ev)) {
    ev.preventDefault();
    return;
  }
  if (
    sheet.value ||
    done.value ||
    coming.value ||
    making.value ||
    (ev.target as HTMLElement).closest('input,select') ||
    ev.ctrlKey ||
    ev.metaKey ||
    ev.altKey
  )
    return;
  const k = ev.key;
  // The space bar is the drum, and the letters, the keyboard
  if (hand && (/^[a-z]$/i.test(k) || (k === ' ' && hand === 'rhythm'))) return;
  const on: Record<string, () => void> = {
    ' ': toggle,
    Enter: toggle,
    PageDown: toggle,
    ArrowDown: toggle,
    MediaPlayPause: toggle,
    PageUp: () => {
      if (trailing.value) return send(from.i);
      if (phase.value === 'playing') {
        const q = from.q;
        halt();
        pos.value = loop.value ? pos.value : q;
      }
      void play();
    },
    ArrowUp: () => on.PageUp(),
    ArrowLeft: () => step(-1),
    ArrowRight: () => step(1),
    Home: () => step(-9999),
    '+': () =>
      phase.value === 'ready' && !review.value && !led.value && !only.value && setRate(rate.value + 0.05),
    '-': () =>
      phase.value === 'ready' && !review.value && !led.value && !only.value && setRate(rate.value - 0.05),
    m: () => (settings.click = !settings.click),
    f: () => {
      if (sings.value && !review.value && !led.value && !only.value) setSolo();
    },
    l: () =>
      phase.value === 'ready' &&
      !review.value &&
      !led.value &&
      !only.value &&
      (loop.value ? setLoop(null) : pick()),
    Escape: () => back(),
  };
  const f = on[k] ?? on[k.toLowerCase()];
  if (f && !ev.repeat) {
    ev.preventDefault();
    f();
  }
}
let unhand = () => {};
const guard = () => {
  if (phase.value === 'playing') {
    pause();
    return true;
  }
  if (picking.value) {
    picking.value = 0;
    loop.value = null;
    return true;
  }
  if (jot.on) {
    jot.leave();
    return true;
  }
  if (review.value) {
    close_review();
    return true;
  }
  return false;
};
const hidden = () => {
  if (document.hidden) {
    clearTimeout(leaving);
    pause();
    ear.close();
    void closeSession(false);
  }
};
/** A score that is only open, with nobody touching it, has neither the sound nor the microphone open. A touch opens the sound again, and playing, both. */
let dozing = 0;
function doze() {
  clearTimeout(dozing);
  dozing = window.setTimeout(() => {
    if (!alive || phase.value !== 'ready' || readying || thinking.value) return;
    ear.close();
    e.rest(0);
  }, DOZE);
}
const stir = () => {
  if (e.ctx.state === 'suspended' && dozing && !document.hidden) void e.unlock().catch(() => {});
  doze();
};
watch(phase, (now) => (now === 'ready' ? doze() : clearTimeout(dozing)));
const devices = () => {
  if (performance.now() - micAt < 2500) return;
  if (phase.value === 'playing') pause();
  toast(t('The sound output has changed'), t('Adjust'), () => (sheet.value = 'speaker'));
};
e.onInterrupt = () => {
  if (phase.value === 'playing') {
    pause();
    toast(t('The sound was interrupted'));
  }
};

onMounted(() => {
  guards.add(guard);
  addEventListener('keydown', key);
  addEventListener('keydown', stir);
  addEventListener('pointerdown', stir);
  document.addEventListener('visibilitychange', hidden);
  navigator.mediaDevices?.addEventListener?.('devicechange', devices);
  ro.observe(view.value!);
  unhand = fingers(view.value!, touch);
  cursor = new Cursor(marks.value!);
  frame = new Frame(marks.value!);
  barLight = new BarLight(marks.value!);
  theatre();
  void open();
});
onBeforeUnmount(() => {
  alive = false;
  clearTimeout(leaving);
  clearTimeout(dozing);
  removeEventListener('keydown', stir);
  removeEventListener('pointerdown', stir);
  halt();
  ear.close();
  e.rest();
  e.stop();
  void closeSession(false);
  e.unload();
  guards.delete(guard);
  removeEventListener('keydown', key);
  document.removeEventListener('visibilitychange', hidden);
  navigator.mediaDevices?.removeEventListener?.('devicechange', devices);
  ro.disconnect();
  unhand();
  cancelAnimationFrame(raf);
  stage?.stop();
  stage = null;
  e.onInterrupt = () => {};
  delete (window as any).__stand;
});

const next = computed(() => {
  if (props.card.made) return nextDrill(props.card.id, states);
  const own = work.value?.moves,
    k = own?.findIndex((m) => m.id === props.card.id) ?? -1;
  if (own?.[k + 1]) return own[k + 1];
  const id = following(props.card.id);
  return pieces.value.find((p) => p.id === id) ?? null;
});
const looped = computed(() => (loop.value ? rects.value.slice(loop.value[0], loop.value[1] + 1) : []));
/** Where the player is being looked for, when the score follows them: they see that it waits, and how far a finger is needed */
const zone = shallowRef<[number, number] | null>(null),
  sought = computed(() =>
    zone.value && trailing.value && phase.value === 'playing'
      ? rects.value.slice(zone.value[0], zone.value[1] + 1)
      : [],
  );
const label = computed(() =>
  loop.value
    ? loop.value[0] === loop.value[1]
      ? t('Bar {0}', loop.value[0] + 1)
      : t('Bars {0}–{1}', loop.value[0] + 1, loop.value[1] + 1)
    : round.value && rounds.value !== 1
      ? roundsSaid(rounds.value)
      : t('Repeat'),
);
/** The buttons of always are in sight */
const controls = computed(
  () =>
    phase.value === 'ready' &&
    !picking.value &&
    !done.value &&
    !coming.value &&
    !f.result &&
    !jot.on &&
    !review.value &&
    !(only.value && !making.value),
);
const rated = (r: Rating) => {
  if (done.value) ended.value = done.value = { ...done.value, unsure: undefined, rating: r };
  vouch();
};
/* for the automatic checks */
(window as any).__stand = {
  get s() {
    return {
      phase: phase.value,
      q: phase.value === 'playing' ? map.pos(where().media) : pos.value,
      where: phase.value === 'playing' ? where() : null,
      rate: live.value,
      loop: loop.value,
      lap: lap.value,
      more: turning.value ? more.value : null,
      systems: sys.length,
      points: pts.length,
      bars: parsed.value?.bars.length,
    };
  },
  play,
  pause,
  setLoop,
  setRate,
  ramp,
  e,
  sec: (q: number) => map.sec(q),
  fx: () => ({
    on: stage?.on,
    id: stage?.info?.id,
    detail: stage?.detail,
    fps: stage?.fps,
    gone: gone.length,
  }),
  told: () => told.value,
  report: () => report.value,
  ear,
  jot,
  parsed: () => parsed.value,
  info: () => info.value,
  steps: () => steps,
  want: () => finger.want(),
  result: () => f.result,
  setLed,
};
</script>

<template>
  <div
    class="stand"
    :class="{ night, playing: phase === 'playing', kids, jotting: jot.on, handy: hand }"
    :style="dress"
  >
    <div ref="view" class="view" @click="tap" @wheel.passive="hands" @touchmove.passive="hands">
      <div class="roll">
        <div ref="glass" class="glass" />
        <div
          ref="paper"
          class="paper"
          :class="{ named: !blind && (settings.names || settings.nameNow || kids), jotted: jot.seen }"
        >
          <i
            v-for="(r, i) in looped"
            :key="i"
            class="lp"
            :class="{ a: i === 0, z: i === looped.length - 1 }"
            :style="{
              transform: `translate(${r.x}px,${r.y - r.h * 0.5}px)`,
              width: r.w + 'px',
              height: r.h * 2 + 'px',
            }"
          />
          <i
            v-for="(r, i) in sought"
            :key="`z${i}`"
            class="lp zn"
            :style="{
              transform: `translate(${r.x}px,${r.y - r.h * 0.5}px)`,
              width: r.w + 'px',
              height: r.h * 2 + 'px',
            }"
          />
          <div
            v-show="phase === 'ready' || phase === 'playing'"
            ref="marks"
            class="curs"
            :class="[settings.cursor, { bare: !settings.tail }]"
            aria-hidden="true"
          />
          <div ref="score" class="score" :class="{ hued: hue !== 'none', lit: settings.lit }" />
          <svg v-if="pencil.length && (phase === 'ready' || replaying)" class="pen" aria-hidden="true">
            <g v-for="m in pencil" :key="m.q">
              <path :d="m.d" />
              <text v-if="m.t" :x="m.x" :y="m.y">{{ tone(m.t) }}</text>
            </g>
          </svg>
          <button
            v-for="x in signs"
            :key="`c${x.end}`"
            class="sgn"
            :class="{ end: x.end }"
            :style="{ transform: `translate(${x.x}px,${x.y}px)` }"
            :aria-label="t('What these signs mean')"
            @click.stop="sheet = 'signs'"
          >
            <span><Icon name="coda" :size="22" />{{ x.end ? 'D.C. al Coda' : 'Coda' }}</span>
          </button>
          <span v-if="saying" ref="said" class="tag now off" aria-hidden="true"><b /></span>
          <template v-if="!blind && (settings.names || kids)"
            ><span
              v-for="(g, i) in tags"
              :key="i"
              class="tag"
              :style="{ transform: `translate(${g.x}px,${g.y}px)` }"
              ><b>{{ tone(g.t) }}</b></span
            ></template
          >
        </div>
      </div>
    </div>
    <div v-if="size" class="size num" aria-hidden="true">{{ Math.round(size * 100) }} %</div>
    <div class="line">
      <i ref="line" /><span v-if="kids" ref="rider" class="rider"
        ><img :src="friend(card.id)" alt="" :class="{ hop: phase === 'playing' }"
      /></span>
    </div>
    <div
      v-if="
        kids &&
        sings &&
        !review &&
        !only &&
        !picking &&
        !jot.on &&
        !done &&
        !trailing &&
        (phase === 'ready' || phase === 'playing')
      "
      class="solo"
      :class="{ made: card.made, five: card.duo }"
    >
      <button class="btn gd" :aria-pressed="solo" :aria-busy="making" @click="setSolo()">
        <Icon :name="solo ? 'music' : 'nomusic'" :class="{ wait1: making }" />{{ solo ? t('With') : t('No') }}
        {{ card.instrument === 'Solo' ? t('guide') : t(leads).toLowerCase() }}</button
      ><button
        v-if="!card.made && phase === 'ready'"
        class="btn hk"
        :aria-label="t('Just listen')"
        @click="hark"
      >
        <Icon name="ear" /><span>{{ t('Just listen') }}</span></button
      ><button
        v-if="card.duo"
        class="btn"
        :aria-label="t('You play part {0}. Change parts', part)"
        @click="swapVoice"
      >
        <Icon name="swap" />{{ t('Part {0}', part) }}</button
      ><button
        class="btn round mt"
        :aria-label="t('Metronome')"
        :aria-pressed="settings.click"
        @click="settings.click = !settings.click"
      >
        <Icon name="metronome" /></button
      ><button
        v-if="card.made"
        class="btn dr"
        :aria-pressed="settings.drone"
        @click="setDrone(!settings.drone)"
      >
        <Icon name="fork" />{{ t('Drone') }}
      </button>
    </div>
    <div
      v-else-if="
        !kids &&
        !hand &&
        chips.length &&
        !review &&
        !only &&
        !picking &&
        !jot.on &&
        !done &&
        !coming &&
        !trailing &&
        !replaying &&
        (phase === 'ready' || phase === 'playing')
      "
      class="solo chips"
      role="group"
      :aria-label="t('What is on')"
    >
      <button
        v-for="c in chips"
        :key="c.id"
        class="btn"
        :class="c.id"
        :aria-label="c.on ? t('Turn off: {0}', c.name) : c.name"
        @click.stop="c.go()"
      >
        <Icon :name="c.icon" :size="20" :class="{ wait1: making && c.id === 'guide' }" /><span class="num">{{
          c.name
        }}</span
        ><Icon v-if="c.on" name="close" :size="16" />
      </button>
    </div>

    <div v-if="phase === 'loading' || phase === 'failed'" class="wait">
      <template v-if="phase === 'loading'"
        ><h2>{{ card.title }}</h2>
        <div class="bar"><i :style="{ transform: `scaleX(${Math.max(0.03, progress)})` }" /></div>
        <p class="dim">
          {{ card.alone || card.duo ? t('Getting the score ready…') : t('Getting the band ready…') }}
        </p></template
      ><template v-else
        ><h2>{{ t('It could not be opened') }}</h2>
        <p>{{ t(error) }}</p>
        <button class="btn main" @click="retry">{{ t('Try again') }}</button><button
          class="btn soft"
          @click="back()"
        >
          {{ t('Back') }}
        </button></template
      >
    </div>
    <Transition name="pop"
      ><div v-if="counting && count && hand !== 'rhythm'" :key="count" class="count" aria-hidden="true">
        {{ count }}
      </div></Transition
    >
    <Transition name="pop"
      ><Face v-if="counting && teaching && route.lesson" class="beats" :size="150" pose="count" :beat="count"
    /></Transition>

    <header class="top" :inert="phase === 'playing'">
      <button class="btn round soft" :aria-label="t('Back')" @click="back()"><Icon name="back" /></button>
      <div class="grow ttl">
        <h1>{{ card.title }}</h1>
        <p>{{ work ? moveName(card) : t(card.composer) || card.subtitle }}</p>
      </div>
      <button
        v-if="kids && phase === 'ready' && !done && !hand"
        class="btn round soft"
        :class="{ sel: jot.on }"
        :aria-label="t('Write on the score')"
        :aria-pressed="jot.on"
        @click="jots"
      >
        <Icon name="pencil" />
      </button>
      <button
        v-if="!kids && phase === 'ready' && !controls && !jot.on && !done && !picking && !coming"
        class="btn round soft"
        :aria-label="t('Options')"
        @click="sheet = 'options'"
      >
        <Icon name="filter" />
      </button>
    </header>

    <div v-if="phase === 'playing'" class="live">
      <span v-if="settings.fps" class="num fps">{{ fps }}</span><Icon
        v-if="!hand && (only || (hears && !rests) || replaying || trailing)"
        :name="replaying || only ? 'ear' : 'mic'"
        :size="20"
      /><span v-if="replaying || only">{{ only ? t('You are listening') : t('Your take') }}</span
      ><span v-if="trailing">{{
        hand ? t('I wait for you') : waiting ? t('Play when you like') : t('I follow you')
      }}</span
      ><span v-else-if="!kept?.steps && !only" class="num">{{ Math.round(live * 100) }} %</span
      ><span v-if="loop && !replaying && !trailing">{{ t('Lap {0}', lap + 1) }}</span
      ><button
        v-if="!kids && !hand && !only && !trailing && !replaying"
        :aria-label="t('Options')"
        @click.stop="sheet = 'options'"
      >
        <Icon name="filter" :size="24" /></button
      ><button :aria-label="t('Pause')" @click.stop="pause"><Icon name="pause" :size="26" /></button>
      <Hearing v-if="trailing && !hand" :ear="ear" />
    </div>
    <div v-if="turning && left && (more || rounds !== 1 || lap)" class="turns near" role="status">
      <b class="num">{{
        more
          ? t('Back to the beginning in {0}', plural(left, 'bar', 'bars'))
          : t('Last time: go on to the end')
      }}</b>
      <template v-if="more"
        ><!-- eslint-disable-next-line vue/no-v-html -- the lines of the score, engraved here -->
        <div v-for="(s, i) in ahead" :key="i" class="ahead" aria-hidden="true" v-html="s" />
        <small v-if="silentBars">{{
          t('Bars of the band before you come in: {0}', silentBars)
        }}</small></template
      >
    </div>
    <div v-else-if="turning && !ending && !left" class="turns">
      <span class="num">{{
        rounds > 1 && lap < rounds ? t('Round {0} of {1}', lap + 1, rounds) : t('Round {0}', lap + 1)
      }}</span><span class="seg" role="group" :aria-label="t('When this round ends')"
        ><button :aria-pressed="more" @click.stop="wish = true">{{ t('Another round') }}</button
        ><button :aria-pressed="!more" @click.stop="wish = false">{{ t('Finish') }}</button></span
      >
    </div>
    <div v-if="phase === 'playing' && trailing && deaf" class="deaf" role="alert">
      <b>{{ t('I cannot hear you') }}</b>
      <p>
        {{
          t(
            'Nothing comes in through the microphone. Close other apps that may be using it (a call, a recorder, a voice assistant), disconnect the Bluetooth headphones and look at whether the browser has permission to use it.',
          )
        }}
      </p>
      <button class="btn main" @click.stop="retry_ear">{{ t('Try again') }}</button>
    </div>
    <Tray v-if="jot.on && phase === 'ready' && !done && !coming" :jot="jot" @done="jot.leave()" />
    <footer v-else-if="phase === 'ready' && review" class="ctl back">
      <button class="btn round soft" :aria-label="t('Go to the beginning')" @click="step(-9999)">
        <Icon name="start" /></button
      ><button class="btn main big" @click="listen()"><Icon name="ear" :size="28" />{{ t('Listen') }}</button
      ><button v-if="kept" class="btn soft" @click="saveKept"><Icon name="download" />{{ t('Save') }}</button
      ><button v-if="!turn" class="btn soft" @click="close_review">
        {{ t('I have finished listening') }}
      </button>
    </footer>
    <footer
      v-else-if="phase === 'ready' && only && !making && !coming"
      class="ctl back"
      :class="{ turned: heardOut }"
    >
      <button
        class="btn round soft"
        :aria-label="t('Go to the beginning')"
        :disabled="!pos"
        @click="step(-9999)"
      >
        <Icon name="start" /></button
      ><button class="btn big" :class="heardOut ? 'soft' : 'main'" @click="play()">
        <Icon name="ear" :size="28" />{{ heardOut ? t('Listen again') : t('Listen') }}</button
      ><button class="btn big" :class="heardOut ? 'main' : 'soft'" @click="mine">
        <Icon name="music" />{{ t('Now I play it') }}
      </button>
    </footer>
    <footer v-else-if="controls" class="ctl">
      <template v-if="kids"
        ><button class="btn soft" :aria-pressed="rate < 1" :class="{ sel: rate < 1 }" @click="setRate(0.7)">
          {{ t('Slow') }}</button
        ><button class="btn main big" @click="play()"><Icon name="play" :size="30" />{{ t('Play') }}</button
        ><button class="btn soft" :class="{ sel: rate >= 1 }" @click="setRate(1)">{{ t('Normal') }}</button
        ><button class="btn round soft" :aria-label="t('Volume')" @click="sheet = 'mix'">
          <Icon name="volume" /></button
      ></template>
      <template v-else>
        <button
          class="btn round soft"
          :aria-label="t('Go to the beginning')"
          :disabled="!pos"
          @click="step(-9999)"
        >
          <Icon name="start" />
        </button>
        <button
          v-if="!led && (!hand || finger.timed())"
          class="btn soft sp1"
          :disabled="!e.canStretch"
          @click="sheet = 'speed'"
        >
          <Icon name="speed" /><span class="num">{{ Math.round(rate * 100) }} %</span>
        </button>
        <button v-if="!hand" class="btn main go" :aria-label="t('Play')" @click="play()">
          <Icon name="play" :size="30" />
        </button>
        <button class="btn soft mn1" @click="sheet = 'options'">
          <Icon name="filter" />{{ t('Options') }}
        </button>
      </template>
    </footer>
    <div v-if="phase === 'ready' && only && !making && !coming && !jot.on" class="said" role="status">
      <b v-if="heardOut">{{ t('And now, do you play it?') }}</b><span>{{
        t('What you listen to is not written down as played.')
      }}</span>
    </div>
    <div
      v-else-if="
        phase === 'ready' &&
        !jot.on &&
        !done &&
        !picking &&
        !kids &&
        (thinking || !turn) &&
        !stops.length &&
        (thinking || kept || taken || (report && !report.deaf))
      "
      class="said"
      role="status"
    >
      <span v-if="thinking">{{ t('Going over what you played…') }}</span><template
        v-else-if="report && !report.deaf"
        ><b class="num">{{ Math.floor(report.accuracy * 100) }} %</b
        ><span v-if="!report.wrong && !report.missing">{{ t('All in place') }}</span>
        <span v-if="report.wrong"
          ><svg viewBox="0 0 22 22"><path :d="circle(11, 11, 8, 7, 3)" /></svg
          >{{ plural(report.wrong, 'wrong note', 'wrong notes') }}</span
        ><span v-if="report.missing"
          ><svg viewBox="0 0 22 22"><path :d="brackets(11, 11, 8, 7, 3)" /></svg
          >{{ t('{0} missing', report.missing) }}</span
        ><span v-if="tardy"
          ><svg viewBox="0 0 26 22"><path :d="arrow(12, 11, 1, 3)" /></svg
          >{{ plural(tardy, 'late', 'late') }}</span
        ><span v-if="early"
          ><svg viewBox="0 0 26 22"><path :d="arrow(13, 11, -1, 3)" /></svg
          >{{ plural(early, 'early', 'early') }}</span
        ><button v-if="!review" class="x" :aria-label="t('Clear the marks')" @click="forget">
          <Icon name="close" :size="20" /></button></template
      ><small v-if="review">{{ t('Touch a bar to listen from there') }}</small
      ><button v-else-if="kept" class="btn soft hear" @click="listen()">
        <Icon name="ear" />{{ t('Listen to myself') }}</button
      ><button v-if="taken && !thinking" class="btn soft hear" @click="sheet = 'taken'">
        <Icon name="download" />{{ t('Save the recording') }}
      </button>
    </div>
    <Leading
      v-else-if="turn && !hand && !stops.length && !jot.on && !done && !picking && !coming && !making"
      class="said"
      :says="turn.says"
      :label="turn.label"
      :icon="turn.icon"
      :next="review || turn.icon === 'class' ? undefined : upcoming?.title"
      @go="turn.go()"
      @on="onward(upcoming!)"
      ><template v-if="review">{{ t('Touch a bar to listen from there') }}</template
      ><template v-else-if="report && !report.deaf"
        ><b class="num">{{ Math.floor(report.accuracy * 100) }} %</b
        ><span v-if="report.wrong">{{ plural(report.wrong, 'wrong note', 'wrong notes') }}</span
        ><span v-if="report.missing">{{ t('{0} missing', report.missing) }}</span
        ><span v-if="tardy">{{ plural(tardy, 'late', 'late') }}</span
        ><span v-if="early">{{ plural(early, 'early', 'early') }}</span></template
      ><template #more
        ><button v-if="kept && !review" class="btn soft" @click="listen()">
          <Icon name="ear" />{{ t('Listen to myself') }}</button
        ><button v-if="taken && !review" class="btn soft" @click="sheet = 'taken'">
          <Icon name="download" />{{ t('Save the recording') }}
        </button></template
      ></Leading
    >
    <div
      v-if="phase === 'ready' && led && !settings.led && !jot.on && !done && !coming && !kept"
      class="said tips"
    >
      <p>
        {{
          t(
            'Nothing sounds but you. Press play and start when you like: the score goes where you go, and waits when you wait. To change place, play from there or touch the bar.',
          )
        }}
      </p>
      <button class="btn soft" @click="settings.led = true">{{ t('Got it') }}</button>
    </div>
    <div
      v-else-if="
        phase === 'ready' &&
        !jot.on &&
        !led &&
        !only &&
        !hand &&
        coarse &&
        !settings.shown &&
        !kids &&
        !done &&
        !coming &&
        !making &&
        !picking &&
        (!loop || pending) &&
        !thinking &&
        !kept &&
        !report
      "
      class="said tips"
    >
      <ul>
        <li>
          <b>{{ t('Pinch') }}</b> {{ t('to enlarge the score') }}
        </li>
        <li>
          <b>{{ t('Double-tap') }}</b> {{ t('to play from there') }}
        </li>
        <li>
          <b>{{ t('Hold and drag') }}</b> {{ t('to repeat a passage') }}
        </li>
      </ul>
      <button class="btn soft" @click="learnt">{{ t('Got it') }}</button>
    </div>
    <Tour
      v-else-if="
        stops.length &&
        phase === 'ready' &&
        !only &&
        !jot.on &&
        !done &&
        !coming &&
        !making &&
        !picking &&
        !sheet
      "
      class="said"
      :stop="stops[0]"
      :more="stops.length > 1"
      @next="seen(false)"
      @close="seen(true)"
    />
    <Advice
      v-else-if="
        phase === 'ready' &&
        hint &&
        !jot.on &&
        !done &&
        !coming &&
        !making &&
        !picking &&
        !thinking &&
        !report
      "
      class="said"
      :text="hint"
      @close="hint = ''"
    />
    <footer v-if="picking" class="ctl pick">
      <span>{{
        picking === 1 ? t('Tap the first bar of the passage') : t('Now tap the last one')
      }}</span><button
        class="btn soft"
        @click="
          picking = 0;
          loop = null;
        "
      >
        {{ t('Cancel') }}
      </button>
    </footer>

    <template v-if="hand">
      <div v-if="sings && phase === 'ready' && !picking && !f.result" class="solo">
        <button
          v-if="finger.timed()"
          class="btn round"
          :aria-label="t('Metronome')"
          :aria-pressed="f.tick"
          @click="f.tick = !f.tick"
        >
          <Icon name="metronome" /></button
        ><button v-if="finger.timed()" class="btn gd" :aria-pressed="solo" @click="setSolo()">
          <Icon :name="solo ? 'music' : 'nomusic'" />{{ t('Hear the notes') }}</button
        ><button v-if="blind" class="btn" :aria-pressed="f.strict" @click="f.strict = !f.strict">
          <Icon name="speed" />{{ t('In time') }}
        </button>
      </div>
      <div class="desk" :inert="phase === 'loading' || phase === 'failed'">
        <p class="clue" role="status">
          {{
            f.clue ||
            (phase === 'playing' || f.result
              ? ''
              : blind
                ? t('Read note after note: touch the first one')
                : t('Look at all of it first. Then, count and do not stop'))
          }}
        </p>
        <OctaveKeys
          v-if="blind"
          :ref="(x: any) => (finger.board.value = x)"
          :lit="f.lit"
          :done="phase === 'playing' ? f.read : undefined"
          @tap="press"
        /><Drum
          :is="phase !== 'playing' ? 'ready' : counting ? 'count' : 'on'"
          v-else
          :ref="(x: any) => (finger.drum.value = x)"
          :n="count"
          @press="(at) => (phase === 'playing' ? finger.down(at) : phase === 'ready' && !f.result && play())"
          @lift="finger.lift"
        />
      </div>
      <Trial
        v-if="f.result && f.trial && phase === 'ready'"
        :of="f.result"
        :ladder="hand"
        :trial="f.trial"
        @close="forget"
        @again="swap(sheetFor(f.trial.grade, partIn(route.train!.replace('exam', 'course'))!.part!))"
        @back="back()"
      />
      <Told
        v-else-if="f.result && phase === 'ready'"
        :of="f.result"
        :ladder="hand"
        :part="f.part"
        :counted="f.counted"
        :up="f.up"
        :hard="!!passage"
        :training="!!f.rung"
        :leap="f.leap"
        :work="!card.made"
        @close="forget"
        @again="f.part ? play() : entire()"
        @all="entire()"
        @resist="insist"
        @next="
          swap(
            practice(hand!, climbOf(hand!).at === f.rung!.rung || f.up ? climbOf(hand!).at : f.rung!.rung, {
              met: true,
              not: card.id,
            }),
          )
        "
        @other="swap({ hand: other })"
        @play="toPlay(card.id)"
        @study="toPlay(studyToday(hand!, f.rung?.rung ?? 1))"
        @rung="swap({ piece: null, stand: false, hand: null, train: `${hand}.${climbOf(hand!).at}` })"
      />
    </template>
    <Options v-if="sheet === 'options'" :ways="ways" :groups="groups" @close="sheet = ''" />
    <Sheet v-if="sheet === 'help'" :title="t('What each button does')" @close="sheet = ''">
      <p v-for="x in helped" :key="x.id" class="hlp">
        <Icon :name="x.icon" /><span
          ><b>{{ x.name }}</b
          >{{ x.says }}</span
        >
      </p>
    </Sheet>
    <Sheet v-if="sheet === 'speed'" :title="t('Speed')" @close="sheet = ''">
      <div class="spd">
        <button class="btn round soft" :aria-label="t('Slower')" @click="setRate(rate - 0.05)">
          <Icon name="minus" />
        </button>
        <div>
          <b class="num">{{ Math.round(rate * 100) }} %</b
          ><Beat v-if="info" class="dim" :of="info" :rate="live" />
        </div>
        <button class="btn round soft" :aria-label="t('Faster')" @click="setRate(rate + 0.05)">
          <Icon name="plus" />
        </button>
      </div>
      <Slider
        :label="t('Speed')"
        :min="40"
        :max="130"
        :step="5"
        :model-value="Math.round(rate * 100)"
        @update:model-value="setRate($event / 100)"
      />
      <div class="row wrap">
        <button
          v-for="r in [60, 70, 80, 90, 100]"
          :key="r"
          class="chip"
          :aria-pressed="Math.round(rate * 100) === r"
          @click="setRate(r / 100)"
        >
          {{ r }} %
        </button>
      </div>
      <p class="dim small">{{ t('The tempo changes, the pitch does not.') }}</p>
    </Sheet>
    <Sheet v-if="sheet === 'mix'" :title="t('Volumes')" @close="sheet = ''">
      <Overall />
      <template v-if="card.made"
        ><Toggle
          :model-value="settings.drone"
          :label="t('Drone')"
          :note="t('The tonic and its fifth, held: something to be in tune with')"
          @update:model-value="setDrone($event)" /><label v-if="settings.drone" class="vol"
          >{{ t('Drone')
          }}<Slider
            :label="t('Drone volume')"
            :min="0"
            :max="100"
            :model-value="Math.round(settings.volDrone * 100)"
            @update:model-value="settings.volDrone = $event / 100" /></label
      ></template>
      <label v-else-if="e.hasBand" class="vol"
        >{{ card.duo ? t('Second voice') : t('Band')
        }}<Slider
          :label="t('Band')"
          :min="0"
          :max="100"
          :model-value="Math.round(settings.volBand * 100)"
          @update:model-value="settings.volBand = $event / 100"
      /></label>
      <div v-if="sings && !solo" class="row quiet">
        <span class="grow"
          ><b>{{ t('{0} guide', t(leads)) }}</b
          ><small class="dim">{{
            hears ? t('Silent while I listen to you through the microphone') : t('Off: you are playing')
          }}</small></span
        ><button class="btn soft" @click="setSolo(true)">{{ t('Let it play') }}</button>
      </div>
      <label v-else-if="sings" class="vol"
        >{{ t('{0} guide', t(leads))
        }}<Slider
          :label="t('{0} guide', t(leads))"
          :min="0"
          :max="100"
          :model-value="Math.round(settings.volSolo * 100)"
          @update:model-value="settings.volSolo = $event / 100"
      /></label>
      <template v-if="!kids && phrases() && (sings || card.duo)"
        ><Toggle
          v-model="settings.phrasing"
          :label="t('Phrase as the score says')"
          :note="t('Slurs, tongue, accents and ends of phrases. Without it, the guide of before.')" /><Toggle
          v-if="settings.phrasing && trembles()"
          v-model="settings.vibrato"
          :label="t('Vibrato')"
      /></template>
      <Toggle v-model="settings.click" :label="t('Metronome')" /><label v-if="settings.click" class="vol"
        >{{ t('Metronome')
        }}<Slider
          :label="t('Metronome volume')"
          :min="0"
          :max="100"
          :model-value="Math.round(settings.volClick * 100)"
          @update:model-value="settings.volClick = $event / 100"
      /></label>
      <template v-if="!kids && ticks.length > 1"
        ><h3>{{ t('Clicks in each bar') }}</h3>
        <div class="row wrap">
          <button
            v-for="x in ticks"
            :key="x"
            class="chip tk"
            :aria-pressed="clicked === x"
            :aria-label="plural(Math.round(fullBar / x), 'click in each bar', 'clicks in each bar')"
            @click="setClick(x)"
          >
            <NoteSign :of="x" /><span class="num">{{ Math.round(fullBar / x) }}</span>
          </button>
        </div>
        <p class="dim small">
          {{
            t(
              'The usual here is {0}. More of them help to read slowly; fewer, to feel the bar.',
              Math.round(fullBar / beat),
            )
          }}
        </p></template
      >
      <template v-if="!kids"
        ><ConcertA />
        <h3>{{ t('Before starting') }}</h3>
        <div class="row wrap">
          <button
            v-for="n in [0, 1, 2] as const"
            :key="n"
            class="chip"
            :aria-pressed="settings.countIn === n"
            @click="settings.countIn = n"
          >
            {{ [t('No count-in'), t('One bar'), t('Two bars')][n] }}
          </button>
        </div>
        <h3>{{ t('Time to pick up your instrument') }}</h3>
        <div class="row wrap">
          <button
            v-for="n in [0, 3, 6] as const"
            :key="n"
            class="chip"
            :aria-pressed="settings.wait === n"
            @click="settings.wait = n"
          >
            {{ n ? t('{0} seconds', n) : t('None') }}
          </button>
        </div></template
      >
    </Sheet>
    <Sheet v-if="sheet === 'rounds'" :title="t('Repeat')" @close="sheet = ''">
      <p>
        <b>{{ t('The whole piece') }}</b>
      </p>
      <div class="seg num" role="group" :aria-label="t('Rounds')">
        <button v-for="n in [1, 2, 3, 0]" :key="n" :aria-pressed="rounds === n" @click="rounds = n">
          {{ n || t('Until I stop') }}
        </button>
      </div>
      <p class="dim">
        {{
          t(
            'At the end of each round the band goes back to the beginning without stopping. While you play you can ask for another one, or for the end.',
          )
        }}
      </p>
      <div class="row acts">
        <button class="btn soft grow" @click="pick()">{{ t('Only a passage') }}</button><button
          class="btn main grow"
          @click="play()"
        >
          <Icon name="play" />{{ t('Play') }}
        </button>
      </div>
    </Sheet>
    <Sheet v-if="sheet === 'signs'" title="D.C. al Coda" @close="sheet = ''">
      <p>
        {{
          t(
            'D.C., “da capo”, is “from the beginning”: here the band and you go back to the first bar, without stopping.',
          )
        }}
      </p>
      <p class="cod">
        <Icon name="coda" :size="30" /><span>{{
          t(
            'This is the sign of the coda, the ending that is played only once. The last time you do not go back: you go on from one sign to the other, and to the end.',
          )
        }}</span>
      </p>
      <p v-if="round?.coda" class="dim">
        {{
          round.coda === 'ours'
            ? t('This ending is of our arrangement: the tune itself is over before it.')
            : t('This ending is of the work itself.')
        }}
      </p>
      <div class="row acts">
        <button class="btn soft grow" @click="sheet = 'rounds'">
          {{ t('Choose how many rounds') }}</button><button class="btn main grow" @click="sheet = ''">
          {{ t('Got it') }}
        </button>
      </div>
    </Sheet>
    <Sheet v-if="sheet === 'loop'" :title="label" @close="sheet = ''">
      <Toggle
        v-model="ramp.on"
        :label="t('Speed up by itself')"
        :note="t('5% more every {0}, up to 100%', ramp.every === 1 ? t('lap') : t('{0} laps', ramp.every))"
      />
      <div v-if="ramp.on" class="row wrap">
        <button
          v-for="n in [1, 2, 4]"
          :key="n"
          class="chip"
          :aria-pressed="ramp.every === n"
          @click="ramp.every = n"
        >
          {{ t('Every {0}', n === 1 ? t('lap') : t('{0} laps', n)) }}
        </button>
      </div>
      <Toggle
        v-model="settings.loopBreath"
        :label="t('A bar of count-in between laps')"
        :note="t('To breathe and get ready')"
      />
      <div class="row acts">
        <button
          class="btn soft grow"
          @click="
            setLoop(null);
            pick();
          "
        >
          {{ t('Choose another passage') }}</button><button
          class="btn soft grow"
          @click="
            setLoop(null);
            sheet = '';
          "
        >
          {{ t('Play it all') }}
        </button>
      </div>
    </Sheet>
    <Sheet v-if="sheet === 'view'" :title="t('Score')" @close="sheet = ''">
      <label class="vol"
        >{{ t('Size of the notes')
        }}<Slider
          :label="t('Size')"
          :min="70"
          :max="170"
          :step="10"
          :model-value="Math.round(settings.zoom * 100)"
          @update:model-value="settings.zoom = $event / 100"
      /></label>
      <template v-if="jot.marks.length">
        <Toggle v-model="settings.marks" :label="t('My marks')" />
        <button class="btn soft" @click="wipe"><Icon name="trash" />{{ t('Delete all my marks') }}</button>
      </template>
      <Toggle v-model="settings.names" :label="t('Note names')" />
      <Toggle
        v-if="!settings.names && !kids"
        v-model="settings.nameNow"
        :label="t('Name of the note that sounds')"
        :note="t('Below the score, while you play')"
      />
      <Graphics brief />
    </Sheet>
    <Sheet v-if="sheet === 'ear'" :title="t('Listen to me play')" @close="sheet = ''">
      <Toggle
        v-model="settings.ear"
        :label="t('Use the microphone')"
        :note="t('When you stop, the score shows which notes came out different')"
      />
      <Toggle
        v-if="settings.ear"
        v-model="settings.lab"
        :label="t('Let me save the recordings')"
        :note="t('A button after each take, to send it to whoever improves the app')"
      />
      <p v-if="micError" role="alert" class="er">{{ t(micError) }}</p>
      <p class="dim small tip">
        {{
          t(
            'The less the microphone hears of the band, the better it hears you: headphones are ideal, or the speaker far away and you close by. When it is not sure of a note, it does not count it.',
          )
        }}
      </p>
      <p class="dim small tip">
        {{
          t(
            'What you play is kept only until you play again or leave the piece, and it never leaves this device.',
          )
        }}
      </p>
    </Sheet>
    <PrintSheet v-if="sheet === 'print'" :card="card" :part="part" :parsed="parsed" @close="sheet = ''" />
    <SpeakerSheet v-if="sheet === 'speaker'" @close="sheet = ''" />
    <RecordingSheet
      v-if="sheet === 'taken' && taken"
      :raw="taken.raw"
      :facts="taken.facts"
      @close="sheet = ''"
    />
    <Transition name="pop"
      ><div v-if="making" class="nxt mk" role="status">
        <small>{{ t('Getting the guide flute ready…') }}</small><strong class="num"
          >{{ Math.round(made * 100) }} %</strong
        ><i :style="{ transform: `scaleX(${Math.max(0.02, made)})` }" /><button
          class="btn soft"
          @click="without"
        >
          {{ t('Go on without it') }}
        </button>
      </div></Transition
    >
    <Transition name="pop"
      ><div v-if="coming" class="nxt" role="status">
        <small>{{ t('Coming up') }}</small><strong>{{ moveName(coming) }}</strong
        ><i />
        <div class="row">
          <button class="btn soft" @click="stay">{{ t('Stay here') }}</button><button
            class="btn main"
            @click="proceed"
          >
            <Icon name="play" />{{ t('Continue') }}
          </button>
        </div>
      </div></Transition
    >
    <Results
      v-if="done && info"
      :suite="route.suite && route.flowing"
      :session="done"
      :info="info"
      :next="next"
      :report="report"
      :thinking="thinking"
      :kept="!!kept"
      :taken="!!taken && !thinking"
      :lesson="upcoming"
      @look="done = null"
      @played="confirm"
      @listened="unplayed"
      @listen="listen(0)"
      @save="sheet = 'taken'"
      @rated="rated"
      @again="again"
      @leave="back()"
    />
  </div>
</template>

<style scoped>
.stand {
  position: absolute;
  inset: 0;
  overflow: hidden;
  background: var(--page);
  color: var(--pen);
  --mk: #cf3d17;
}
.nxt {
  position: absolute;
  inset: 0;
  margin: auto;
  height: fit-content; /* in the middle without moving it: the animation does */
  width: min(420px, calc(100% - 32px));
  padding: 26px 26px 20px;
  border-radius: 30px;
  background: var(--bg2);
  color: var(--ink);
  text-align: center;
  display: grid;
  gap: 4px;
  z-index: 6;
  box-shadow: 0 14px 50px #0007;
}
.nxt small {
  font-size: 17px;
  color: var(--dim);
}
.nxt strong {
  font: 800 34px/1.1 var(--display);
}
.nxt i {
  height: 5px;
  border-radius: 3px;
  margin: 16px 0;
  background: var(--amber);
  transform-origin: left;
  animation: nxt 5s linear both;
}
.nxt .btn {
  flex: 1;
}
.nxt .btn.soft {
  background: var(--card2);
  color: var(--ink);
}
.mk i {
  animation: none;
  transition: transform 0.2s linear;
}
@keyframes nxt {
  from {
    transform: scaleX(0);
  }
}
.stand.night {
  --mk: #ffc46b;
  --key: linear-gradient(#ffffff38 0 0), var(--edge);
}
/* While writing there is no cursor: its frame would look like something chosen */
.jotting .curs {
  display: none;
}
/* The paper scrolls with the notes; the light and the ink stay on the glass, between the two */
.roll {
  position: relative;
  min-height: 100%;
  background: var(--tile) 0 0/768px;
}
.glass {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.glass.off {
  opacity: 0;
  transition: opacity 0.3s;
}
.glass :deep(canvas) {
  position: sticky;
  top: 0;
  display: block;
  width: 100%;
  height: var(--tall);
}
.view {
  position: absolute;
  inset: 0;
  touch-action: pan-y;
  overflow-y: auto;
  overscroll-behavior: contain;
  scrollbar-width: none;
  cursor: pointer;
}
.view::-webkit-scrollbar {
  display: none;
}
.paper {
  position: relative;
  max-width: 1320px;
  margin: 0 auto;
  padding: calc(92px + var(--st)) calc(10px + var(--sr)) 60vh calc(10px + var(--sl));
}
.score {
  color: inherit;
}
.score :deep(svg) {
  display: block;
  width: 100%;
  height: auto;
  color: inherit;
  fill: currentColor;
}
.score :deep(.sys) {
  contain: layout style;
  will-change: transform;
}
.score :deep(.sys + .sys) {
  margin-top: 6px;
}
.named .score :deep(.sys + .sys) {
  margin-top: 26px;
}
.score.lit:not(.hued) :deep(g.on) {
  color: var(--lit);
  fill: var(--lit);
  stroke: var(--lit);
}
.score.lit :deep(g.on .notehead) {
  transform: scale(1.22);
  transform-box: fill-box;
  transform-origin: center;
}
/* Read with a finger: how each note went */
.score :deep(g.h-exact),
.score :deep(g.h-good) {
  color: var(--ok);
  fill: var(--ok);
  stroke: var(--ok);
}
.score :deep(g.h-off) {
  color: var(--off);
  fill: var(--off);
  stroke: var(--off);
}
.score :deep(g.h-no) {
  color: var(--mk);
  fill: var(--mk);
  stroke: var(--mk);
}
.stand {
  --ok: #14805e;
  --off: #7446c9;
  --desk: calc(clamp(150px, 29vh, 260px) + var(--sb) + 48px);
}
.stand.night {
  --ok: #7fe0b4;
  --off: #c4b0ff;
}
.handy .view {
  bottom: var(--desk);
}
.handy .line {
  bottom: var(--desk);
}
.stand.handy .ctl,
.stand.handy .solo,
.stand.handy .pick {
  bottom: calc(var(--desk) + 14px);
}
.stand.handy .solo {
  bottom: calc(var(--desk) + 28px);
}
.desk {
  position: absolute;
  inset: auto 0 0;
  height: var(--desk);
  display: flex;
  flex-direction: column;
  padding: 10px calc(12px + var(--sr)) calc(10px + var(--sb)) calc(12px + var(--sl));
  background: var(--bg2);
  color: var(--ink);
  box-shadow: 0 -3px 14px #0003;
}
.desk > :last-child {
  flex: 1;
  width: 100%;
  max-width: 980px;
  height: auto;
  min-height: 0;
  margin: 0 auto;
}
.clue {
  flex: none;
  height: 26px;
  overflow: hidden;
  text-align: center;
  font-weight: 600;
  line-height: 1.2;
}
.score :deep(.ash),
.score.strung :deep(g.staff > path) {
  visibility: hidden;
}
.score :deep(.back) {
  animation: back 0.5s ease-out;
}
/* The cursor lies under the notes, and behind it the way it came. No masks: the first one that moves stops the screen for a moment */
.curs {
  position: absolute;
  left: 0;
  top: 0;
  pointer-events: none;
}
.curs.none,
.curs.frame :deep(.cur),
.curs.measure :deep(.cur),
.curs:not(.frame) :deep(.fr),
.curs:not(.measure) :deep(.br) {
  display: none;
}
.curs :deep(.fr) {
  position: absolute;
  left: 0;
  top: 0;
  border-radius: 9px;
  background: rgb(var(--tone-rgb) / 24%);
  box-shadow:
    inset 0 0 0 2.5px rgb(var(--tone-rgb) / 88%),
    inset 0 0 0 2.5px var(--pen);
  will-change: transform;
}
/* The colour stays inside the staff, so that slurs and words above and below are read as always */
.curs :deep(.br) {
  position: absolute;
  left: 0;
  top: 0;
  background: rgb(var(--tone-rgb) / 30%);
  will-change: transform;
}
/* It lands on each note when it is heard: a short step reads better than a leap */
.curs.near :deep(.fr) {
  transition: transform 0.07s ease-out;
}
.curs :deep(.cur) {
  position: absolute;
  left: 0;
  top: 0;
  width: 0;
  will-change: transform, opacity;
}
.curs :deep(.cur::before) {
  content: '';
  position: absolute;
  inset: 0 auto 0 calc(var(--w) / -2);
  width: var(--w);
  border-radius: 0 8px 8px 0;
  background: rgb(var(--tone-rgb) / 62%);
  box-shadow:
    0 0 0 1px rgb(var(--pen-rgb) / 13%),
    0 3px 14px rgb(var(--pen-rgb) / 15%);
}
.curs :deep(i) {
  position: absolute;
  inset: 0 calc(var(--w) / 2) 0 auto;
  width: 230px;
  transform-origin: 100% 0;
  transform: scaleX(0.01);
  will-change: transform;
  background: linear-gradient(
    270deg,
    rgb(var(--tone-rgb) / 62%),
    rgb(var(--tone-rgb) / 46%) 24%,
    rgb(var(--tone-rgb) / 20%) 58%,
    rgb(var(--tone-rgb) / 5%) 86%,
    #0000
  );
}
.curs.block:not(.bare) :deep(.cur::before) {
  clip-path: inset(-24px -24px -24px 0);
}
.curs.bare :deep(i) {
  display: none;
}
.curs.bare :deep(.cur::before) {
  border-radius: 8px;
}
.curs.line :deep(i),
.curs.glow :deep(i) {
  right: 0;
}
.curs.line :deep(.cur::before) {
  left: -1.5px;
  width: 3px;
  border-radius: 2px;
  background: var(--tone);
}
.curs.glow :deep(.cur::before) {
  left: -20px;
  width: 40px;
  border-radius: 0;
  box-shadow: none;
  background: radial-gradient(
    closest-side,
    rgb(var(--tone-rgb) / 78%),
    rgb(var(--tone-rgb) / 34%) 45%,
    rgb(var(--tone-rgb) / 9%) 74%,
    #0000
  );
}
.curs.glow :deep(i) {
  background: radial-gradient(
    100% 50% at 100% 50%,
    rgb(var(--tone-rgb) / 42%),
    rgb(var(--tone-rgb) / 16%) 55%,
    #0000
  );
}
.score.hued :deep(g.c0) {
  color: var(--c0);
  fill: var(--c0);
  stroke: var(--c0);
}
.score.hued :deep(g.c1) {
  color: var(--c1);
  fill: var(--c1);
  stroke: var(--c1);
}
.score.hued :deep(g.c2) {
  color: var(--c2);
  fill: var(--c2);
  stroke: var(--c2);
}
.score.hued :deep(g.c3) {
  color: var(--c3);
  fill: var(--c3);
  stroke: var(--c3);
}
.score.hued :deep(g.c4) {
  color: var(--c4);
  fill: var(--c4);
  stroke: var(--c4);
}
.score.hued :deep(g.c5) {
  color: var(--c5);
  fill: var(--c5);
  stroke: var(--c5);
}
.score.hued :deep(g.c6) {
  color: var(--c6);
  fill: var(--c6);
  stroke: var(--c6);
}
.lp {
  position: absolute;
  left: 0;
  top: 0;
  background: var(--mk);
  opacity: 0.15;
}
.lp.a {
  border-radius: 14px 0 0 14px;
}
.lp.z {
  border-radius: 0 14px 14px 0;
}
.lp.a.z {
  border-radius: 14px;
}
.lp.zn {
  background: var(--pen);
  opacity: 0.06;
  animation: seek 0.6s ease;
}
@keyframes seek {
  from {
    opacity: 0;
  }
}
.tag {
  position: absolute;
  left: 0;
  top: 0;
  width: 0;
  pointer-events: none;
}
.tag b {
  position: absolute;
  transform: translateX(-50%);
  font: 600 14px/1 var(--display);
  opacity: 0.85;
}
.tag.now b {
  margin-top: 4px;
  padding: 4px 11px 5px;
  border-radius: 14px;
  font-size: 21px;
  opacity: 1;
  color: var(--edge);
  background: var(--lit);
}
.tag.now.off {
  visibility: hidden;
}
.kids .tag b {
  font-size: 17px;
}
.pen {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  overflow: visible;
  animation: back 0.5s ease;
}
.pen path,
.said path {
  fill: none;
  stroke: #b8321f;
  stroke-width: 2.2;
  stroke-linecap: round;
  stroke-linejoin: round;
  opacity: 0.86;
}
.pen text {
  font: 700 15px var(--display);
  fill: #b8321f;
  text-anchor: middle;
}
.night .pen path,
.night .said path {
  stroke: #ff9d7a;
}
.night .pen text {
  fill: #ff9d7a;
}
.said {
  position: absolute;
  left: 50%;
  bottom: calc(118px + var(--sb));
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 6px 18px;
  flex-wrap: wrap;
  justify-content: center;
  width: max-content;
  max-width: calc(100% - 24px);
  padding: 6px 10px 6px 20px;
  min-height: 52px;
  border-radius: 26px;
  background: #fbf5e6;
  color: #1d1815;
  box-shadow: 0 4px 18px #0003;
  font-weight: 600;
  font-size: 16px;
  animation: rise 0.4s var(--ease);
}
.night .said {
  background: var(--key);
  color: #f7f0e1;
}
.said b {
  font: 800 24px var(--display);
}
.said span {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.said svg {
  height: 22px;
}
.said .x {
  width: 44px;
  height: 44px;
  display: grid;
  place-items: center;
  opacity: 0.7;
}
.tips {
  padding: 14px 14px 14px 22px;
  gap: 12px 22px;
}
.tips p {
  margin: 0;
  flex: 1 1 260px;
  max-width: 440px;
  font-weight: 400;
  line-height: 1.45;
}
.tips ul {
  margin: 0;
  padding: 0;
  list-style: none;
  font-weight: 400;
  line-height: 1.55;
}
.tips b {
  font: 600 1em var(--body);
}
.stand .said :deep(.btn.soft) {
  background: #1d181514;
  color: inherit;
}
.stand.night .said :deep(.btn.soft) {
  background: #ffffff1c;
}
.said .btn {
  width: auto;
  height: auto;
  display: inline-flex;
  opacity: 1;
}
.quiet {
  margin: 6px 0 14px;
}
.quiet small {
  display: block;
  font-size: 15px;
  font-weight: 400;
}
.size {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  padding: 14px 26px;
  border-radius: 30px;
  background: #17212be6;
  color: #f7f0e1;
  font: 800 34px/1 var(--display);
  pointer-events: none;
}
.er {
  color: #ffc4b3;
  margin: 6px 0;
}
.tip {
  margin-top: 12px;
}
.line {
  position: absolute;
  inset: auto 0 0;
  height: 4px;
}
.line i {
  display: block;
  height: 100%;
  background: var(--mk);
  transform-origin: 0 0;
  transform: scaleX(0);
}
.kids .line {
  height: 12px;
  background: #17324d1f;
  z-index: 2;
}
.kids .line i {
  background: #ffb42e;
}
.rider {
  position: absolute;
  left: 0;
  bottom: 4px;
  width: 64px;
  height: 64px;
  pointer-events: none;
}
.rider img {
  width: 64px;
  height: 64px;
  transform-origin: 50% 100%;
}
.rider .hop {
  animation: hop 0.6s ease-in-out infinite;
}
@keyframes hop {
  0%,
  to {
    transform: translateY(0) scale(1.05, 0.95);
  }
  50% {
    transform: translateY(-14px) rotate(6deg);
  }
}
.kids .ctl {
  bottom: calc(84px + var(--sb));
}
.stand.kids .solo {
  bottom: calc(88px + var(--sb));
}
/* Several buttons on the left leave little room for the ones in the middle */
@media (min-width: 881px) {
  .stand:not(.kids) .solo {
    flex-wrap: wrap-reverse;
    max-width: calc(50% - 270px);
  }
}
@media (max-width: 880px) {
  .stand.kids .solo {
    bottom: calc(164px + var(--sb));
  }
}
@media (max-height: 480px) {
  .stand.kids .solo,
  .kids .ctl {
    bottom: calc(70px + var(--sb));
  }
}
.top {
  isolation: isolate;
  position: absolute;
  inset: 0 0 auto;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: calc(12px + var(--st)) calc(14px + var(--sr)) 26px calc(14px + var(--sl));
  transition:
    transform 0.45s var(--ease),
    opacity 0.3s;
}
.top::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -1;
  background: var(--edge) var(--tile) 0 0/768px;
  -webkit-mask: linear-gradient(#000 55%, #0000);
  mask: linear-gradient(#000 55%, #0000);
}
.playing .top {
  transform: translateY(-100%);
  opacity: 0;
  pointer-events: none;
}
.ttl {
  min-width: 0;
}
.ttl h1 {
  font-size: 21px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.ttl p {
  font-size: 15px;
  opacity: 0.72;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.stand .btn.soft {
  background: #17212b;
  color: #f7f0e1;
}
.night .btn.soft {
  background: var(--key);
}
.stand .top .btn.soft {
  background: #17212b18;
  color: inherit;
}
.night .top .btn.soft {
  background: #ffffff1a;
}
.stand .btn.sel,
.stand .top .btn.sel {
  background: var(--amber);
  color: #2a1c04;
}
.ctl {
  position: absolute;
  left: 50%;
  bottom: calc(18px + var(--sb));
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  animation: rise 0.4s var(--ease);
  max-width: calc(100% - 20px);
}
/* Buttons with words: in a narrow screen they go in two rows */
.ctl.back {
  flex-wrap: wrap;
  width: max-content;
}
.go {
  width: 84px;
  height: 84px;
  border-radius: 42px;
  padding: 0;
  flex: none;
  box-shadow: 0 8px 26px #0005;
}
.go svg {
  margin-left: 3px;
}
/* Always in the same corner, playing or not: it is found without looking */
.stand .solo {
  position: absolute;
  left: calc(18px + var(--sl));
  bottom: calc(32px + var(--sb));
  display: flex;
  gap: 10px;
}
.stand .solo .btn {
  min-height: 56px;
  padding: 0 22px 0 18px;
  border-radius: 28px;
  background: #17212b;
  color: #f7f0e1;
  box-shadow: 0 4px 16px #0003;
}
.stand .solo .round {
  width: 56px;
  padding: 0;
}
.stand.night .solo .btn {
  background: var(--key);
}
.stand .solo .btn[aria-pressed='true'] {
  background: var(--amber);
  color: #2a1c04;
}
/* Smaller than a control of always: they say what is on, and they are only there when something is */
.stand .chips {
  flex-wrap: wrap;
  right: 0;
  width: max-content;
  max-width: calc(100% - 36px);
  gap: 8px;
}
.stand .chips .btn,
.stand.night .chips .btn {
  min-height: 44px;
  padding: 0 14px;
  gap: 7px;
  font-size: 16px;
  background: var(--amber);
  color: #2a1c04;
}
.hlp {
  display: flex;
  gap: 14px;
  margin: 0 0 14px;
  line-height: 1.45;
}
.hlp b {
  display: block;
}
.pick {
  background: #17212b;
  color: #f7f0e1;
  border-radius: 34px;
  padding: 9px 9px 9px 24px;
  font-weight: 600;
}
.night .pick {
  background: var(--key);
}
.pick .btn.soft {
  background: #ffffff22;
}
.live {
  position: absolute;
  right: calc(14px + var(--sr));
  top: calc(12px + var(--st));
  display: flex;
  align-items: center;
  gap: 14px;
  font-weight: 600;
  font-size: 16px;
  padding-left: 18px;
  border-radius: 26px;
  background: #17212b26;
}
.night .live {
  background: rgb(var(--edge-rgb) / 66%);
}
.deaf {
  position: absolute;
  right: calc(14px + var(--sr));
  top: calc(76px + var(--st));
  width: min(380px, calc(100% - 28px));
  padding: 16px 18px;
  border-radius: 18px;
  background: var(--card);
  color: #fff;
  box-shadow: 0 8px 30px #0005;
}
.deaf p {
  margin: 6px 0 12px;
  line-height: 1.4;
}
.turns {
  position: absolute;
  left: 50%;
  bottom: calc(22px + var(--sb));
  transform: translateX(-50%);
  display: flex;
  align-items: center;
  gap: 14px;
  max-width: calc(100% - 20px);
  padding: 5px 5px 5px 20px;
  border-radius: 30px;
  background: #17212b;
  color: #f7f0e1;
  font-weight: 600;
  font-size: 16px;
  white-space: nowrap;
  box-shadow: 0 4px 16px #0003;
}
.turns.near {
  flex-direction: column;
  align-items: stretch;
  gap: 6px;
  padding: 12px 16px;
  border-radius: 22px;
  text-align: center;
  font-size: 19px;
  white-space: normal;
}
.near:has(.ahead) {
  width: min(660px, 100% - 20px);
}
.near small {
  font-size: 15px;
  opacity: 0.8;
}
.ahead {
  padding: 2px 8px;
  border-radius: 10px;
  background: #f3ead6;
  color: #17120c;
}
/* Lying down there is no room: what is being played comes first */
@media (max-height: 480px) {
  .near:has(.ahead) {
    width: auto;
  }
  .near .ahead,
  .near small {
    display: none;
  }
}
.ahead :deep(svg) {
  display: block;
  width: 100%;
  height: auto;
  color: inherit;
  fill: currentColor;
}
.sgn {
  position: absolute;
  left: 0;
  top: -44px;
  height: 0;
  color: var(--mk);
}
.sgn span {
  display: flex;
  align-items: flex-end;
  gap: 5px;
  height: 44px;
  min-width: 44px;
  padding-bottom: 5px;
  font:
    italic 600 16px/22px Georgia,
    serif;
  white-space: nowrap;
}
.sgn.end span {
  transform: translateX(-100%);
}
.playing .sgn {
  pointer-events: none;
}
.cod {
  margin: 14px 0;
  display: flex;
  gap: 14px;
  align-items: center;
}
.night .turns {
  background: var(--key);
}
.turns .seg {
  background: #ffffff14;
}
.turns .seg button {
  padding: 0 16px;
  color: inherit;
}
.turns .seg [aria-pressed='true'] {
  background: var(--amber);
  color: #2a1c04;
}
@media (max-width: 420px) {
  .turns {
    gap: 8px;
    padding-left: 14px;
    font-size: 15px;
  }
  .turns .seg button {
    padding: 0 11px;
  }
}
.fps {
  opacity: 0.6;
  font-size: 15px;
}
.live button {
  width: 50px;
  height: 50px;
  display: grid;
  place-items: center;
}
.wait {
  position: absolute;
  inset: 0;
  display: grid;
  place-content: center;
  justify-items: center;
  gap: 16px;
  text-align: center;
  padding: 24px;
  background: var(--edge);
}
.wait h2 {
  font-size: 32px;
}
.wait .dim {
  color: inherit;
  opacity: 0.75;
}
.bar {
  width: min(300px, 70vw);
  height: 8px;
  border-radius: 4px;
  background: #7777;
  overflow: hidden;
}
.bar i {
  display: block;
  height: 100%;
  background: var(--coral);
  transform-origin: 0 0;
  transition: transform 0.3s;
}
.count {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  font: 800 min(46vh, 46vw)/1 var(--display);
  color: var(--mk);
  pointer-events: none;
  opacity: 0.5;
}
/* Only where there is room beside the number */
.beats {
  position: absolute;
  z-index: 2;
  right: 5%;
  bottom: 12%;
  pointer-events: none;
}
@media (max-width: 760px), (max-height: 560px) {
  .beats {
    display: none;
  }
}
.pop-enter-active {
  transition:
    transform 0.28s var(--ease),
    opacity 0.12s;
}
.pop-leave-active {
  transition: opacity 0.16s;
}
.pop-enter-from {
  transform: scale(1.35);
  opacity: 0;
}
.pop-leave-to {
  opacity: 0;
}
.spd {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 26px;
  margin-bottom: 6px;
}
.spd div {
  text-align: center;
  min-width: 130px;
}
.spd b {
  display: block;
  font: 800 48px/1 var(--display);
}
.wrap {
  flex-wrap: wrap;
  gap: 8px;
  margin: 6px 0 14px;
}
.vol {
  display: block;
  font-weight: 600;
  margin-bottom: 4px;
}
h3 {
  font-size: 19px;
  margin: 16px 0 4px;
}
.acts {
  margin-top: 18px;
  flex-wrap: wrap;
}
@keyframes back {
  from {
    opacity: 0;
  }
}
@keyframes rise {
  from {
    transform: translate(-50%, 40px);
    opacity: 0;
  }
}
@media (max-width: 880px) {
  .stand .solo {
    bottom: calc(112px + var(--sb));
  }
  .stand.handy .solo {
    bottom: calc(var(--desk) + 104px);
  }
  .said {
    bottom: calc(180px + var(--sb));
  }
}
@media (max-width: 560px) {
  .ctl {
    gap: 7px;
  }
  .ctl .btn:not(.go, .big, .round) {
    padding: 0 15px;
  }
  .go {
    width: 76px;
    height: 76px;
  }
  .kids .ctl .btn {
    padding: 0 14px;
  }
  .kids .ctl .btn.round {
    padding: 0;
  }
}
/* Where there is no room for the words, the drawing. Only children have these in a row */
@media (max-width: 560px) {
  .solo .hk span {
    display: none;
  }
  .stand .solo .btn.hk {
    width: 56px;
    padding: 0;
  }
}
@media (max-width: 400px) {
  .stand .chips {
    gap: 6px;
  }
  .stand .chips .btn {
    padding: 0 10px;
  }
  .ctl {
    gap: 5px;
  }
  .ctl .btn:not(.go, .big, .round) {
    gap: 7px;
    padding: 0 11px;
  }
  .stand:not(.kids) .ctl .btn:not(.go, .big) svg {
    width: 20px;
  }
  .stand:not(.kids) .ctl .round {
    width: 48px;
  }
}
@media (max-width: 379px) {
  .stand:not(.kids) .sp1 svg {
    display: none;
  }
}
@media (max-width: 340px) {
  .stand:not(.kids) .mn1 svg {
    display: none;
  }
}
@media (max-height: 480px) {
  .stand .solo {
    bottom: calc(82px + var(--sb));
  }
  .stand .solo .btn {
    min-height: 46px;
  }
  .said {
    bottom: calc(136px + var(--sb));
    min-height: 44px;
    padding-block: 0;
  }
  .paper {
    padding-top: calc(64px + var(--st));
  }
  .go {
    width: 64px;
    height: 64px;
  }
  .ctl {
    bottom: calc(10px + var(--sb));
  }
  .top {
    padding-top: 8px;
  }
}
</style>
