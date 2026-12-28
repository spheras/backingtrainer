import type { Scrap } from '../../core/wind';
import { EVENING, MORNING, shine, SUN } from './light';
import type { Page } from './page';
import { cut, Scissors, seeded, type Cut } from './paper';
import type { Decal, Painter, Rect, Sheet } from './painter';
import { SPACE } from '../../score/torn';

/**
 * What happens in the room of “The score in the wind”: the folder where the page is put together, the pieces on the floor, and how each one
 * comes, flies to its place or is taken by the wind. It decides nothing about the game: screens/Wind.vue tells it, and it draws.
 */
export interface Looks {
  /** the backgrounds of the app that are light have the light of the morning */ morning: boolean;
  /** nothing moves by itself, and what has to move is quick */ calm: boolean;
  title: string;
  under: string;
}
interface Pose {
  x: number;
  y: number;
  rot: number;
  scale: number;
}
interface Actor {
  scrap: Scrap;
  cut: Cut | null;
  is: 'coming' | 'floor' | 'flying' | 'glued' | 'leaving';
  /** where it lies on the floor, or its place on the page */ spot: number;
  slot: number;
  t: number;
  long: number;
  from: Pose;
  to: Pose;
  now: Pose & { z: number; pitch: number; roll: number };
  /** which way the wind takes it, and how it turns */ way: number;
  turns: number;
  phase: number;
  /** what is left of a blow: of landing, and of being the wrong one */ ripple: number;
  shake: number;
  stuck: number;
  soon: boolean;
  tick: boolean;
}
/** A piece on the floor, for the button that is over it */
export interface Hand {
  scrap: Scrap;
  /** its place, from 0 */ spot: number;
  x: number;
  y: number;
  w: number;
  h: number;
  rot: number;
}
/** What is known of the music at a moment */
export interface Moment {
  /** the piece that sounds; −1, none yet */ k: number;
  /** the quarter that sounds */ q: number;
  /** how much of the piece has gone by */ upto: number;
  /** how much of the work */ along: number;
  /** its place still waits for it */ open: boolean;
  /** a piece on the floor whose notes are painted as they sound: the example, or a hand to whoever needs it */ shown: Scrap | null;
  /** one that stirs: it is about to go */ stirs: Scrap | null;
}
const ease = (u: number) => u * u * (3 - 2 * u),
  clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  mix = (a: number, b: number, u: number) => a + (b - a) * u,
  RED = '#c22a17';
const canvas = (w: number, h: number, k: number) => {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.ceil(w * k));
  c.height = Math.max(1, Math.ceil(h * k));
  const x = c.getContext('2d')!;
  x.scale(k, k);
  return [c, x] as const;
};
/** A stroke of pencil: it trembles, and lets the paper through */
function pencil(c: CanvasRenderingContext2D, l: [number, number][], w: number, seed = 5) {
  const r = seeded(seed);
  c.lineCap = 'round';
  c.lineJoin = 'round';
  c.strokeStyle = RED;
  for (const [a, wide] of [
    [0.75, w],
    [0.35, w * 1.5],
  ]) {
    c.globalAlpha = a;
    c.lineWidth = wide;
    c.beginPath();
    l.forEach(([x, y], i) => {
      if (!i) return c.moveTo(x, y);
      const [px, py] = l[i - 1],
        n = Math.max(2, Math.hypot(x - px, y - py) / 7);
      for (let j = 1; j <= n; j++)
        c.lineTo(mix(px, x, j / n) + (r() - 0.5) * w * 0.42, mix(py, y, j / n) + (r() - 0.5) * w * 0.42);
    });
    c.stroke();
  }
}

/** How the screen is shared out. In pixels of the screen. */
export interface Plan {
  w: number;
  h: number;
  folder: Rect;
  /** inside of it: the strip with the title, and the lines of music that are seen */ head: Rect;
  view: Rect;
  /** a line for what is said */ says: Rect;
  ground: Rect;
}
export interface Edges {
  top: number;
  right: number;
  bottom: number;
  left: number;
}
/** What is the same whatever page it is: how wide it can be */
export function widthOf(w: number, h: number, e: Edges) {
  const pad = h > w ? 8 : 12;
  return Math.min(w - e.left - e.right - 2 * (pad + (w < 600 ? 5 : 16)), 1120);
}
/** The smallest that the staffs of the folder may be, from line to line: they only have to be recognised there. */
export const leastOf = (w: number, h: number) => clamp(Math.min(w, h) / 125, 3.4, 6.4);
export function planOf(page: Page, w: number, h: number, e: Edges): Plan {
  const tall = h > w,
    low = h < 460,
    pad = tall ? 8 : 12,
    wide = widthOf(w, h, e),
    f = wide / page.w,
    head = low ? 40 : 52,
    row = page.h / page.rows.length,
    // Something of the line below is seen, so that one knows that there is more
    most = h * (low ? 0.42 : tall ? 0.38 : 0.42) - head - pad * 2,
    n = Math.max(1, Math.min(page.rows.length, Math.floor(most / (row * f)))),
    seen = Math.min(page.h * f, row * f * (n === page.rows.length ? n : n + (low ? 0 : 0.12))),
    x = e.left + (w - e.left - e.right - wide) / 2,
    y = e.top + (low ? 6 : 10) + pad,
    folder = { x: x - pad, y: y - pad, w: wide + pad * 2, h: head + seen + pad * 2 },
    says = { x: e.left, y: folder.y + folder.h + (low ? 2 : 8), w: w - e.left - e.right, h: low ? 26 : 40 };
  return {
    w,
    h,
    folder,
    head: { x, y, w: wide, h: head },
    view: { x, y: y + head, w: wide, h: seen },
    says,
    ground: {
      x: e.left + 10,
      y: says.y + says.h,
      w: w - e.left - e.right - 20,
      h: h - e.bottom - 10 - says.y - says.h,
    },
  };
}
/** Where the pieces lie: in as many columns as make them largest */
export function spotsOf(
  g: Rect,
  many: number,
  w: number,
  h: number,
): { scale: number; cell: [number, number]; at: [number, number][] } {
  let best = { scale: 0, cols: 1 };
  for (let cols = 1; cols <= many; cols++) {
    const rows = Math.ceil(many / cols),
      scale = Math.min(((g.w / cols) * 0.95) / w, ((g.h / rows) * 0.92) / h);
    if (scale > best.scale * 1.04) best = { scale, cols };
  }
  const { cols, scale } = best,
    rows = Math.ceil(many / cols),
    cell: [number, number] = [g.w / cols, g.h / rows];
  return {
    scale,
    cell,
    at: Array.from({ length: many }, (_, i) => {
      const r = Math.floor(i / cols),
        n = Math.min(cols, many - r * cols);
      return [g.x + (g.w - n * cell[0]) / 2 + ((i % cols) + 0.5) * cell[0], g.y + (r + 0.5) * cell[1]];
    }),
  };
}

export class Room {
  plan!: Plan;
  /** pixels of the screen in a unit of the engraver, in the folder */ private f = 1;
  private k = 1;
  private page!: Page;
  private own!: Scissors;
  private other: Scissors | null = null;
  private scraps: Scrap[] = [];
  private actors: Actor[] = [];
  private strips: (Cut | null)[] = [];
  private head: Cut | null = null;
  private lines: HTMLCanvasElement | null = null;
  private frameOf: { at: number; of: HTMLCanvasElement } | null = null;
  private under: HTMLCanvasElement;
  private ticks: [HTMLCanvasElement, HTMLCanvasElement];
  private tapes: HTMLCanvasElement;
  private sun = canvas(SUN, SUN, 1);
  private sunned = -1;
  private spots: ReturnType<typeof spotsOf> = { scale: 1, cell: [1, 1], at: [] };
  private cam = 0;
  private bump = 0;
  private gusts = 0;
  private wall = 0;
  private hovered: Scrap | null = null;
  private cuts = new Map<Scrap, Promise<Cut>>();
  /** the pieces on the floor have changed */ changed: () => void = () => {};
  /** a piece touches the floor, or its place on the page */ lands: (glued: boolean) => void = () => {};
  /** for the automatic checks */ readonly dice = seeded(Date.now() % 1e6);

  constructor(
    readonly paint: Painter,
    readonly looks: Looks,
  ) {
    const [u, uc] = canvas(400, 10, 2);
    pencil(
      uc,
      Array.from({ length: 9 }, (_, i): [number, number] => [4 + i * 49, 5 + Math.sin(i * 1.7) * 1.1]),
      2.6,
    );
    this.under = u;
    this.ticks = [1, 2].map((n) => {
      const [c, x] = canvas(68, 40, 3);
      for (let i = 0; i < n; i++)
        pencil(
          x,
          [
            [5 + i * 24, 22],
            [14 + i * 24, 34],
            [36 + i * 24, 6],
          ],
          3.6,
          5 + i,
        );
      return c;
    }) as [HTMLCanvasElement, HTMLCanvasElement];
    const [t, tc] = canvas(24, 56, 3),
      r = seeded(3);
    tc.fillStyle = 'rgba(222,186,120,.74)';
    tc.beginPath();
    for (let i = 0; i <= 8; i++) tc.lineTo(1 + i * 2.75, 2 + (i % 2) * 1.7);
    for (let i = 8; i >= 0; i--) tc.lineTo(1 + i * 2.75, 54 - (i % 2) * 1.7);
    tc.fill();
    for (let i = 0; i < 7; i++) {
      tc.fillStyle = r() < 0.5 ? 'rgba(255,245,215,.22)' : 'rgba(150,105,45,.14)';
      tc.fillRect(2 + r() * 19, 3, 0.6 + r() * 1.6, 50);
    }
    this.tapes = t;
  }

  /** Everything in its place for a page and a screen. What was glued and what was on the floor stay so. */
  async lay(
    page: Page,
    scraps: Scrap[],
    plan: Plan,
    dpr: number,
    many: number,
    other: Page | null,
    placed: number[],
  ) {
    const onFloor = this.actors.filter((a) => a.is === 'floor' || a.is === 'coming');
    this.empty();
    Object.assign(this, { page, scraps, plan });
    this.f = plan.view.w / page.w;
    this.size(plan.w, plan.h, dpr);
    const w = page.parts.map((p) => p.w * this.f).sort((a, b) => a - b),
      h = page.parts.map((p) => p.h * this.f).sort((a, b) => a - b),
      at = (l: number[]) => l[Math.floor((l.length - 1) * 0.75)];
    this.spots = spotsOf(plan.ground, many, at(w), at(h));
    // Larger than this they are not read any better
    this.spots.scale = Math.min(this.spots.scale, 17 / (SPACE * this.f));
    const wide = Math.max(...w) * this.spots.scale * dpr,
      k = (this.spots.scale * dpr * Math.min(1, 2000 / wide)) as number;
    this.own = new Scissors(page, this.f, k);
    this.other = other && new Scissors(other, this.f, k, 1);
    this.lines = this.dashes();
    this.head = this.title(dpr);
    this.strips = page.rows.map(() => null);
    this.cam = 0;
    for (const i of placed) this.actors.push(this.actor(scraps[i], 'glued', 0, i));
    await this.near(0);
    for (const a of onFloor) await this.arrive(a.scrap, a.spot, true);
    this.changed();
  }
  /** `k`: how many pixels of the picture in one of the screen: fewer, if the device is slow */
  size(w: number, h: number, k: number) {
    this.k = k;
    this.paint.size(w, h, k);
    this.sunned = -1;
  }
  get detail() {
    return this.k;
  }
  private dashes() {
    const { page, f } = this,
      [c, x] = canvas(page.w * f, page.h * f, Math.min(2, 4000 / (page.h * f)));
    x.strokeStyle = 'rgba(226,238,236,.5)';
    x.lineWidth = 1.2;
    x.setLineDash([6, 5]);
    const m = 5;
    for (const p of page.parts) x.strokeRect(p.x * f + m, p.y * f + m, p.w * f - 2 * m, p.h * f - 2 * m);
    return c;
  }
  private title(dpr: number) {
    const { head } = this.plan,
      { title, under } = this.looks,
      f = this.f;
    return cut({ w: head.w, h: head.h, seeds: [0, 0, 100, 0], space: SPACE * f, seed: 900 }, dpr, (c) => {
      const font = getComputedStyle(document.documentElement).getPropertyValue('--display') || 'sans-serif',
        room = head.w - 2 * (head.h + 14);
      c.fillStyle = '#f00';
      c.textAlign = 'center';
      c.textBaseline = 'middle';
      let n = head.h * (under ? 0.44 : 0.5);
      do c.font = `700 ${n}px ${font}`;
      while (c.measureText(title).width > room && (n -= 1) > 11);
      c.fillText(title, head.w / 2, head.h * (under ? 0.36 : 0.5), room);
      if (!under) return;
      c.font = `500 ${Math.max(11, head.h * 0.25)}px 'Figtree Variable', sans-serif`;
      c.globalAlpha = 0.72;
      c.fillText(under, head.w / 2, head.h * 0.73, room);
    });
  }
  private actor(scrap: Scrap, is: Actor['is'], spot: number, slot: number): Actor {
    const p = { x: 0, y: 0, rot: 0, scale: 1 };
    return {
      scrap,
      cut: null,
      is,
      spot,
      slot,
      t: 0,
      long: 1,
      from: p,
      to: p,
      now: { ...p, z: 0, pitch: 0, roll: 0 },
      way: this.dice() < 0.5 ? -1 : 1,
      turns: 1 + Math.floor(this.dice() * 2),
      phase: this.dice() * 6,
      ripple: 0,
      shake: 0,
      stuck: 9,
      soon: false,
      tick: false,
    };
  }
  /** Cuts a piece, or has it ready for when it is needed */
  prepare(s: Scrap): Promise<Cut> {
    let p = this.cuts.get(s);
    if (!p) {
      const mine = this.scraps[s.i] === s;
      this.cuts.set(s, (p = (mine ? this.own : this.other!).piece(s.i)));
    }
    return p;
  }
  private place(i: number): Pose {
    const { f, page, plan } = this,
      p = page.parts[i];
    return {
      x: plan.view.x + (p.x + p.w / 2) * f,
      y: plan.view.y + (p.y + p.h / 2) * f - this.cam,
      rot: 0,
      scale: 1,
    };
  }
  private bed(c: Cut, spot: number): Pose {
    const { scale, cell, at } = this.spots,
      s = Math.min(scale, (cell[0] * 0.97) / c.w, (cell[1] * 0.97) / c.h),
      loose = (room: number) => (this.dice() - 0.5) * Math.max(0, room) * 0.7,
      turn = Math.min(0.06, (cell[1] - c.h * s) / (c.w * s) + 0.022);
    return {
      x: at[spot][0] + loose(cell[0] - c.w * s),
      y: at[spot][1] + loose(cell[1] - c.h * s),
      rot: (this.dice() - 0.5) * 2 * turn,
      scale: s,
    };
  }
  private free(): number {
    const used = new Set(this.actors.filter((a) => a.is === 'floor' || a.is === 'coming').map((a) => a.spot)),
      l = this.spots.at.map((_, i) => i).filter((i) => !used.has(i));
    return l[Math.floor(this.dice() * l.length)] ?? 0;
  }
  /** A piece comes in with the wind and settles on the floor. `still`: it was there already. */
  async arrive(s: Scrap, spot = -1, still = false, from?: Pose, wait = 0) {
    const a = this.actor(s, 'coming', spot < 0 ? this.free() : spot, -1);
    this.actors.push(a);
    a.t = -wait;
    const page = this.page;
    a.cut = await this.prepare(s);
    if (page !== this.page) return;
    a.to = this.bed(a.cut, a.spot);
    const side = a.way * (this.plan.w * 0.5 + a.cut.w);
    a.from = from ?? {
      x: this.plan.w / 2 + side,
      y: this.plan.ground.y + this.dice() * this.plan.ground.h * 0.6,
      rot: a.way * 0.8,
      scale: a.to.scale,
    };
    a.long = this.looks.calm ? 0.25 : from ? 1.5 + this.dice() * 0.5 : 1.15 + this.dice() * 0.35;
    if (still) {
      a.is = 'floor';
      Object.assign(a.now, a.to);
    }
    this.changed();
  }
  /** It flies to its place */
  glue(s: Scrap, slot: number, soon: boolean, tick = true) {
    const a = this.actors.find((x) => x.scrap === s && (x.is === 'floor' || x.is === 'coming'));
    if (!a) return;
    // Another one that sounds the same was meant for that place: each one goes on being what is written on it, and nobody can tell
    const real = this.scraps[slot];
    if (real !== s) {
      const b = this.actors.find((x) => x.scrap === real && (x.is === 'floor' || x.is === 'coming'));
      a.scrap = real;
      void this.prepare(real).then((c) => a.scrap === real && (a.cut = c));
      if (b) {
        b.scrap = s;
        void this.prepare(s).then((c) => b.scrap === s && (b.cut = c));
      }
    }
    Object.assign(a, {
      is: 'flying',
      slot,
      t: 0,
      long: this.looks.calm ? 0.2 : 0.62,
      from: { x: a.now.x, y: a.now.y, rot: a.now.rot, scale: a.now.scale },
      soon,
      tick,
      shake: 0,
    });
    this.actors.push(...this.actors.splice(this.actors.indexOf(a), 1));
    this.changed();
  }
  /** The wind takes it */
  leave(s: Scrap, wait = 0) {
    const a = this.actors.find((x) => x.scrap === s && x.is !== 'leaving' && x.is !== 'flying');
    if (!a) return;
    Object.assign(a, {
      is: 'leaving',
      t: -wait,
      long: this.looks.calm ? 0.35 : 1.5 + this.dice() * 0.5,
      from: { x: a.now.x, y: a.now.y, rot: a.now.rot, scale: a.now.scale },
    });
    this.actors.push(...this.actors.splice(this.actors.indexOf(a), 1));
    this.changed();
  }
  shake(s: Scrap) {
    const a = this.actors.find((x) => x.scrap === s && x.is === 'floor');
    if (a) a.shake = 1;
  }
  gust(v: number) {
    this.gusts = Math.max(this.gusts, v);
  }
  hover(s: Scrap | null) {
    this.hovered = s;
  }
  /** The whole page, before the wind comes */
  async whole() {
    const { page, plan, f } = this,
      seen = this.scraps.filter((s) => page.parts[s.i].y * f < plan.view.h);
    for (const s of seen)
      if (!this.actors.some((a) => a.slot === s.i)) this.actors.push(this.actor(s, 'glued', 0, s.i));
    await this.near(0);
  }
  /** The page is torn: some fall on the floor, `stay` are left where they were, and the others are gone */
  tear(fall: Scrap[], stay: Set<number>) {
    this.gust(1.3);
    const up = this.actors.filter((a) => a.is === 'glued' && !stay.has(a.slot));
    this.actors = this.actors.filter((a) => !up.includes(a));
    let n = 0;
    for (const a of up) {
      const at = this.place(a.slot),
        wait = this.looks.calm ? 0 : 0.1 + this.dice() * 0.5;
      Object.assign(a.now, at);
      if (fall.includes(a.scrap)) void this.arrive(a.scrap, n++, false, at, wait);
      else {
        this.actors.push(a);
        this.leave(a.scrap, wait);
      }
    }
    for (const s of fall)
      if (!up.some((a) => a.scrap === s)) void this.arrive(s, n++, false, undefined, 0.3 + this.dice() * 0.4);
  }
  get hands(): Hand[] {
    return this.actors
      .filter((a) => a.cut && (a.is === 'floor' || a.is === 'coming'))
      .sort((a, b) => a.spot - b.spot)
      .map((a) => ({
        scrap: a.scrap,
        spot: a.spot,
        x: a.to.x,
        y: a.to.y,
        w: a.cut!.w * a.to.scale,
        h: a.cut!.h * a.to.scale,
        rot: a.to.rot,
      }));
  }
  /** Whatever is going to be seen of the page around a line has its picture, and what is far away lets go of it */
  private async near(row: number) {
    const { page, plan, f } = this,
      n = Math.ceil(plan.view.h / ((page.h / page.rows.length) * f)) + 1,
      close = (r: number) => r >= row - 2 && r <= row + n;
    await Promise.all([
      ...this.actors
        .filter((a) => a.is === 'glued' && !a.cut && close(page.parts[a.slot].row))
        .map(async (a) => {
          a.cut = await this.prepare(a.scrap);
        }),
      ...page.rows.map(async (_, r) => {
        if (close(r) && !this.strips[r]) {
          const c = await this.own.strip(r);
          if (this.page === page) this.strips[r] = c;
        }
      }),
    ]);
    for (const a of this.actors)
      if (a.is === 'glued' && a.cut && page.parts[a.slot].row < row - 3) {
        this.paint.drop(a.cut);
        a.cut = null;
        this.cuts.delete(a.scrap);
      }
  }
  private row = 0;

  private step(a: Actor, dt: number, m: Moment) {
    const { calm } = this.looks,
      { now, from, to } = a;
    a.t += dt;
    a.ripple = Math.max(0, a.ripple - dt * 2.6);
    a.shake = Math.max(0, a.shake - dt * 2.2);
    a.stuck += dt;
    const u = clamp(a.t / a.long),
      e = ease(u);
    if (a.is === 'coming') {
      const hop = Math.sin(Math.PI * u) * (calm ? 0 : 1),
        left = 1 - e;
      now.x = mix(from.x, to.x, calm ? 1 : e) + Math.sin(u * 8 + a.phase) * 26 * hop;
      now.y = mix(from.y, to.y, calm ? 1 : e) - hop * 34;
      now.rot = mix(from.rot, to.rot, calm ? 1 : e) + Math.sin(u * 6 + a.phase) * 0.3 * hop;
      now.scale = mix(from.scale, to.scale, calm ? 1 : e);
      now.z = 150 * hop;
      now.pitch = calm ? 0 : left * left * a.way * a.turns * Math.PI * 2;
      now.roll = calm ? 0 : Math.sin(u * 7 + a.phase) * 0.35 * hop;
      if (u >= 1) {
        a.is = 'floor';
        a.ripple = calm ? 0 : 0.7;
        this.lands(false);
      }
    } else if (a.is === 'floor') {
      Object.assign(now, to);
      const slip = Math.sin(this.wall * 5 + a.phase) * this.gusts * (calm ? 0 : 1);
      now.x += slip * 2.5 + (a.shake ? Math.sin(a.shake * 22) * 9 * a.shake : 0);
      now.rot += slip * 0.008 + (a.shake && !calm ? Math.sin(a.shake * 22 + 1) * 0.02 * a.shake : 0);
      now.z = this.hovered === a.scrap ? 9 : 0;
      now.pitch = now.roll = 0;
    } else if (a.is === 'flying') {
      const p = this.place(a.slot),
        go = calm ? u : 1 - (1 - u) ** 2.2;
      now.x = mix(from.x, p.x, go);
      now.y = mix(from.y, p.y, go);
      now.rot = mix(from.rot, 0, go);
      now.scale = mix(from.scale, 1, go);
      // Thrown up, and it falls as things fall: all its weight comes down at the end
      now.z = calm ? 0 : 4 * u * (1 - u) * 170;
      now.pitch = calm ? 0 : -0.5 * Math.sin(Math.PI * u);
      now.roll = calm ? 0 : 0.35 * Math.sin(Math.PI * u) * Math.sign(p.x - from.x || 1);
      if (u >= 1) {
        a.is = 'glued';
        a.ripple = calm ? 0 : 1;
        a.stuck = 0;
        this.bump = calm ? 0 : 1;
        this.lands(true);
      }
    } else if (a.is === 'leaving') {
      const g = u * u * (1.6 - 0.6 * u);
      now.x =
        from.x +
        (calm ? 0 : a.way * g * (this.plan.w * 0.75 + (a.cut?.w ?? 0) * 2) + Math.sin(u * 9) * 24 * u);
      now.y = from.y - (calm ? 0 : g * this.plan.h * 0.42 - Math.sin(u * 7 + a.phase) * 30 * u);
      now.rot = from.rot + (calm ? 0 : a.way * u * 1.5);
      now.scale = from.scale;
      now.z = calm ? 0 : g * 420;
      now.pitch = calm ? 0 : ease(u) * a.turns * Math.PI * 2.4;
      now.roll = calm ? 0 : Math.sin(u * 8) * 0.6 * u;
      if (u >= 1) a.t = Infinity;
    } else if (a.is === 'glued') Object.assign(now, this.place(a.slot), { z: 0, pitch: 0, roll: 0 });
    void m;
  }
  private sheetOf(a: Actor, m: Moment): Sheet {
    const { calm } = this.looks,
      { now } = a,
      u = clamp(a.t / a.long),
      air = a.is === 'coming' || a.is === 'leaving' || a.is === 'flying',
      big = now.scale * (a.cut!.h / 60),
      hop = calm
        ? 0
        : a.is === 'flying'
          ? Math.sin(Math.PI * u)
          : a.is === 'glued' || a.is === 'floor'
            ? 0
            : 1 - (a.is === 'coming' ? ease(u) : 0),
      stir = m.stirs === a.scrap && a.is === 'floor' ? 1 : 0,
      breath = a.is === 'floor' && !calm ? 0.5 + 0.5 * Math.sin(this.wall * 1.1 + a.phase) : 0,
      here = a.is === 'glued' ? m.k === a.slot : m.shown === a.scrap,
      lit = here
        ? this.page.lit[a.slot >= 0 ? a.slot : a.scrap.i]?.findLast((n) => n.q <= m.q + 0.02 && m.q < n.end)
        : undefined;
    return {
      cut: a.cut!,
      ...now,
      wave: calm
        ? 0
        : (hop * (a.is === 'flying' ? 7 : 11) +
            a.ripple * 3.2 +
            breath * 0.5 +
            (a.is === 'floor' ? this.gusts * 4.5 : 0) +
            stir * 2.4) *
          big,
      phase: this.wall * (air ? 9 : a.ripple ? 16 : 1.2 + this.gusts * 9 + stir * 6) + a.phase,
      curl:
        a.is === 'glued'
          ? 0.8
          : (calm ? 4 : 4 + this.gusts * 13 + stir * (7 + 4 * Math.sin(this.wall * 7)) + hop * 7) * big,
      lit: lit?.box,
      alpha:
        calm && a.is === 'coming'
          ? u
          : calm && a.is === 'leaving'
            ? 1 - u
            : a.is === 'leaving'
              ? clamp((1 - u) * 5)
              : 1,
      glow:
        m.shown === a.scrap && a.is === 'floor'
          ? 0.55
          : stir * 0.25 * (calm ? 1 : 0.6 + 0.4 * Math.sin(this.wall * 7)),
    };
  }
  /** One picture. `dt` in seconds. */
  frame(m: Moment, dt: number) {
    const { plan, page, paint, looks, f } = this,
      { calm } = looks;
    this.wall += dt;
    this.gusts = Math.max(0, this.gusts - dt * 0.6);
    this.bump = Math.max(0, this.bump - dt * 5);
    // The page goes up as the music goes on: the line that sounds, with the one before over it
    const row = page.parts[clamp(m.k, 0, page.parts.length - 1)].row,
      full = page.h * f - plan.view.h,
      top = page.rows[row].y * f,
      want = clamp(
        plan.view.h < page.rows[row].h * f * 1.9 ? top : page.rows[Math.max(0, row - 1)].y * f,
        0,
        Math.max(0, full),
      );
    this.cam = calm || dt > 1 ? want : this.cam + (want - this.cam) * Math.min(1, dt * 3.2);
    if (row !== this.row) {
      this.row = row;
      void this.near(row);
    }
    for (const a of this.actors) this.step(a, dt, m);
    const gone = this.actors.filter((a) => a.t === Infinity);
    if (gone.length) {
      this.actors = this.actors.filter((a) => a.t !== Infinity);
      for (const a of gone)
        if (a.cut && !this.actors.some((b) => b.cut === a.cut)) {
          paint.drop(a.cut);
          this.cuts.delete(a.scrap);
        }
    }
    // The leaves outside do not need sixty pictures a second
    const beat = calm ? Math.round(m.along * 40) : Math.floor(this.wall * 30);
    if (beat !== this.sunned && !(paint.still && this.sunned !== -1)) {
      this.sunned = beat;
      shine(this.sun[1], plan.w, plan.h, calm ? 3 : this.wall, m.along, this.gusts, calm ? 0 : 1);
      paint.light(this.sun[0], looks.morning ? MORNING : EVENING);
    }
    paint.clip();
    paint.floor();
    const thump = Math.sin(this.bump * 9) * this.bump * 1.6,
      down = (r: Rect): Rect => ({ ...r, y: r.y + thump });
    paint.board(down(plan.folder));
    paint.clip({ x: plan.view.x - 4, y: plan.view.y - 6, w: plan.view.w + 8, h: plan.view.h + 10 });
    if (this.lines)
      paint.decal({
        of: this.lines,
        x: plan.view.x,
        y: plan.view.y - this.cam + thump,
        w: page.w * f,
        h: page.h * f,
      });
    const seen = (y: number, h: number) => y + h > plan.view.y - 20 && y < plan.view.y + plan.view.h + 20,
      laid: Sheet[] = [];
    page.rows.forEach((r, i) => {
      const c = this.strips[i],
        y = plan.view.y + r.y * f - this.cam;
      if (c && seen(y, c.h)) laid.push(this.flat(c, plan.view.x + c.w / 2, y + c.h / 2 + thump));
    });
    const glued = this.actors.filter(
      (a) => a.is === 'glued' && a.cut && seen(a.now.y - a.cut.h / 2, a.cut.h),
    );
    for (const a of glued) {
      const s = this.sheetOf(a, m);
      s.y += thump;
      laid.push(s);
    }
    paint.sheets(laid);
    for (const a of glued) this.tape(a, thump);
    if (m.open && m.k >= 0) this.waiting(m, thump);
    paint.clip();
    if (this.head)
      paint.sheets([
        this.flat(this.head, plan.head.x + plan.head.w / 2, plan.head.y + plan.head.h / 2 + thump),
      ]);
    paint.sheets(this.actors.filter((a) => a.cut && a.is !== 'glued').map((a) => this.sheetOf(a, m)));
    for (const a of glued)
      if (a.tick && a.stuck < 1.7) {
        const p = a.now,
          w = 62,
          h = 36;
        paint.decal({
          of: this.ticks[a.soon ? 1 : 0],
          x: Math.min(p.x + a.cut!.w / 2 - w * (a.soon ? 1.1 : 0.8), plan.w - w),
          y: p.y + a.cut!.h * 0.5 - h * 0.95,
          w,
          h,
          alpha: clamp((1.7 - a.stuck) * 3),
          upto: clamp((a.stuck - 0.12) * 4),
        });
      }
    paint.done?.();
  }
  private flat(c: Cut, x: number, y: number): Sheet {
    return {
      cut: c,
      x,
      y,
      z: 0,
      scale: 1,
      rot: 0,
      pitch: 0,
      roll: 0,
      wave: 0,
      phase: 0,
      curl: 0,
      alpha: 1,
      glow: 0,
    };
  }
  private tape(a: Actor, thump: number) {
    if (this.scraps[a.slot].given || !a.tick) return;
    const h = Math.min(30, a.cut!.h * 0.36),
      w = h * 0.43,
      alpha = clamp((a.stuck - 0.1) * 8),
      r = seeded(a.slot + 60),
      d: Omit<Decal, 'x' | 'y'> = { of: this.tapes, w, h, alpha };
    if (alpha <= 0) return;
    const x = a.now.x,
      y = a.now.y + thump,
      { w: W, h: H } = a.cut!;
    this.paint.decal({ ...d, x: x - W / 2 - w / 2, y: y - H * 0.38 + r() * 6, rot: (r() - 0.5) * 0.24 });
    this.paint.decal({
      ...d,
      x: x + W / 2 - w * 0.6,
      y: y + H * 0.38 - h - r() * 6,
      rot: (r() - 0.5) * 0.24,
    });
  }
  /** The place of the piece that sounds: two corners, and a line that grows until its time is over */
  private waiting(m: Moment, thump: number) {
    const p = this.place(m.k),
      part = this.page.parts[m.k],
      w = part.w * this.f,
      h = part.h * this.f;
    if (this.frameOf?.at !== m.k) {
      if (this.frameOf) this.paint.drop(this.frameOf.of);
      const [c, x] = canvas(w, h, 2),
        a = Math.min(20, h * 0.3),
        g = 6;
      pencil(
        x,
        [
          [g, h - g - a],
          [g, h - g],
          [g + a, h - g],
        ],
        2.6,
        m.k + 2,
      );
      pencil(
        x,
        [
          [w - g - a, g],
          [w - g, g],
          [w - g, g + a],
        ],
        2.6,
        m.k + 9,
      );
      this.frameOf = { at: m.k, of: c };
    }
    const at = { x: p.x - w / 2, y: p.y - h / 2 + thump };
    this.paint.decal({ of: this.frameOf!.of, ...at, w, h });
    this.paint.decal({ of: this.under, x: at.x + 6, y: at.y + h - 11, w: w - 12, h: 10, upto: m.upto });
  }
  /** Something is on its way: a picture is needed */
  get moving() {
    return this.actors.some((a) => a.is !== 'glued' && a.is !== 'floor');
  }
  private empty() {
    for (const c of [...this.actors.map((a) => a.cut), ...this.strips, this.head]) if (c) this.paint.drop(c);
    for (const c of [this.lines, this.frameOf?.of]) if (c) this.paint.drop(c);
    this.actors = [];
    this.strips = [];
    this.cuts.clear();
    this.frameOf = null;
  }
  end() {
    this.empty();
    this.paint.end();
  }
}
