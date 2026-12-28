import { Glide } from '../core/glide';
import { channels } from './looks';

export interface Stop {
  q: number;
  x: number;
  s: number;
}
export interface Row {
  t: number;
  b: number;
  r: number;
}
interface Path {
  g: Glide;
  from: number;
  in: number;
  out: number;
  to: number;
  y: number;
  h: number;
  x0: number;
}
const TAIL = 230,
  ease = (t: number) => {
    t = Math.min(1, Math.max(0, t));
    return t * t * (3 - 2 * t);
  };

/**
 * What reads along. Between notes it glides without jerks; at the end of a line it fades out
 * while another one is already coming in on the next, so the eye is led there instead of being surprised.
 */
export class Cursor {
  private el: [HTMLElement, HTMLElement];
  private tail: HTMLElement[];
  private paths: Path[] = [];
  private long = [0, 0];
  private row = [-1, -1];
  private last = NaN;
  constructor(private host: HTMLElement) {
    const one = () => {
      const e = document.createElement('div'),
        t = document.createElement('i');
      e.className = 'cur';
      e.style.opacity = '0';
      e.append(t);
      host.append(e);
      return e;
    };
    this.el = [one(), one()];
    this.tail = this.el.map((e) => e.firstElementChild as HTMLElement);
  }
  /** `beat`: how long before its first note the next line starts to light up, in quarters */
  layout(stops: Stop[], rows: Row[], end: number, beat: number) {
    this.paths = rows.map((r, s) => {
      const p = stops.filter((k) => k.s === s),
        i = stops.findIndex((k) => k.s === s),
        h = r.b - r.t,
        box = { y: r.t - h * 0.45, h: h * 1.9 };
      if (!p.length)
        return { g: new Glide([0], [0]), from: Infinity, in: Infinity, out: -1, to: -1, x0: 0, ...box };
      const prev = stops[i - 1],
        next = stops[i + p.length],
        q: number[] = [],
        x: number[] = [],
        to = next ? next.q : end,
        lead = prev ? Math.min(beat, (p[0].q - prev.q) * 0.8) : 0;
      if (lead) {
        q.push(p[0].q - lead);
        x.push(p[0].x - h * 0.9);
      }
      for (const k of p)
        if (!q.length || (k.q > q[q.length - 1] + 1e-6 && k.x > x[x.length - 1])) {
          q.push(k.q);
          x.push(k.x);
        }
      if (to > q[q.length - 1] && r.r > x[x.length - 1]) {
        q.push(to);
        x.push(r.r);
      }
      return {
        g: new Glide(q, x),
        from: q[0],
        in: p[0].q,
        out: Math.max(p[p.length - 1].q, to - (next ? Math.min(beat, (to - p[p.length - 1].q) * 0.8) : 0)),
        to,
        x0: x[0],
        ...box,
      };
    });
    this.last = NaN;
    this.row = [-1, -1];
    for (const e of this.el) {
      e.style.opacity = '0';
      e.style.transform = '';
    }
  }
  /** `speed`: quarters per second, 0 when nothing moves */
  draw(q: number, speed: number, dt: number) {
    if (!this.paths.length) return;
    const jump = !(q >= this.last - 1e-6 && q < this.last + 1.5);
    if (jump && !Number.isNaN(this.last) && speed) this.ghost();
    this.last = q;
    const last = this.paths.length - 1,
      on: number[] = this.paths
        .flatMap((p, i) => ((q >= p.from || i === 0) && (q < p.to || i === last) ? [i] : []))
        .slice(0, 2);
    for (let k = 0; k < 2; k++) {
      // even lines use one element and odd ones the other
      const i = on.find((n) => n % 2 === k) ?? -1,
        e = this.el[k];
      if (i < 0) {
        if (this.row[k] !== -1) {
          e.style.opacity = '0';
          this.row[k] = -1;
        }
        continue;
      }
      const p = this.paths[i],
        [x, v] = p.g.at(q),
        want = speed ? Math.min(TAIL, Math.max(0, v * speed * 1.7), Math.max(0, x - p.x0 + 24)) : 0;
      if (this.row[k] !== i) {
        this.row[k] = i;
        e.style.height = p.h.toFixed(1) + 'px';
        e.style.setProperty('--w', (p.h * 0.42).toFixed(1) + 'px');
        this.long[k] = 0;
      }
      this.long[k] += (want - this.long[k]) * (jump ? 1 : 1 - Math.exp(-dt * 5));
      e.style.opacity =
        (p.in > p.from ? ease((q - p.from) / (p.in - p.from)) : 1) *
          (i < last && p.to > p.out ? 1 - ease((q - p.out) / (p.to - p.out)) : 1) +
        '';
      e.style.transform = `translate(${x.toFixed(2)}px,${p.y.toFixed(1)}px)`;
      this.tail[k].style.transform = `scaleX(${Math.max(0.01, this.long[k] / TAIL).toFixed(3)})`;
    }
  }
  /** Going back to the start of a passage: the old one stays behind for a moment and goes out */
  private ghost() {
    for (const e of this.el) {
      const o = +e.style.opacity;
      if (o < 0.05) continue;
      const g = e.cloneNode(true) as HTMLElement;
      g.classList.add('ghost');
      this.host.append(g);
      g.animate([{ opacity: o }, { opacity: 0 }], { duration: 260, easing: 'ease-out' }).onfinish = () =>
        g.remove();
      e.animate([{ opacity: 0 }, {}], { duration: 200 });
    }
  }
}

export interface Mark {
  q: number;
  s: number;
  rest: boolean;
  /** left, right, top and bottom of its heads */ box: [number, number, number, number];
  /** from its sharp or flat to its dot */ sides: [number, number];
}
/** A rectangle around the note that sounds. It leaves just before the next one, so that it lands with the sound and not after it.
 * It is as tall as its line of music needs: if it followed each note, its edges would tremble in every fast passage. */
export class Frame {
  private el = document.createElement('div');
  private at = '';
  private size = '';
  private tall: [number, number][] = [];
  constructor(host: HTMLElement) {
    this.el.className = 'fr';
    host.append(this.el);
  }
  layout(marks: Mark[], rows: Row[]) {
    this.tall = rows.map((r, s) => {
      const h = r.b - r.t,
        l = marks.filter((m) => m.s === s);
      return [
        Math.min(r.t - h * 0.3, ...l.map((m) => m.box[2] - h * 0.24)),
        Math.max(r.b + h * 0.3, ...l.map((m) => m.box[3] + h * 0.24)),
      ];
    });
  }
  private place(m: Mark, r: Row): [number, number, number, number] {
    const [a, b] = m.box,
      w = Math.max((r.b - r.t) * 0.62, (b - a) * 1.9),
      [y, z] = this.tall[m.s],
      // Its edge never falls on what is written beside the note
      air = (r.b - r.t) * 0.14,
      left = Math.min((a + b - w) / 2, m.sides[0] - air),
      right = Math.max((a + b + w) / 2, m.sides[1] + air);
    return [left, y, right - left, z - y];
  }
  /** `next`: where it goes afterwards, if it goes anywhere. `speed`: quarters per second, 0 when nothing moves. `hue`: the colour of the note, if it has one */
  draw(now: Mark, next: Mark | null, rows: Row[], q: number, speed: number, hue = '') {
    const a = this.place(now, rows[now.s]),
      away = next && next.s === now.s && speed ? Math.min(0.07 * speed, (next.q - now.q) * 0.35) : 0,
      k = away ? Math.min(1, Math.max(0, 1 - (next!.q - q) / away)) : 0,
      b = k ? this.place(next!, rows[now.s]) : a;
    const [x, y, w, h] = a.map((v, i) => v + (b[i] - v) * k * k * (3 - 2 * k)),
      at = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`,
      size = `${w.toFixed(1)}/${h.toFixed(1)}/${now.rest}/${hue}`;
    if (at !== this.at) this.el.style.transform = this.at = at;
    if (size !== this.size) {
      this.size = size;
      const s = this.el.style;
      s.width = w.toFixed(1) + 'px';
      s.height = h.toFixed(1) + 'px';
      s.opacity = now.rest ? '.4' : '1';
      if (hue) {
        s.setProperty('--tone', hue);
        s.setProperty('--tone-rgb', channels(hue));
      } else {
        s.removeProperty('--tone');
        s.removeProperty('--tone-rgb');
      }
    }
  }
}

/** The whole bar that sounds, lit between its two lines. It tells where the music is and leaves the notes to the player. */
export class BarLight {
  private el = document.createElement('div');
  private at = '';
  constructor(host: HTMLElement) {
    this.el.className = 'br';
    host.append(this.el);
  }
  draw(r?: { x: number; y: number; w: number; h: number }) {
    const at = r?.w
      ? `translate(${r.x.toFixed(1)}px,${r.y.toFixed(1)}px)/${r.w.toFixed(1)}/${r.h.toFixed(1)}`
      : '';
    if (at === this.at) return;
    this.at = at;
    const s = this.el.style;
    s.opacity = r?.w ? '1' : '0';
    if (!r?.w) return;
    s.transform = at.split('/')[0];
    s.width = r.w.toFixed(1) + 'px';
    s.height = r.h.toFixed(1) + 'px';
  }
}
