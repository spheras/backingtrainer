<script setup lang="ts">
import { nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue';
import type { PieceCard, PieceInfo } from '../core/types';
import { pieceInfo, pieceScore } from '../core/content';
import { interval } from '../core/instruments';
import { download, shareable, shareFile } from '../core/save';
import { profile, settings } from '../core/state';
import { t, tone } from '../core/i18n';
import { layoutScore, loadScore, type Parsed } from '../score/client';
import { flat, lines, moved, picture, reach, stamp, write, type Ink, type Op } from '../score/flat';
import { PAPERS, share, usual, type Paper } from '../score/paper';
import { pdf, type Page } from '../score/pdf';
import Icon from './Icon.vue';
import Sheet from './Sheet.vue';
import Toggle from './Toggle.vue';
import { jotter, type Row, type Spot } from './jotter';
/** The score on paper: to look at, save as a PDF or print. It is laid out again for the sheet, with the marks of the player if they are wanted. */
const p = defineProps<{
  card: PieceCard;
  part?: 1 | 2;
  /** The one that is open on the stand: it is not read again, as its notes would change their names */ parsed?: Parsed;
}>();
defineEmits<{ close: [] }>();

/** The music is engraved this wide, in pixels, and each one is this much of a point */
const WIDE = 720,
  K = 0.71;
const SIZES = [
  ['Small', 0.8],
  ['Normal', 1],
  ['Large', 1.3],
] as const;
const size = ref(1),
  paper = ref<Paper>(usual(navigator.language)),
  voice = ref<1 | 2>(p.part ?? 1),
  names = ref(settings.names),
  pencil = ref(settings.marks),
  busy = ref(true),
  failed = ref(''),
  shown = shallowRef<string[]>([]),
  proof = ref<HTMLElement>(),
  score = ref<HTMLElement>();
const jot = jotter(
  () => {},
  () => profile.value,
  true,
);
let info: PieceInfo | undefined,
  read: Parsed | undefined,
  icon: Ink | null | undefined,
  of = 0,
  pages: Page[] = [],
  made: Promise<File> | undefined,
  turn = 0;
/** The scores of other people have this long to be drawn */
const patience = p.card.library ? 20_000 : 0;

async function open() {
  if (read && of === voice.value) return;
  info = await pieceInfo(p.card, voice.value);
  const tr = (profile.value?.transpose ?? 0) + (info.up ?? 0);
  read =
    p.parsed ??
    (await loadScore(
      { data: await pieceScore(p.card, voice.value), transpose: interval(tr), beat: info.beat },
      patience,
    ));
  of = voice.value;
  await jot.load(p.card.id, voice.value, read, tr, info.up);
}
/** Where each note and each line of music are, for the pencil */
function places(s: Parsed): [Spot[], Row[], { sys: number; x: number; y: number; name: string }[]] {
  const o = proof.value!.getBoundingClientRect(),
    divs = [...score.value!.querySelectorAll<HTMLElement>('.sys')],
    byId = new Map<string, [SVGElement, number]>(),
    spots: Spot[] = [],
    said: { sys: number; x: number; y: number; name: string }[] = [],
    low: number[] = [];
  const rows = divs.map((d, i): Row => {
    d.querySelectorAll<SVGElement>('g[id]').forEach((g) => byId.set(g.id, [g, i]));
    const l = [...d.querySelectorAll('g.staff>path')].map((x) => x.getBoundingClientRect()),
      b = Math.max(...l.map((r) => r.bottom));
    low[i] = Math.max(
      b + 12,
      ...[...d.querySelectorAll('g.note')].map((g) => g.getBoundingClientRect().bottom + 7),
    );
    return {
      t: Math.min(...l.map((r) => r.top)) - o.top,
      b: b - o.top,
      l: Math.min(...l.map((r) => r.left)) - o.left,
      r: Math.max(...l.map((r) => r.right)) - o.left,
    };
  });
  const seen = new Set<string>();
  for (const ev of s.events) {
    const els = ev.ids.map((i) => byId.get(i)).filter(Boolean) as [SVGElement, number][];
    if (!els.length) continue;
    const boxes = els.map(([g]) => (g.querySelector('.notehead') ?? g).getBoundingClientRect()),
      r = boxes[0];
    spots.push({
      q: ev.q,
      rest: ev.rest,
      x: r.left + r.width / 2 - o.left,
      y: r.top + r.height / 2 - o.top,
      s: els[0][1],
      els: els.map((x) => x[0]),
      box: [
        r.left - o.left,
        r.right - o.left,
        Math.min(...boxes.map((b) => b.top)) - o.top,
        Math.max(...boxes.map((b) => b.bottom)) - o.top,
      ],
    });
    if (ev.rest) continue;
    for (const id of ev.ids) {
      const g = byId.get(id);
      if (!g || seen.has(id) || !s.names[id]) continue;
      seen.add(id);
      const b = (g[0].querySelector('.notehead') ?? g[0]).getBoundingClientRect(),
        d = divs[g[1]].getBoundingClientRect();
      said.push({
        sys: g[1],
        x: b.left + b.width / 2 - d.left,
        y: low[g[1]] - d.top,
        name: s.names[id] + (s.signs[id] ?? ''),
      });
    }
  }
  return [spots, rows, said];
}
/** The names of the notes of a line of music. Where they come so fast that there is no room for them, half of them go a step lower. */
function under(said: { x: number; y: number; name: string }[]): Op[] {
  const ends = [-Infinity, -Infinity];
  return [...said]
    .sort((a, b) => a.x - b.x)
    .map((n) => {
      const is = (y: number, most?: number) =>
        write(tone(n.name), n.x, y, { size: 13, weight: 600, from: 'middle', most });
      let o = is(n.y + 12),
        at = ends.findIndex((e) => o.x >= e);
      if (at < 0) {
        at = ends[0] <= ends[1] ? 0 : 1;
        o = is(n.y + 12, Math.max(6, 2 * (n.x - ends[at])));
      }
      ends[at] = o.x + o.w - 1;
      return at ? { ...o, y: o.y + 13 } : o;
    });
}
/** Where the app is */
const SITE = 'tutti-academy.github.io';
const title = () => p.card.title,
  author = () => (p.card.composer ? t(p.card.composer) : '');
async function make() {
  const mine = ++turn;
  busy.value = true;
  failed.value = '';
  try {
    await open();
    if (mine !== turn) return;
    const s = read!,
      laid = await layoutScore({ width: WIDE, zoom: size.value }, patience);
    if (mine !== turn || !score.value) return;
    score.value.innerHTML = laid.systems.map((x) => `<div class="sys">${x}</div>`).join('');
    await nextTick();
    // The letters are painted by hand, and so they have to be here
    await Promise.all(
      ['400 20px Leipzig', '600 20px "Gabarito Variable"', '400 20px "Gabarito Variable"'].map((f) =>
        document.fonts.load(f, f.includes('Leipzig') ? '\ue1d5' : 'a♯').catch(() => []),
      ),
    );
    await document.fonts.ready;
    // The note at the end is worth having, but not worth being left without a score
    icon ??= await stamp('./icons/print.png', 56).catch(() => null);
    if (mine !== turn || !score.value) return;
    const [spots, rows, said] = places(s);
    if (pencil.value) jot.lay(spots, rows, score.value);
    const music = [...score.value.querySelectorAll<HTMLElement>('.sys')].map((d, i): Op[] => [
      ...flat(d),
      ...(names.value ? under(said.filter((n) => n.sys === i)) : []),
    ]);
    pages = compose(music);
    // Made before it is asked for: the share panel only opens right after the touch
    made = file();
    made.catch(() => {});
    clear();
    shown.value = pages.map((g) =>
      URL.createObjectURL(new Blob([picture(g.ops, g.wide, g.high)], { type: 'image/svg+xml' })),
    );
    busy.value = false;
  } catch (x) {
    if (mine !== turn) return;
    failed.value =
      navigator.onLine === false
        ? t('There is no connection, and this piece has not been downloaded yet.')
        : x instanceof Error
          ? x.message
          : String(x);
  }
}
/** The lines of music on their sheets, with the title on the first one. All in the pixels of the proof, and in points at the end. */
function compose(music: Op[][]): Page[] {
  const [wide, high] = PAPERS[paper.value].map((x) => x / K),
    side = (wide - WIDE) / 2,
    /** of the music: the engraver leaves some air at the sides */ edge = 12,
    top = 48,
    foot = 58,
    dim = 90,
    head: Op[] = [],
    under: Op[] = [];
  let y = 40;
  head.push(write(title(), wide / 2, y, { size: 38, weight: 600, from: 'middle', most: WIDE - 2 * edge }));
  const second = p.card.duo ? t('Part {0}', voice.value) : '',
    sub = [p.card.subtitle, second].filter(Boolean).join(' · ');
  if (sub)
    head.push(
      write(sub, wide / 2, (y += 27), { size: 18, grey: dim, from: 'middle', most: WIDE - 2 * edge }),
    );
  if (author())
    head.push(
      write(author(), side + WIDE - edge, (y += 30), { size: 17, from: 'right', most: WIDE - 2 * edge }),
    );
  y += 22;
  const rights = info?.rights ? lines(t(info.rights), WIDE - 2 * edge - 230, 11) : [],
    /** under the music of the last page: the rights and who made it */ tail = Math.max(
      56,
      rights.length * 14,
    );
  rights.forEach((l, i) =>
    under.push(write(l, side + edge, tail - 8 - (rights.length - 1 - i) * 14, { size: 11, grey: dim })),
  );
  // Who made it, at the end of all: the icon in black and white, and where to find the app
  const right = side + WIDE - edge,
    by = icon ? icon.w + 10 : 0;
  if (icon) under.push(...moved([icon], 1, right - icon.w, 0));
  under.push(
    write('Tutti Academy', right - by, 31, { size: 17, weight: 600, from: 'right' }),
    write(SITE, right - by, 48, { size: 12, grey: dim, from: 'right' }),
  );
  const spans = music.map(reach),
    room = high - top - foot,
    places = share([...spans.map(([a, b]) => b - a), tail + 6], room, y),
    count = Math.max(...places.map((x) => x.page)) + 1,
    out: Op[][] = Array.from({ length: count }, () => []);
  out[0].push(...moved(head, 1, 0, top));
  music.forEach((ops, i) =>
    out[places[i].page].push(...moved(ops, 1, side, top + places[i].y - spans[i][0])),
  );
  out[count - 1].push(...moved(under, 1, 0, high - foot - tail + 6));
  if (count > 1)
    out.forEach((ops, i) =>
      ops.push(
        write(`${title()} · ${i + 1} / ${count}`, wide / 2, high - 30, {
          size: 13,
          grey: dim,
          from: 'middle',
          most: WIDE - 2 * edge,
        }),
      ),
    );
  const [w, h] = PAPERS[paper.value];
  return out.map((ops) => ({ wide: w, high: h, ops: moved(ops, K, 0, 0) }));
}
function clear() {
  shown.value.forEach((u) => URL.revokeObjectURL(u));
}
onMounted(make);
watch([size, paper, voice, names, pencil], make);
onBeforeUnmount(() => {
  turn++;
  clear();
});
const PDF = 'application/pdf',
  shares = shareable('score.pdf', PDF);
async function file() {
  const name = [title(), author()].filter(Boolean).join(' - ');
  return new File(
    [await pdf(pages, { title: title(), author: author() })],
    `${name
      .replace(/[\\/:*?"<>|·]+/g, ' ')
      .replace(/ {2,}/g, ' ')
      .trim()}.pdf`,
    { type: PDF },
  );
}
async function save() {
  const f = await made!;
  download(f.name, f);
}
async function send() {
  const f = await made!;
  if (!(await shareFile(f))) download(f.name, f);
}
async function print() {
  const f = document.createElement('iframe');
  f.style.cssText = 'position:fixed;inset:auto 100% 100% auto;width:0;height:0;border:0';
  document.body.append(f);
  const d = f.contentDocument!,
    s = d.createElement('style'),
    [w, h] = PAPERS[paper.value];
  d.title = title();
  s.textContent = `@page{size:${w}pt ${h}pt;margin:0}body{margin:0}img{display:block;width:${w}pt;height:${h - 1}pt;break-after:page}img:last-child{break-after:auto}`;
  d.head.append(s);
  await Promise.all(
    pages.map((g) => {
      const i = d.createElement('img');
      // Its own copy: the ones on the screen go away when the panel is closed
      i.src = URL.createObjectURL(new Blob([picture(g.ops, g.wide, g.high)], { type: 'image/svg+xml' }));
      d.body.append(i);
      return i.decode().catch(() => {});
    }),
  );
  f.contentWindow!.focus();
  f.contentWindow!.print();
  window.focus(); // or the keys would go on being of the paper
  setTimeout(() => {
    d.querySelectorAll('img').forEach((i) => URL.revokeObjectURL(i.src));
    f.remove();
  }, 60_000);
}
</script>
<template>
  <Sheet :title="t('The score on paper')" @close="$emit('close')">
    <p v-if="failed" role="alert">{{ failed }}</p>
    <div v-else class="pp" :class="{ busy }" role="group" :aria-label="t('How it looks')">
      <img
        v-for="(u, i) in shown"
        :key="u"
        :src="u"
        :alt="t('Page {0} of {1}', i + 1, shown.length)"
        :style="{ aspectRatio: PAPERS[paper].join('/') }"
      /><i v-if="!shown.length" :style="{ aspectRatio: PAPERS[paper].join('/') }" />
    </div>
    <p class="dim small ct" aria-live="polite">
      {{
        busy ? t('Preparing the pages…') : shown.length === 1 ? t('One page') : t('{0} pages', shown.length)
      }}
    </p>
    <div class="acts">
      <button class="btn main" :disabled="busy" @click="save">
        <Icon name="download" />{{ t('Save the PDF') }}</button
      ><button v-if="shares" class="btn soft" :disabled="busy" @click="send">
        <Icon name="share" />{{ t('Share the PDF') }}</button
      ><button class="btn soft" :disabled="busy" @click="print">
        <Icon name="file" />{{ t('Print it') }}
      </button>
    </div>
    <div v-if="card.duo && !parsed" class="opt">
      <b>{{ t('Which part') }}</b>
      <div class="seg" role="group" :aria-label="t('Which part')">
        <button v-for="n in [1, 2] as const" :key="n" :aria-pressed="voice === n" @click="voice = n">
          {{ t('Part {0}', n) }}
        </button>
      </div>
    </div>
    <div class="opt">
      <b>{{ t('Size of the notes') }}</b>
      <div class="seg" role="group" :aria-label="t('Size of the notes')">
        <button v-for="[n, z] in SIZES" :key="n" :aria-pressed="size === z" @click="size = z">
          {{ t(n) }}
        </button>
      </div>
    </div>
    <div class="opt">
      <b>{{ t('Paper') }}</b>
      <div class="seg" role="group" :aria-label="t('Paper')">
        <button v-for="(_, n) in PAPERS" :key="n" :aria-pressed="paper === n" @click="paper = n">
          {{ t(n) }}
        </button>
      </div>
    </div>
    <Toggle v-if="jot.marks.length" v-model="pencil" :label="t('My marks')" />
    <Toggle v-model="names" :label="t('Note names')" />
    <Teleport to="body"
      ><div ref="proof" class="proof" aria-hidden="true">
        <div ref="score" /></div
    ></Teleport>
  </Sheet>
</template>
<style scoped>
.pp {
  display: flex;
  gap: 12px;
  margin: 0 -20px;
  padding: 4px 20px 10px;
  overflow-x: auto;
  overscroll-behavior-x: contain;
}
.pp img,
.pp i {
  flex: none;
  height: min(46vh, 420px);
  border-radius: 4px;
  background: #fff;
  box-shadow: 0 2px 10px #0004;
}
.pp > :first-child {
  margin-left: auto;
}
.pp > :last-child {
  margin-right: auto;
}
.busy img {
  opacity: 0.6;
}
.ct {
  margin: 0 0 12px;
  text-align: center;
}
.acts {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}
.acts .btn {
  flex: 1 1 170px;
}
.opt {
  display: grid;
  gap: 6px;
  margin: 16px 0 4px;
}
/* Engraved out of sight, always in black on white and always the same width */
.proof {
  position: fixed;
  left: -2000px;
  top: 0;
  width: 720px;
  color: #000;
  pointer-events: none;
  /* there are no colours on paper: all the pencils write the same */
  --graphite: #222;
  --blue: #222;
  --green: #222;
  --violet: #222;
  --display: 'Gabarito Variable', 'Trebuchet MS', sans-serif;
}
.proof :deep(.sys) {
  position: relative;
}
.proof :deep(.sys > svg:not(.jot)) {
  display: block;
  width: 100%;
  height: auto;
  color: #000;
  fill: currentColor;
}
.proof :deep(.jot .star path) {
  fill: none;
}
.proof :deep(.jot) {
  position: absolute;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
  fill: none;
}
</style>
