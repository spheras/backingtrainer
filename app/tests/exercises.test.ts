import { afterEach, describe, expect, it, vi } from 'vitest';
import { drone } from '../src/audio/drone';
import { judge, type Expected } from '../src/audio/judge';
import { drill, everyDrill, isDrill, KINDS, read, write, type Kind } from '../src/core/drills';
import { ES } from '../src/core/es';
import { ES_PATH } from '../src/core/es-path';
import {
  ART_NAMES,
  drillCard,
  drillInfo,
  FAMILY_NAMES,
  fit,
  following,
  ground,
  KIND_NAMES,
  keyTime,
  levelOf,
  MODE_NAMES,
  nextStep,
  sleepy,
  SPAN_NAMES,
  words,
} from '../src/core/exercises';
import { speak } from '../src/core/i18n';
import { PATH, STAGES } from '../src/core/path';
import { newState } from '../src/core/practice';

vi.stubGlobal('document', { documentElement: {} });
afterEach(() => speak('es'));
const played = (id: string, x = {}) => ({ [id]: { ...newState('p', id), completed: 1, ...x } });

describe('the recipes', () => {
  it('are the id, and only what exists is read', () => {
    const ids = everyDrill().map(write);
    expect(new Set(ids).size).toBe(ids.length);
    expect(isDrill('bach-minuet')).toBe(false);
    for (const x of [
      'x.scale.H.major.1.legato',
      'x.scale.C.major.5.nothing',
      'x.toString.C.major.1.legato',
      'x.scale.C.major.1.legato.y',
      'x.scale.Gs.major.1.legato',
      'x.',
      'scale',
    ])
      expect(read(x)).toBeNull();
    expect(drillCard('x.nothing')).toBeNull();
  });
  /** What somebody practised under an id has to go on being that. If this fails, what is needed is a new name and not a new number here. */
  it('say the same music for ever', () => {
    const sum = {} as Record<Kind, string>;
    for (const kind of Object.keys(KINDS) as Kind[]) {
      let h = 2166136261;
      for (const r of everyDrill().filter(
        (r) => r.kind === kind && r.art === (kind === 'turns' ? 'all' : r.art),
      ))
        if (/^(C|Eb|Fs|A)$/.test(r.key))
          for (const c of write(r) +
            drill(r)
              .info.solo.map((n) => n.slice(0, 3))
              .join())
            h = Math.imul(h ^ c.charCodeAt(0), 16777619);
      sum[kind] = (h >>> 0).toString(36);
    }
    expect(sum).toMatchInlineSnapshot(`
      {
        "arpeggio": "6zw218",
        "broken": "1d64eck",
        "fives": "nw936f",
        "fours": "1nq27gv",
        "fourths": "ux50vq",
        "long": "5m3zx4",
        "octaves": "17q0vne",
        "scale": "1pi9l9r",
        "semitones": "awxbwk",
        "sixths": "iny363",
        "swell": "1y9eb3j",
        "thirds": "1e4xv85",
        "threes": "1cp3a7t",
        "turns": "nckgkl",
      }
    `);
  }, 30000);
});
describe('the path', () => {
  it('goes from the easiest to the hardest, with steps that exist', () => {
    expect(PATH.length).toBeGreaterThanOrEqual(80);
    expect(PATH.filter((s) => !read(s.id))).toEqual([]);
    expect(new Set(PATH.map((s) => s.id)).size).toBe(PATH.length);
    expect(STAGES.reduce((a, b) => a + b)).toBe(PATH.length);
    expect(PATH.filter((s, i) => drillCard(s.id)!.level !== levelOf(i)).map((s) => s.id)).toEqual([]);
  });
  it('is told in both languages, in a sentence', () => {
    for (const s of PATH) {
      expect(ES_PATH[s.title], s.title).toBeTruthy();
      expect(ES_PATH[s.purpose], s.purpose).toBeTruthy();
      expect(s.purpose).toMatch(/^[A-Z].{20,}[.?!]$/);
      expect(ES_PATH[s.purpose]).toMatch(/[.?!]$/);
    }
    expect(Object.keys(ES_PATH).filter((x) => !PATH.some((s) => s.title === x || s.purpose === x))).toEqual(
      [],
    );
  });
  it('goes on where one is', () => {
    expect(nextStep({}, 1)).toBe(PATH[0].id);
    expect(nextStep({}, 2)).toBe(PATH[STAGES[0]].id);
    expect(nextStep(played(PATH[0].id), 1)).toBe(PATH[1].id);
    expect(following(PATH[0].id, played(PATH[1].id))!.id).toBe(PATH[2].id);
    expect(following(PATH.at(-1)!.id, {})).toBeNull();
    const all = Object.assign({}, ...PATH.map((s) => played(s.id)));
    expect(nextStep(all, 3)).toBe(PATH[0].id);
  });
});
describe('the names', () => {
  it('are all in Spanish', () => {
    const labels = [FAMILY_NAMES, KIND_NAMES, MODE_NAMES, SPAN_NAMES, ART_NAMES].flatMap((x) =>
      Object.values(x),
    );
    expect(labels.filter((x) => !(x in ES))).toEqual([]);
    for (const r of everyDrill().filter((r) => r.key === 'D')) {
      speak('es');
      const es = words(r);
      speak('en');
      const en = words(r);
      expect(es.title, en.title).not.toBe(en.title);
      expect(es.about, en.about).not.toBe(en.about);
      expect(en.title + es.title).not.toMatch(/\{|undefined/);
    }
  });
  it('are what a teacher would say', () => {
    const name = (id: string) => words(read(id)!);
    expect(name('x.scale.Fs.harmonic.2.slur2')).toMatchObject({
      title: 'Escala de Fa♯ menor armónica',
      subtitle: 'Dos octavas · Ligado de dos en dos',
    });
    expect(name('x.arpeggio.C.dom7.1.legato').title).toBe('Séptima de dominante de Do mayor');
    expect(name('x.long.Bb.major.5.tongued').subtitle).toBe('Cinco notas');
    speak('en');
    expect(name('x.thirds.A.major.2.slur2')).toMatchObject({
      title: 'Thirds in A major',
      subtitle: 'Two octaves · Slurred in twos',
    });
    expect(drillInfo(PATH[0].id)).toMatchObject({ title: PATH[0].title, about: PATH[0].purpose, made: true });
  });
});
describe('the bench', () => {
  it('always gives something that can be played', () => {
    for (const kind of Object.keys(KINDS) as Kind[])
      for (const id of [
        'x.scale.Gs.harmonic.3.off',
        'x.scale.Cb.major.5.double',
        'x.turns.As.minor.2.all',
        'x.semitones.Db.chromatic.5.legato',
        'x.broken.F.major.1.two1',
      ]) {
        const r = fit({ ...read(id)!, kind });
        expect(read(write(r)), write(r)).toEqual(r);
      }
    expect(fit({ ...read('x.scale.Gs.minor.1.legato')!, mode: 'major' }).key).toBe('Ab');
    expect(fit({ ...read('x.scale.Cb.major.1.legato')!, mode: 'chromatic' }).key).toBe('B');
    expect(fit({ ...read('x.scale.A.minor.1.legato')!, kind: 'arpeggio' })).toMatchObject({
      mode: 'minor',
      key: 'A',
    });
  });
  it('knows which key has been left aside', () => {
    const cards = [{ id: 'piece', keyName: 'C major' }] as never,
      time = keyTime(
        {
          ...played('piece', { seconds: 600 }),
          ...played('x.thirds.G.major.1.legato', { seconds: 300 }),
          ...played('x.scale.D.chromatic.1.legato', { seconds: 90 }),
        },
        cards,
      );
    expect(time).toEqual({ 'C major': 600, 'G major': 300 });
    expect(sleepy(time, 'major', 1)).toBe('F');
    expect(sleepy(time, 'major', 1, 'F')).toBe('G');
    expect(['D', 'Bb']).toContain(sleepy({ ...time, 'F major': 900 }, 'major', 2));
    expect(sleepy({}, 'harmonic', 1)).toBe('A');
  });
});
describe('the drone', () => {
  const SR = 12000,
    d = drone(50, true, SR, 24, 22),
    power = (x: Float32Array, hz: number, from: number, n: number) => {
      let a = 0,
        b = 0;
      for (let i = 0; i < n; i++) {
        a += x[from + i] * Math.cos((2 * Math.PI * hz * i) / SR);
        b += x[from + i] * Math.sin((2 * Math.PI * hz * i) / SR);
      }
      return Math.hypot(a, b) / n;
    };
  it('is the tonic and its fifth, at 440', () => {
    const at = (m: number, x = d) => power(x, 440 * 2 ** ((m - 69) / 12), SR, SR * 2);
    expect(at(50)).toBeGreaterThan(20 * at(51));
    expect(at(57)).toBeGreaterThan(20 * at(56));
    expect(at(57, drone(50, false, SR, 5))).toBeLessThan(at(57) / 5);
    expect(ground('x.scale.D.major.1.legato')).toEqual({ tonic: 50, fifth: true });
    expect(ground('x.scale.Cb.major.1.legato')).toEqual({ tonic: 59, fifth: true });
    expect(ground('x.scale.C.whole.1.legato').fifth).toBe(false);
  });
  it('has no clicks: neither where it begins, nor where it repeats, nor at the end', () => {
    let jump = 0,
      most = 0;
    d.forEach((x, i) => {
      most = Math.max(most, Math.abs(x));
      if (i) jump = Math.max(jump, Math.abs(x - d[i - 1]));
    });
    const seam = Math.abs(d[SR * 10] - d[SR * 10 - 1]);
    expect(most).toBeLessThan(0.18);
    expect(seam).toBeLessThanOrEqual(jump);
    expect(Math.abs(d[0]) + Math.abs(d.at(-1)!)).toBeLessThan(1e-4);
  });
  it('coming out of the speaker, does not make the ear mistake what is right', () => {
    let wrong = 0,
      found = 0,
      ok = 0,
      all = 0;
    for (const id of [
      'x.scale.G.major.1.tongued',
      'x.arpeggio.F.major.2.tongued',
      'x.thirds.D.minor.1.tongued',
    ])
      for (const leak of [0.4, 1.2]) {
        const i = drill(read(id)!).info,
          { tonic, fifth } = ground(id),
          sec = (q: number) => i.map.t[0] + (q / i.end) * (i.map.t[1] - i.map.t[0]),
          far = 14,
          ref = drone(tonic, fifth, SR, far),
          mic = new Float32Array(far * SR),
          notes: Expected[] = i.solo
            .map(([q, d, midi]) => ({ t0: sec(q), t1: sec(q + d * 0.92), midi }))
            .filter((n) => n.t1 < far - 1);
        for (const n of notes) {
          const f = 440 * 2 ** ((n.midi - 69) / 12),
            a = Math.round((n.t0 + 0.2) * SR),
            b = Math.round((n.t1 + 0.2) * SR);
          for (let k = a; k < b; k++)
            [1, 0.7, 0.3, 0.1].forEach(
              (p, h) =>
                (mic[k] +=
                  0.1 *
                  p *
                  Math.min(1, (k - a) / 180, (b - k) / 240) *
                  Math.sin((2 * Math.PI * f * (h + 1) * k) / SR)),
            );
        }
        for (let k = 0; k < mic.length; k++) mic[k] += leak * (ref[k - 0.2 * SR] ?? 0);
        const r = judge(mic, ref, SR, notes);
        wrong += r.wrong + r.missing;
        found += +(Math.abs(r.delay - 0.2) < 0.01);
        ok += r.ok;
        all += notes.length;
      }
    expect(wrong).toBe(0);
    expect(found).toBe(6);
    expect(ok / all).toBeGreaterThan(0.8);
  }, 60000);
});
