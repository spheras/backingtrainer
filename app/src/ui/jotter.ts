import { computed, reactive, ref, shallowRef } from 'vue';
import type { Hook, Lead, Mark, MarkKind, MarkSheet, Profile } from '../core/types';
import {
  Past,
  along,
  apply,
  basisOf,
  blank,
  carry,
  inOrder,
  live,
  nearest,
  same,
  sits,
  type Step,
} from '../core/marks';
import { circle, seedOf, stamp } from '../core/strokes';
import { t } from '../core/i18n';
import { called, fingerings } from '../core/teachers';
import { marksOf, saveMarks, settings, toast } from '../core/state';
import './jot.css';

/** What the stand knows about a note: where it is on the paper */
export interface Spot {
  q: number;
  rest: boolean;
  x: number;
  y: number;
  s: number;
  els: SVGElement[];
  /** left, right, top and bottom of its heads */ box: [number, number, number, number];
}
export interface Row {
  t: number;
  b: number;
  l: number;
  r: number;
}
type Box = [left: number, right: number, top: number];
interface Drawn {
  id: string;
  spot: Spot;
  box: [number, number, number, number];
}

/** The ones that go on the note as soon as it is touched; the others have to be told what to say */
export const TOOLS: { kind: MarkKind; name: string; chips?: string[] }[] = [
  { kind: 'breath', name: 'Breath', chips: ['’', '(’)', 'N.B.'] },
  { kind: 'finger', name: 'Fingering' },
  { kind: 'ring', name: 'Circle' },
  { kind: 'sign', name: 'Accidental', chips: ['♯', '♭', '♮'] },
  { kind: 'dynamic', name: 'Dynamics', chips: ['pp', 'p', 'mp', 'mf', 'f', 'ff', 'cresc.', 'dim.'] },
  { kind: 'look', name: 'Glasses' },
  { kind: 'text', name: 'Words' },
];
export const KID_TOOLS: { kind: MarkKind; name: string; color: Lead }[] = [
  { kind: 'breath', name: 'Breath', color: 'blue' },
  { kind: 'ring', name: 'Watch out!', color: 'violet' },
  { kind: 'star', name: 'Star', color: 'graphite' },
];
const FINGER = 22,
  /** what may be over a note */ ABOVE =
    'g.note,g.rest,g.mRest,g.clef,g.tempo,g.dir,g.dynam,g.hairpin,g.trill,g.mordent,g.turn,g.fermata,g.artic,g.tupletNum,g.tupletBracket,g.ending,g.octave,g.harm,g.reh,g.mNum,g.breath,g.caesura';
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`);

/** The player's pencil. It keeps the marks, puts them on their notes and draws them; the stand only says where the notes are. */
export function jotter(
  show: (s: Spot) => void,
  who: () => Profile | null,
  /** on paper they are asked for apart */ always = false,
) {
  const sheet = shallowRef<MarkSheet | null>(null),
    on = ref(false),
    tool = ref<MarkKind>('breath'),
    said = reactive<Partial<Record<MarkKind, string>>>({ breath: '’', sign: '♯', dynamic: 'mf' }),
    /** the last fingering chosen for each note */ habit: Record<number, string> = {},
    lead = ref<Lead>('graphite'),
    /** the note that is lit, and the mark that would change */ at = shallowRef<Hook | null>(null),
    chosen = ref(''),
    can = ref<[boolean, boolean]>([false, false]);
  let past = new Past(),
    spots: Spot[] = [],
    rows: Row[] = [],
    host: HTMLElement | null = null,
    pitches = new Map<string, number[]>(),
    drawn: Drawn[] = [],
    inked: string[] = [],
    skies: (Box[] | undefined)[] = [],
    /** marks are kept on the notes of the page; this is how far from them they sound */ up = 0;

  const marks = computed(() => (sheet.value?.marks ?? []).filter(live)),
    seen = computed(() => on.value || ((always || settings.marks) && marks.value.length > 0)),
    mark = computed(() => marks.value.find((m) => m.id === chosen.value) ?? null),
    /** fingerings to choose from for the note that is lit */ offers = computed(() =>
      at.value ? fingerings(at.value.midi + up) : [],
    );

  /* ── Keeping ── */
  async function load(
    piece: string,
    part: 1 | 2,
    parsed: Parameters<typeof basisOf>[0],
    transpose: number,
    lift = 0,
  ) {
    const p = who();
    up = lift;
    past = new Past();
    can.value = past.can;
    at.value = null;
    chosen.value = '';
    sheet.value = null;
    if (!p) return;
    const basis = basisOf(parsed, transpose),
      kept = await marksOf(p.id, piece, part).catch(() => undefined);
    pitches = new Map();
    for (const [q, midi] of basis) pitches.set(q.toFixed(3), [...(pitches.get(q.toFixed(3)) ?? []), midi]);
    if (!kept) {
      sheet.value = blank(p.id, piece, part, basis);
      return;
    }
    const now = carry(kept, basis);
    sheet.value = now;
    if (same(kept.basis, basis)) return;
    const doubt = now.marks.filter((m) => live(m) && m.check).length;
    if (doubt)
      toast(
        doubt === 1
          ? t('The score has been corrected: look over one of your marks')
          : t('The score has been corrected: look over {0} of your marks', doubt),
      );
    keep();
  }
  function keep() {
    if (sheet.value)
      void saveMarks(sheet.value).catch(() =>
        toast(t('Your marks could not be saved: the browser does not allow it')),
      );
  }
  function write(step: Step) {
    if (!sheet.value) return;
    sheet.value = apply(sheet.value, step, Date.now());
    can.value = past.can;
    keep();
    draw();
  }
  function change(was: Mark | null, is: Mark | null) {
    const step = [{ id: (is ?? was)!.id, was, is }];
    past.add(step);
    chosen.value = is?.id ?? '';
    at.value = is?.at ?? null;
    write(step);
  }
  const put = (kind: MarkKind, text = '', color = lead.value) =>
    at.value &&
    change(null, {
      id: Math.random().toString(36).slice(2, 10),
      kind,
      at: at.value,
      ...(text ? { text } : {}),
      color,
      when: 0,
    });
  function edit(x: Partial<Mark>) {
    const m = mark.value;
    if (!m) return;
    const { check: _, ...rest } = m;
    change(m, { ...rest, ...x });
  }

  /* ── What the tray does ── */
  function pick(kind: MarkKind, color?: Lead) {
    if (color) lead.value = color;
    tool.value = kind;
    chosen.value = '';
    draw();
  }
  /** Says what the mark that is lit says, or what the next ones will */
  function say(text: string) {
    text = text.trim();
    const m = mark.value;
    if (tool.value === 'finger' && at.value && text) habit[at.value.midi] = text;
    if (tool.value in said) said[tool.value] = text;
    if (m && m.kind === tool.value) {
      if (!text) erase();
      else if (text !== m.text) edit({ text });
    } else if (text && !(tool.value in said)) put(tool.value, text);
  }
  function tint(c: Lead) {
    lead.value = c;
    if (mark.value && mark.value.color !== c) edit({ color: c });
  }
  function erase() {
    if (mark.value) change(mark.value, null);
  }
  function wipe() {
    const step = marks.value.map((m) => ({ id: m.id, was: m, is: null }));
    if (!step.length) return;
    past.add(step);
    chosen.value = '';
    at.value = null;
    write(step);
  }
  function again(back: boolean) {
    const s = back ? past.undo() : past.redo();
    if (!s) return;
    const m = s.length === 1 ? s[0].is : null;
    chosen.value = m?.id ?? '';
    at.value = m?.at ?? null;
    if (m) tool.value = m.kind;
    write(s);
    see();
  }
  function move(dir: 1 | -1) {
    const m = mark.value;
    if (!at.value) return;
    const k = along(
      spots,
      at.value,
      dir,
      m ? marks.value.filter((x) => x.kind === m.kind && x.id !== m.id).map((x) => x.at.q) : [],
    );
    if (k === null) return;
    const to = hook(spots[k]);
    if (m) edit({ at: to });
    else {
      at.value = to;
      draw();
    }
    see();
  }
  /** Brings the note that is lit to where it can be seen */
  function see() {
    const p = at.value && spots.find((x) => Math.abs(x.q - at.value!.q) < 2e-3);
    if (p) show(p);
  }
  function enter() {
    settings.marks = true;
    on.value = true;
    if (who()?.kids) pick(KID_TOOLS[0].kind, KID_TOOLS[0].color);
  }
  function leave() {
    if (!on.value) return;
    on.value = false;
    at.value = null;
    chosen.value = '';
    draw();
  }

  /* ── The finger ── */
  function hook(p: Spot, y = -Infinity): Hook {
    if (p.rest) return { q: +p.q.toFixed(3), midi: 0 };
    const all = heads(p);
    all.sort((a, b) => Math.abs(a.y - y) - Math.abs(b.y - y));
    return { q: +p.q.toFixed(3), midi: all[0]?.midi ?? 0 };
  }
  /** The heads of a note or a chord, each with what it sounds: the highest on the paper is the highest that sounds */
  function heads(p: Spot) {
    const base = host!.getBoundingClientRect(),
      l = (pitches.get(p.q.toFixed(3)) ?? []).filter((m) => m).sort((a, b) => b - a),
      r = p.els
        .map((g) => (g.querySelector('.notehead') ?? g).getBoundingClientRect())
        .sort((a, b) => a.top - b.top);
    return r.map((b, i) => ({
      midi: l[Math.min(i, l.length - 1)] ?? 0,
      y: b.top + b.height / 2 - base.top,
      box: [b.left - base.left, b.right - base.left, b.top - base.top, b.bottom - base.top] as Spot['box'],
    }));
  }
  /** A touch on the paper: a mark, if it is nearer than the note; if not, the nearest note */
  function tap(x: number, y: number) {
    const far = (b: Spot['box']) =>
        Math.hypot(Math.max(0, b[0] - x, x - b[1]), Math.max(0, b[2] - y, y - b[3])),
      s = rows.reduce(
        (a, r, i) => (Math.abs(y - (r.t + r.b) / 2) < Math.abs(y - (rows[a].t + rows[a].b) / 2) ? i : a),
        0,
      ),
      p = spots[nearest(spots, x, s)],
      row = rows[s];
    if (!p || !row) return;
    const hit = drawn.map((d) => ({ d, k: far(d.box) })).sort((a, b) => a.k - b.k)[0],
      to = far(p.box);
    if (hit && hit.k <= FINGER && hit.k < to) {
      choose(hit.d.id);
      return;
    }
    // In the margins there is nothing to write on: it only lets go of the mark
    if (y < row.t - (row.b - row.t) * 2 || y > row.b + (row.b - row.t) * 2) {
      at.value = null;
      chosen.value = '';
      draw();
      return;
    }
    const k = tool.value,
      own = marks.value.find((m) => m.kind === k && sits(m, p.q));
    if (own) {
      choose(own.id);
      return;
    }
    at.value = hook(p, y);
    chosen.value = '';
    const text = k === 'finger' ? habit[at.value.midi] : said[k];
    if (text || k === 'ring' || k === 'look' || k === 'star') put(k, text);
    else draw();
  }
  function choose(id: string) {
    const m = marks.value.find((x) => x.id === id);
    if (!m || !sheet.value) return;
    tool.value = m.kind;
    chosen.value = id;
    at.value = m.at;
    lead.value = m.color;
    if (m.kind in said) said[m.kind] = m.text;
    if (m.check) {
      // it has been looked at
      const { check: _, ...rest } = m;
      sheet.value = apply(sheet.value, [{ id, was: m, is: rest }], Date.now());
      keep();
    }
    draw();
  }
  function key(e: KeyboardEvent): boolean {
    if ((e.target as HTMLElement).closest('input,select')) return false;
    const k = e.key.toLowerCase(),
      ctrl = e.ctrlKey || e.metaKey;
    if (ctrl && k === 'z') again(!e.shiftKey);
    else if (ctrl && k === 'y') again(false);
    else if (ctrl || e.altKey) return false;
    else if (k === 'arrowleft') move(-1);
    else if (k === 'arrowright') move(1);
    else if (k === 'delete' || k === 'backspace') erase();
    else return !/^( |enter|escape|page|arrow|mediaplay)/.test(k) && k.length === 1; // the other letters belong to the stand
    return true;
  }

  /* ── The paper ── */
  /** The notes have a new place */
  function lay(p: Spot[], r: Row[], score: HTMLElement) {
    spots = p;
    rows = r;
    host = score.parentElement;
    skies = [];
    inked = [];
    if (seen.value) draw();
  }
  /** What the engraver put in a line of music, so as not to write over it. A slur is looked at by pieces: its box is much bigger. */
  function sky(sys: Element, s: number): Box[] {
    if (skies[s]) return skies[s]!;
    const base = host!.getBoundingClientRect(),
      out: Box[] = [];
    sys.querySelectorAll(ABOVE).forEach((g) => {
      const b = g.getBoundingClientRect();
      if (b.width) out.push([b.left - base.left, b.right - base.left, b.top - base.top]);
    });
    sys.querySelectorAll<SVGPathElement>('g.slur path,g.tie path').forEach((g) => {
      const m = g.getScreenCTM(),
        long = g.getTotalLength();
      if (!m) return;
      const at = Array.from({ length: 17 }, (_, i) => {
        const c = g.getPointAtLength((long * i) / 16);
        return [m.a * c.x + m.c * c.y + m.e - base.left, m.b * c.x + m.d * c.y + m.f - base.top];
      });
      for (let i = 0; i < 16; i++)
        out.push([
          Math.min(at[i][0], at[i + 1][0]),
          Math.max(at[i][0], at[i + 1][0]),
          Math.min(at[i][1], at[i + 1][1]),
        ]);
    });
    return (skies[s] = out);
  }
  /** Each line of music has its own drawing inside, so the marks travel with it. Only the lines that change are painted again. */
  function draw() {
    if (!host) return;
    drawn = [];
    const base = host.getBoundingClientRect(),
      all = new Map(spots.map((p) => [p.q.toFixed(3), p])),
      of = new Map<number, Mark[]>();
    if (seen.value)
      for (const m of inOrder(marks.value)) {
        const p = all.get(m.at.q.toFixed(3));
        if (p) of.set(p.s, [...(of.get(p.s) ?? []), m]);
      }
    const lit = on.value && at.value ? all.get(at.value.q.toFixed(3)) : undefined;
    host.querySelectorAll<HTMLElement>('.sys').forEach((sys, s) => {
      const l = of.get(s) ?? [],
        svg = sys.querySelector(':scope>.jot');
      if (!l.length && lit?.s !== s) {
        svg?.remove();
        inked[s] = '';
        return;
      }
      const o = sys.getBoundingClientRect(),
        k = Math.max((rows[s].b - rows[s].t) / 4, 7),
        air = sky(sys, s).slice();
      const ink =
        (lit?.s === s ? halo(lit, k, at.value!) : '') +
        l.map((m) => one(m, all.get(m.at.q.toFixed(3))!, k, air)).join('');
      if (inked[s] === ink && svg) return;
      inked[s] = ink;
      const html = `<svg class="jot" aria-hidden="true"><g transform="translate(${(base.left - o.left).toFixed(1)} ${(base.top - o.top).toFixed(1)})">${ink}</g></svg>`;
      svg?.remove();
      sys.insertAdjacentHTML('beforeend', html);
    });
  }
  function head(p: Spot, h: Hook): Spot['box'] {
    return (!p.rest && p.els.length > 1 && heads(p).find((x) => x.midi === h.midi)?.box) || p.box;
  }
  function halo(p: Spot, k: number, h: Hook) {
    const b = head(p, h),
      r = 0.75 * k;
    return `<rect class="lit" x="${(b[0] - r).toFixed(1)}" y="${(b[2] - r).toFixed(1)}" width="${(b[1] - b[0] + 2 * r).toFixed(1)}" height="${(b[3] - b[2] + 2 * r).toFixed(1)}" rx="${r.toFixed(1)}"/>`;
  }
  /** Draws a mark over its note, above all that is already there */
  function one(m: Mark, p: Spot, k: number, air: Box[]): string {
    const seed = seedOf(m.id),
      row = rows[p.s],
      cls = `m ${m.color} ${m.kind}${m.check ? ' check' : ''}${m.id === chosen.value ? ' now' : ''}`,
      tag = `<g class="${cls}" data-m="${m.id}" data-q="${m.at.q}"`;
    if (m.kind === 'ring') {
      const b = head(p, m.at),
        x = (b[0] + b[1]) / 2,
        y = (b[2] + b[3]) / 2,
        rx = (b[1] - b[0]) / 2 + 0.62 * k,
        ry = (b[3] - b[2]) / 2 + 0.62 * k;
      drawn.push({ id: m.id, spot: p, box: [x - rx, x + rx, y - ry, y + ry] });
      air.push([x - rx, x + rx, y - ry]);
      return `${tag}><path d="${circle(x, y, rx, ry, seed)}" stroke-width="${thick(0.19, k)}"/></g>`;
    }
    const text = m.kind === 'finger' ? called(m.text ?? '') : (m.text ?? ''),
      g = stamp(m, text === '1 + 1' ? '1+1' : text, k, seed),
      w = g?.w ?? text.length * k * 1.05,
      h = g?.h ?? k * 1.9;
    let x = (p.box[0] + p.box[1]) / 2;
    if (m.kind === 'breath') {
      // after the note, half-way to the next one, or at the end of the line
      const i = spots.indexOf(p),
        n = spots.slice(i + 1).find((o) => o.s === p.s && o.x > p.x + 1);
      x = n ? (p.box[1] + n.box[0]) / 2 : Math.max((p.box[1] + row.r) / 2, row.r - 1.3 * k);
    }
    x = Math.min(Math.max(x, row.l + w / 2), row.r - w / 2);
    const side = (m.kind === 'breath' ? 0.15 : 0.25) * k,
      a = x - w / 2 - side,
      b = x + w / 2 + side,
      roof = Math.min(
        row.t - (m.kind === 'breath' ? 0 : 0.2 * k),
        ...air.filter((o) => o[0] < b && o[1] > a).map((o) => o[2]),
      ),
      y = roof - 0.45 * k;
    drawn.push({ id: m.id, spot: p, box: [x - w / 2, x + w / 2, y - h, y] });
    air.push([x - w / 2 - 0.2 * k, x + w / 2 + 0.2 * k, y - h]);
    const box = (c: string) =>
        `<rect class="${c}" x="${(x - w / 2 - 6).toFixed(1)}" y="${(y - h - 5).toFixed(1)}" width="${(w + 12).toFixed(1)}" height="${(h + 10).toFixed(1)}" rx="8"/>`,
      now = (m.id === chosen.value ? box('lit') : '') + (m.check ? box('doubt ' + m.color) : '');
    return (
      now +
      `${tag} transform="translate(${x.toFixed(1)} ${y.toFixed(1)})">` +
      (g
        ? `<path d="${g.d}" stroke-width="${thick(g.fat, k)}"/>`
        : `<text font-size="${(k * 1.9).toFixed(1)}">${esc(text)}</text>`) +
      '</g>'
    );
  }
  const thick = (f: number, k: number) => Math.max(1.4, f * k).toFixed(2);

  return reactive({
    on,
    tool,
    said,
    lead,
    at,
    mark,
    marks,
    seen,
    offers,
    /** what the note that is lit sounds, or null */ sounding: computed(() =>
      at.value?.midi ? at.value.midi + up : null,
    ),
    can,
    load,
    enter,
    leave,
    pick,
    say,
    tint,
    erase,
    wipe,
    move,
    tap,
    key,
    lay,
    draw,
    see,
    undo: () => again(true),
    redo: () => again(false),
  });
}
export type Jotter = ReturnType<typeof jotter>;
