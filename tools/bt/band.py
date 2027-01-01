"""An orchestra that plays what is written for it, note by note: slurs, dynamics, breaths. `bt.arrange` works out an accompaniment from the chords;
here somebody has written one, in `scores/orchestra` (bt/orchestra.py). How to write well for it: docs/design/orchestrations.md.

    s = Song("name", bpm=92, meter=(3, 4), bars=16)
    h = s.harmony("F | C7/E | Dm | Bb | F | Gm7 | C7 | F")          # one bar each; two in a bar: "F C7"; again: %
    s.play("oboe", "p < (c5:1.5 d5:.5 f5) | mf a5:2' r | > (g5 f5 d5) | p c5:3", at=0)
    s.add("violas", h.pad(50, 69), level=.4)
    s.beat("tambourine", "..x..x", at=0, bars=16, level=.4)

Notation: `c5:1.5` note and quarters, and without them the last ones; `r` silence; `[c4 e4]` a chord; `|` the bar adds up here; `( )` a slur;
`.` short, `>` accented, `_` held, `~` tied, `'` a breath after it, `!` a rolled chord; `pp p mp mf f ff` and the hairpins `<` `>` between them.
`python -m bt.band keys FILE.sfz`: its keys. `python -m bt.band measure [name]` listens to an instrument again."""

import hashlib
import json
import math
import random
import re
import subprocess
import sys
import tempfile
import zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from scipy.ndimage import maximum_filter1d, median_filter, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

from .players import DRUMS, RUNS, SOUNDS, Sound, home

SR = 44100
STEP = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
NAMES = "C Db D Eb E F Gb G Ab A Bb B".split()
SHORT = 0.24  # seconds under which a bow or a breath takes its short sound
MISSING = 20  # dB under the same note elsewhere: it was asked for, and nobody hears it


# ── What is written ──────────────────────────────────────────────────────────
def midi_of(name):
    m = re.fullmatch(r"([a-g])([#b]*)(-?\d)", name.lower())
    if not m:
        raise ValueError(f"not a note: {name!r} (c4 is the middle C; f#4, bb3)")
    return 12 * (int(m[3]) + 1) + STEP[m[1]] + m[2].count("#") - m[2].count("b")


def name_of(n):
    return f"{NAMES[n % 12]}{n // 12 - 1}"


def quarters(x):
    return float(Fraction(x)) if "/" in x else float(x)


DYNAMICS = {"ppp": 0.15, "pp": 0.24, "p": 0.36, "mp": 0.48, "mf": 0.6, "f": 0.78, "ff": 0.92, "fff": 1.0}
TOKEN = re.compile(
    r"\||(?P<dyn>[pmf]{1,3}|[<>])(?=\s|$)|(?P<open>\(*)(?:\[(?P<chord>[^\]]+)\]|(?P<note>[A-Ga-gr][#b]*-?\d?))(?P<marks>[.>_~!']*)(?::(?P<d>\d*\.?\d+(?:/\d+)?))?(?P<more>[.>_~!']*)(?P<close>\)*)(?P<last>[.>_~!']*)(?=[\s|]|$)"
)


def read(text, bar, start=0.0, level=0.6):
    """Notation -> [[quarter, quarters, midi, marks, strength when it begins, and when it ends]], and how long it is. It fails if a bar does not add up."""
    out, q, d, ties, at, inside = [], start, 1.0, {}, 0, 0
    count, text, loud, pins = 0, text.strip(), [(start, level)], []
    while at < len(text):
        if text[at].isspace():
            at += 1
            continue
        m = TOKEN.match(text, at)
        if not m:
            raise ValueError(f"cannot read {text[at : at + 16]!r}")
        at = m.end()
        if m[0] == "|":
            count += 1
            if abs(q / bar - round(q / bar)) > 1e-3:
                raise ValueError(
                    f"bar {count} of this line does not add up: it is at quarter {q:g}, and a bar has {bar:g}. …{text[max(0, at - 50) : at]}"
                )
            q = round(q / bar) * bar
            continue
        if m["dyn"]:
            if m["dyn"] in "<>":
                pins.append((q, m["dyn"]))
            else:
                loud.append((q, DYNAMICS[m["dyn"]]))
            continue
        d = quarters(m["d"]) if m["d"] else d
        inside += len(m["open"])
        if m["note"] != "r":
            # Inside a slur, only its first note is attacked: s, it comes from the one before; t, it goes on to the next one
            marks = (
                m["marks"]
                + m["more"]
                + m["last"]
                + ("s" if inside and not m["open"] else "")
                + ("t" if inside > len(m["close"]) else "")
            )
            for n in [midi_of(x) for x in (m["chord"].split() if m["chord"] else [m["note"]])]:
                old = ties.pop(n, None)
                if old:
                    old[1] += d
                    old[3] = old[3].replace("t", "") + ("t" if "t" in marks else "")
                else:
                    old = [q, d, n, marks.replace("~", "")]
                    out.append(old)
                if "~" in marks:
                    ties[n] = old
        inside -= len(m["close"])
        if inside < 0:
            raise ValueError("a slur ends that had not begun")
        q += d
    if inside or ties:
        raise ValueError("a slur or a tie is left open")
    # From one dynamic to the next one: at once, or little by little under a hairpin
    X, Y = [], []
    for k, (a, v) in enumerate(loud):
        if X:
            pin = next((x for x, _ in pins if loud[k - 1][0] <= x < a), None)
            X += [pin if pin is not None else a - 1e-3]
            Y += [Y[-1]]
        X.append(a)
        Y.append(v)
    for x, way in pins:  # a hairpin that goes nowhere: a third more, or less
        if x >= loud[-1][0]:
            X += [x, q]
            Y += [Y[-1], Y[-1] * (1.35 if way == "<" else 0.65)]
    for n in out:
        n += [float(np.interp(n[0], X, Y)), float(np.interp(n[0] + n[1], X, Y))]
    return out, q - start


KINDS = {
    "": (0, 4, 7), "m": (0, 3, 7), "5": (0, 7), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10),
    "mmaj7": (0, 3, 7, 11), "dim": (0, 3, 6), "dim7": (0, 3, 6, 9), "m7b5": (0, 3, 6, 10), "aug": (0, 4, 8), "sus2": (0, 2, 7), "sus4": (0, 5, 7),
    "7sus4": (0, 5, 7, 10), "add9": (0, 2, 4, 7), "madd9": (0, 2, 3, 7), "9": (0, 2, 4, 7, 10), "m9": (0, 2, 3, 7, 10), "maj9": (0, 2, 4, 7, 11),
    "7b9": (0, 1, 4, 7, 10), "69": (0, 2, 4, 7, 9), "maj7#11": (0, 4, 6, 7, 11),
}  # fmt: skip


def legato(text):
    """The slurs that are written -> one from silence to silence, that lets go only at a breath, and where a note comes again: a section changes its bow
    without anybody hearing it, and with a slur for each beat, as music is printed, what is recorded is heard in slices"""
    words = re.sub(
        r"\[[^\]]*\]", lambda m: m[0].replace(" ", "\0"), text.replace("(", "").replace(")", "")
    ).split()
    notes = [i for i, w in enumerate(words) if re.match(r"[a-gr]\d?[#b\d]*|\[", w) and w not in DYNAMICS]

    def pitch(i):
        return re.match(r"r|\[[^\]]*\]|[a-g][#b]*\d", words[i])[0]

    inside = False
    for i, after in zip(notes, [*notes[1:], None]):
        on = (
            pitch(i) != "r"
            and after is not None
            and pitch(after) not in ("r", pitch(i))
            and not set("'.") & set(re.sub(r":[\d./]+", "", words[i]))
        )
        if on and not inside:
            words[i] = "(" + words[i]
        elif inside and not on:
            words[i] += ")"
        inside = on
    return " ".join(words).replace("\0", " ")


class Harmony:
    """Chords, and what an accompaniment does with them. Every pattern -> notes for `Song.add`."""

    def __init__(s, text, bar, start):
        s.bar, s.spans, q = bar, [], start
        for b in [x for x in text.replace("\n", " ").split("|") if x.strip()]:
            l = b.split()
            for c in l:
                d = bar / len(l)
                if c == "%":
                    s.spans.append((q, d, *s.spans[-1][2:]))
                elif c.upper() != "NC":
                    m = re.fullmatch(r"([A-G])([#b]?)([^/]*)(?:/([A-G])([#b]?))?", c)
                    if not m or m[3] not in KINDS:
                        raise ValueError(f"unknown chord {c!r}; kinds: {' '.join(KINDS)}")
                    pc = lambda a, b: (STEP[a.lower()] + (b == "#") - (b == "b")) % 12  # noqa: E731
                    root = pc(m[1], m[2])
                    s.spans.append(
                        (q, d, tuple((root + k) % 12 for k in KINDS[m[3]]), pc(m[4], m[5]) if m[4] else root)
                    )
                q += d
        s.end = q

    def _voices(s, lo, hi, n):
        """Each chord from the one before, moving as little as possible: that is what makes it sound written, and not typed"""
        prev, out = None, []
        for q, d, pcs, bass in s.spans:
            # Of a chord with many notes, the fifth is the one that nobody misses, and then the bass
            want = list(pcs)
            root_fifth = [(pcs[0] + 7) % 12, bass]
            while len(want) > n:
                want.remove(next((x for x in root_fifth if x in want), want[-1]))
            best = None
            for low in range(lo, lo + 24):
                if low % 12 not in want:
                    continue
                v = [low]
                left = [x for x in want if x != low % 12]
                while len(v) < n:
                    x = next((y for y in range(v[-1] + 3, hi + 1) if y % 12 in (left or want)), None)
                    if x is None:
                        break
                    v.append(x)
                    left = [y for y in left if y != x % 12]
                if len(v) < min(n, len(want)) or left:
                    continue
                cost = (
                    sum(min(abs(a - b) for b in prev) for a in v)
                    if prev
                    else abs(sum(v) / len(v) - (lo + hi) / 2)
                )
                if best is None or cost < best[0]:
                    best = (cost, v)
            if best is None:
                raise ValueError(f"{n} voices do not fit between {name_of(lo)} and {name_of(hi)}")
            prev = best[1]
            out.append((q, d, prev))
        return out

    def pad(s, lo=53, hi=74, voices=3):
        """Held chords. A voice that keeps its note does not strike it again."""
        out, last = [], {}
        for q, d, v in s._voices(lo, hi, voices):
            now = {}
            for n in v:
                x = last.get(n)
                if x and abs(x[0] + x[1] - q) < 1e-6:
                    x[1] += d
                else:
                    x = [q, d, n, ""]
                    out.append(x)
                now[n] = x
            last = now
        return out

    def voices(s, lo, hi, voices=3):
        """The same chords, one line for each voice, the lowest first: one for the cellos, one for the violas… Always as many voices."""
        all_ = s._voices(lo, hi, voices)
        out = [[] for _ in range(voices)]
        for q, d, v in all_:
            for k, n in enumerate(v[:voices]):
                l = out[k]
                if l and l[-1][2] == n and abs(l[-1][0] + l[-1][1] - q) < 1e-6:
                    l[-1][1] += d
                else:
                    l.append([q, d, n, ""])
        return out

    def bass(s, lo=36, rhythm="x", fifth=False):
        """The lowest note. `rhythm`: a bar in equal steps, x struck, - held, . silent, o its fifth (or its octave with fifth=False)"""
        out = []
        for q, d, pcs, b in s.spans:
            n = lo + (b - lo) % 12
            other = n + 7 if fifth and (b + 7) % 12 in pcs else n + 12
            for a, e, k in steps(rhythm, q, d, s.bar):
                out.append([a, e, other if k == "o" else n, ""])
        return out

    def arpeggio(s, lo=48, hi=84, shape="0 1 2 3 2 1", step=0.5):
        """Broken chord: `shape` counts the notes of the chord from `lo` upwards"""
        idx, out = [int(x) for x in shape.split()], []
        for q, d, pcs, b in s.spans:
            up = [n for n in range(lo, hi + 1) if n % 12 in pcs]
            first = next((n for n in range(lo, lo + 12) if n % 12 == b), up[0])
            up = [first] + [n for n in up if n > first]
            for k in range(round(d / step)):
                out.append([q + k * step, step, up[min(idx[k % len(idx)], len(up) - 1)], ""])
        return out

    def strum(s, lo=55, hi=74, voices=3, rhythm=".x", roll=False):
        """Chords in a rhythm: off-beats, a waltz (`.xx`), a guitar"""
        out = []
        for q, d, v in s._voices(lo, hi, voices):
            for a, e, _ in steps(rhythm, q, d, s.bar):
                out += [[a, e, n, "!" if roll else ""] for n in v]
        return out


def steps(rhythm, q, d, bar):
    """x..x -> where and how long, inside a chord that begins at q"""
    r = rhythm.replace(" ", "")
    w = bar / len(r)
    k = 0
    while k * bar + 0 < d + bar:
        for i, c in enumerate(r):
            a = (math.floor(q / bar + 1e-6) + k) * bar + i * w
            if c in "xoX" and q - 1e-6 <= a < q + d - 1e-6:
                j = i + 1
                while j < len(r) and r[j] == "-":
                    j += 1
                yield a, min((j - i) * w, q + d - a), c
        k += 1


# ── The clock and the hands ──────────────────────────────────────────────────
class Song:
    def __init__(
        s,
        id,
        bpm,
        meter=(4, 4),
        bars=16,
        loop=True,
        intro=0,
        swing=0.0,
        rubato=0.0,
        ritard=0.0,
        hall=1.7,
        loudness=-18.0,
        seed=None,
        clock=None,
    ):
        """intro: bars at the beginning that are not repeated. swing: 0 straight, 1 a triplet.
        rubato: 0 a machine, 0.5 somebody who sings: each phrase of four bars gives way at its end. ritard: bars that slow down at the end, only without loop.
        hall: seconds it rings. loudness: LUFS of the whole; the same for all the themes of a game, and less for those that go under a conversation."""
        s.id, s.bpm, s.bar, s.bars = id, bpm, meter[0] * 4 / meter[1], bars
        s.beat_, s.loop, s.intro, s.swing = (
            (1.5 if meter[1] == 8 and meter[0] % 3 == 0 else 4 / meter[1]),
            loop,
            intro,
            swing,
        )
        s.ritard, s.rubato, s.hall, s.loudness = (0 if loop else ritard), rubato, hall, loudness
        s.end, s.rnd = bars * s.bar, random.Random(seed if seed is not None else zlib.crc32(id.encode()))
        s.parts, s.trim, s.curve, s.pedals = defaultdict(list), {}, [(0, 1.0)], []
        s.tempo, s.clock = [], clock

    # What is asked for
    def harmony(s, text, at=0):
        return Harmony(text, s.bar, at * s.bar)

    def play(s, inst, text, at=0, level=0.6, stem="all", shift=0):
        """A line of notation from bar `at` (the first is 0; 7.5, in the middle of the eighth). shift: semitones, to double a tune somewhere else (12, an octave up)"""
        notes = [[q, d, m + shift, *more] for q, d, m, *more in read(text, s.bar, at * s.bar, level)[0]]
        s.add(inst, notes, level, stem)
        return notes

    def add(s, inst, notes, level=0.6, stem="all"):
        """Notes: [[quarter from the beginning, quarters, midi, marks]], or with two more, how strong they begin and end. level: 0.2 whispered, 0.45 soft, 0.6 normal, 0.8 strong, 1 all they have"""
        if inst not in SOUNDS:
            raise ValueError(f"{inst!r} is not here. There are: {' '.join(SOUNDS)}")
        for n in notes:
            q, d, m = n[:3]
            if q < -1e-6 or q >= s.end - 1e-6:
                raise ValueError(f"{inst}: a note at bar {q / s.bar + 1:g}, and there are {s.bars}")
            s.parts[inst, stem].append(
                (
                    float(q),
                    float(min(d, s.end - q) if s.loop else d),
                    int(m),
                    n[3] if len(n) > 3 else "",
                    *(n[4:6] if len(n) > 5 else (level, level)),
                )
            )

    def beat(s, drum, pattern, at=0, bars=1, level=0.5, stem="all"):
        """A bar in equal steps: X strong, x normal, o soft, . nothing; several bars with |"""
        if drum not in DRUMS:
            raise ValueError(f"{drum!r} is not here. There are: {' '.join(DRUMS)}")
        l = [re.sub(r"\s", "", b) for b in pattern.split("|") if b.strip()]
        for k in range(bars):
            r = l[k % len(l)]
            for i, c in enumerate(r):
                if c in "Xxo":
                    q = (at + k + i / len(r)) * s.bar
                    s.parts["*" + drum, stem].append(
                        (
                            q,
                            s.bar / len(r),
                            DRUMS[drum][1],
                            "",
                            *[level * {"X": 1.25, "x": 1, "o": 0.6}[c]] * 2,
                        )
                    )

    def dynamics(s, points):
        """[(bar, share)]: the whole grows and falls in a straight line between them. In a loop, the last one has to be the first."""
        s.curve = [(b * s.bar, g) for b, g in sorted(points)]

    def pedal(s, harmony):
        """The pedal of the piano, changed with each chord"""
        s.pedals += harmony.spans

    def speed(s, points):
        """[(bar, share of the tempo)], for a cue that hurries or breathes"""
        s.tempo = [(b * s.bar, g) for b, g in sorted(points)]

    # When, how strong
    def _clock(s):
        if s.clock:  # somebody else beats the time
            return s.clock
        g = np.arange(0, s.end + 0.05, 0.05)
        v = np.full(len(g), float(s.bpm))
        if s.tempo:
            v *= np.interp(g, *zip(*s.tempo))
        if s.rubato:
            ph = g / s.bar % 4
            v *= 1 + s.rubato * (0.03 * np.sin(np.pi * ph / 4) - 0.13 * np.clip(ph - 3, 0, 1) ** 2)
        if s.ritard:
            tail = (s.end - g) / s.bar
            v *= np.where(tail < s.ritard, 1 - 0.38 * np.clip(1 - tail / s.ritard, 0, 1) ** 1.3, 1)
        t = np.concatenate([[0], np.cumsum(0.05 * 60 / v[:-1])])
        last = 60 / v[-1]

        def sec(q):
            f = q % 1
            if s.swing and abs(f - round(f * 4) / 4) < 1e-6:  # the second quaver waits
                q += s.swing * (f / 3 if f <= 0.5 else (1 - f) / 3)
            return float(np.interp(q, g, t)) + max(0.0, q - g[-1]) * last

        return sec

    def _loud(s, q):
        """The big curve, and in it phrases of four bars that open and close, and beats that weigh"""
        phrase = (q / s.bar % 4) / 4
        weight = 0.05 if q % s.bar < 0.01 else 0.02 if q % s.beat_ < 0.01 else 0
        return float(np.interp(q, *zip(*s.curve))) * (0.95 + 0.07 * math.sin(math.pi * phrase) + weight)

    def _hands(s, inst, notes, sec, about, held, slow=False):
        """What is written -> [on, off, midi, velocity] in seconds, as somebody would play it"""
        rnd, ev = s.rnd, []
        at = defaultdict(list)
        for n in sorted(notes):
            at[n[0]].append(n)
        qs = sorted(at)
        tops = np.array([max(n[2] for n in at[q]) for q in qs], float)
        where = np.array(qs)
        for i, q in enumerate(qs):
            near = np.abs(where - q) <= 4
            ends = max(n[0] + n[1] for n in at[q])
            after = qs[i + 1] - ends if i + 1 < len(qs) else 1
            # A line opens as it climbs, and a phrase ends softer than it began
            form = 1 + 0.012 * float(np.clip(tops[i] - tops[near].mean(), -8, 8))
            form *= 0.92 if after >= 0.5 and len(qs) > 1 else 1
            chord = sorted(at[q], key=lambda n: n[2])
            for k, (q0, d, m, marks, l0, l1) in enumerate(chord):
                v = l0 * s._loud(q0) * form * (1.18 if ">" in marks else 1.07 if "_" in marks else 1)
                slur, on = held and "s" in marks, held and "t" in marks
                brief = slow and held and sec(q0 + d) - sec(q0) < 0.8  # over before the section has opened
                v *= 0.95 if "s" in marks else 1  # inside a slur, the first one is the one that is said
                if len(chord) > 1 and not held:
                    v *= 1.05 if k == len(chord) - 1 else 0.94 if k else 1  # the top is the one that sings
                a = sec(q0) + rnd.gauss(0, 0.005) + (k * min(0.05, 0.25 / len(chord)) if "!" in marks else 0)
                b = sec(q0 + d)
                if "." in marks:
                    b = a + max(0.08, (b - a) * 0.5)
                elif "'" in marks:
                    b -= min(0.22, (b - a) * 0.3)  # a breath, that comes out of the note
                elif on:  # until the next one speaks, whatever it was early itself: the first of a phrase begins long before, and left a hole
                    b += 0.07
                elif held:
                    b -= 0.02 if d < 1 or after >= 0.05 else -0.02
                elif "t" in marks or "_" in marks:
                    b += 0.04
                elif inst.endswith("_quick"):
                    b += 0.05  # each note is still there when the next one speaks: otherwise the run is heard in slices
                else:
                    b -= 0.01
                slur = slur or brief
                way = "late slurred" if slur and about.get("late slurred") else "late"
                late = about[way].get(m) or about[way][min(about[way], key=lambda x: abs(x - m))]
                # While it is held, it follows what is written: how much stronger it is at a third, at two thirds and at its end
                grow = [
                    (l0 + (l1 - l0) * u) * s._loud(q0 + d * u) / max(1e-6, l0 * s._loud(q0))
                    for u in (0.35, 0.7, 1)
                ]
                ev.append(
                    Struck(
                        [
                            a - late,
                            max(a - late + 0.07, b - (0 if on else late)),
                            m,
                            int(np.clip(12 + v * 108 + rnd.gauss(0, 2.5), 8, 124)),
                        ],
                        slur,
                        on,
                        grow,
                    )
                )
        return apart(ev)

    # The recording
    def render(s, folder, stems=True, wav=False):
        """Writes the music and says how it came out. -> the report"""
        root, folder = home(), Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        sec, warn = s._clock(), []
        if s.loop and abs(s.curve[-1][1] - s.curve[0][1]) > 0.05 and not s.intro:
            warn.append("dynamics: the loop ends with another strength than it begins")
        todo = []  # (stem, sound id, Sound, notes)
        for (inst, stem), notes in s.parts.items():
            if inst[0] == "*":
                f, _, db, pan, wet = DRUMS[inst[1:]]
                todo.append((stem, inst, Sound(f, db, pan, wet, False, 0, 127, ring=4), notes))
                continue
            S = SOUNDS[inst]
            far = sorted({n[2] for n in notes if not S.lo <= n[2] <= S.hi})
            if far:
                warn.append(
                    f"{inst}: {' '.join(map(name_of, far))} out of where it sounds well ({name_of(S.lo)}–{name_of(S.hi)})"
                )
            long, brief, run = [], [], []
            for n in notes:
                tied = "s" in n[3] or "t" in n[3]
                fast = sec(n[0] + n[1]) - sec(n[0]) < SHORT
                if tied and fast and "." not in n[3] and inst in RUNS:
                    run.append(n)
                else:
                    (brief if S.short and ("." in n[3] or not tied and fast) else long).append(n)
            for _ in range(
                2 if run else 0
            ):  # and the ones around them, if they are not long: it is one line, and it does not change its voice halfway
                ends = {round(n[0] + n[1], 4) for n in run}
                begins = {round(n[0], 4) for n in run}
                for n in [*long]:
                    near = round(n[0], 4) in ends or round(n[0] + n[1], 4) in begins
                    if near and sec(n[0] + n[1]) - sec(n[0]) < 0.5:
                        long.remove(n)
                        run.append(n)
            if long:
                todo.append((stem, inst, S, long))
            if brief:
                todo.append((stem, S.short, SOUNDS[S.short], brief))
            for k, g in RUNS[inst].items() if run else ():
                there = [(*n[:4], n[4] * g, n[5] * g) for n in run if n[2] <= SOUNDS[k].hi]
                if there:
                    todo.append((stem, k, SOUNDS[k], there))
        if not todo:
            raise ValueError("nobody plays")
        keys = sorted({t[1] for t in todo})
        about = dict(zip(keys, ThreadPoolExecutor(3).map(lambda k: known(root, k), keys)))
        for _, k, _, notes in todo:
            here = {name_of(n[2]) for n in notes}
            for what in ("silent", "out of tune"):
                bad = here & set(about[k][what])
                if bad and k[0] != "*":
                    warn.append(
                        f"{k}: {' '.join(sorted(bad))} {'are' if len(bad) > 1 else 'is'} {what} in these samples: use another note"
                    )
        L0, L1 = sec(s.intro * s.bar), sec(s.end)
        lead = 0.0 if s.loop and not s.intro else 0.12
        room = 9.0
        ir = hall(s.hall)
        jobs = []
        for stem, k, S, notes in todo:
            ev = s._hands(k, notes, sec, about[k], S.held, skip(S) > 0.2)
            jobs.append((stem, k, S, ev))

        def one(job):
            stem, k, S, ev = job
            last = max(b for _, b, *_ in ev)
            if not s.loop and last > L1 - 0.2:  # what closes a piece is not cut with the bar
                for e in ev:
                    e[1] += (S.ring or 1.6) if e[1] > L1 - 0.2 else 0
            cc = []
            if k.startswith("piano") and s.pedals:
                for q, *_ in s.pedals:
                    cc += [(sec(q) - 0.03, 64, 0), (sec(q) + 0.06, 64, 112)]
                cc.append((L1 if s.loop else L1 + 3.5, 64, 0))
            # Two takes, before the loop and of the loop: what rings over the join has to be known apart
            cut = L0 - 0.02 if s.intro else -1
            out = []
            for group in ([e for e in ev if e[0] < cut - 0.05], [e for e in ev if e[0] >= cut - 0.05]):
                x = play(root, S, group, cc, about[k]["bend"], room) if group else np.zeros((1, 2), "f4")
                gone = missing(x, group) if S.held and group else []
                pop = pops(x, group) if group and k[0] != "*" else []  # a drum does begin at once
                # an instrument alone: in the mix, the others hide it
                leap = leaps(x, [e[0] + PRE for e in group]) if group and k[0] != "*" else []
                out.append((x, gone, slices(x, group) if skip(S) > 0.2 and group else (), pop, leap))
            return stem, k, S, out

        with ThreadPoolExecutor(4) as ex:
            takes = list(ex.map(one, jobs))
        n0, n1 = round((L0 + PRE) * SR), round((L1 + PRE) * SR)
        N = n1 + int(room * SR)
        sums, table = {}, {}
        for stem, k, S, out in takes:
            g = 10 ** ((S.db + s.trim.get(k.lstrip("*"), 0) - about[k]["db"]) / 20)
            pan = (
                np.array([math.cos((S.pan + 1) * math.pi / 4), math.sin((S.pan + 1) * math.pi / 4)], "f4")
                * 1.414
            )
            for i, (x, gone, cuts, pop, leap) in enumerate(out):
                if pop:
                    warn.append(f"{k}: {len(pop)} notes begin with a pop, as at {pop[0] - PRE:.1f} s")
                if leap:
                    warn.append(
                        f"{k}: leaps {len(leap)} times with a pop where no note begins, as at {leap[0][0] - PRE:.1f} s"
                    )
                if gone:
                    warn.append(
                        f"{k}: {len(gone)} notes cannot be heard, as {name_of(gone[0][1])} at {gone[0][0] - PRE:.1f} s"
                    )
                if len(cuts) >= SLICES and np.mean(cuts) > 0.4:
                    warn.append(
                        f"{k}: heard in slices, {sum(cuts)} of its {len(cuts)} joints sink: write its line in one slur"
                    )
                if len(x) < 2:
                    continue
                y = np.zeros((N, 2), "f4")
                x = x[:N] * g * pan
                y[: len(x)] = x
                y += S.wet * np.stack([fftconvolve(y[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype("f4")
                sums.setdefault(stem, [np.zeros((N, 2), "f4"), np.zeros((N, 2), "f4")])[i] += y
                table.setdefault((stem, k), np.zeros((N, 2), "f4"))
                table[stem, k] += y
        # Put together: once until the end, and, if it repeats, once more with what was still ringing from the time before
        p = round(PRE * SR)
        files, start, stop = {}, 0, 0
        for stem, (a, b) in sums.items():
            if not s.loop:
                files[stem] = (a + b)[max(0, p - round(lead * SR)) :]
                continue
            turn = np.zeros((n1 - n0, 2), "f4")
            for lo in range(n0 - len(turn), N, len(turn)):  # wrapped as many times as it takes
                seg = b[max(0, lo) : max(0, min(N, lo + len(turn)))]
                turn[max(0, -lo) : max(0, -lo) + len(seg)] += seg
            if s.intro:
                first = (a + b)[p - round(lead * SR) : n1]
                files[stem] = np.concatenate([first, turn])
                start, stop = len(first), len(first) + len(turn)
            else:
                files[stem] = turn
                start, stop = 0, len(turn)
        files, end = s._master(files, start, stop)
        # What is written on disk
        done, whole = [], sum(files.values())
        s._save(folder / f"{s.id}.ogg", whole, wav, done)
        if stems and len(files) > 1:
            for stem, x in files.items():
                s._save(folder / f"{s.id}.{stem}.ogg", x, wav, done)
        if s.loop:  # to be heard by somebody: the end, and how it goes back
            n = min(8 * SR, (stop - start) // 2)
            s._save(
                folder / f"{s.id}.seam.ogg",
                np.concatenate([whole[stop - n : stop], whole[start : start + n]]),
                False,
                done,
            )
        card = {
            "id": s.id, "seconds": round(len(whole) / SR, 3), "loop": bool(s.loop), "loop_start_sample": start, "loop_end_sample": stop, "sample_rate": SR,
            "loop_start": round(start / SR, 6), "loop_end": round(stop / SR, 6), "bpm": s.bpm, "beats_per_bar": s.bar / s.beat_, "bars": s.bars,
            "bar_times": [round(sec(b * s.bar) + (lead if start else 0), 4) for b in range(s.bars + 1)], "stems": sorted(files) if len(files) > 1 else [], "sounds": sorted({t[2].sfz.split("/")[0] for t in todo}),
        }  # fmt: skip
        (folder / f"{s.id}.json").write_text(json.dumps(card, indent=1), encoding="utf-8")
        text = s._report(whole, files, table, start, stop, warn, done, sec)
        (folder / f"{s.id}.report.txt").write_text(text, encoding="utf-8")
        print(text)
        return card

    def _master(s, files, start, stop):
        """One curve of gain for all the layers: together they never clip, and each of them is as long as the others"""
        mix = sum(files.values())
        g = 10 ** ((s.loudness - lufs(mix)) / 20)
        w = int(0.012 * SR)
        peak = np.abs(mix).max(1) * g
        pad = 4 * w
        ring = np.concatenate(
            [
                peak[start - pad : start] if start >= pad else peak[-pad:] if s.loop else np.zeros(pad),
                peak,
                peak[start : start + pad],
            ]
        )
        need = np.minimum(1, 0.89 / np.maximum(maximum_filter1d(ring, w), 1e-9))
        need = uniform_filter1d(need, w)[pad : pad + len(peak)]
        s.squeezed = 20 * math.log10(max(1e-3, float(need.min())))
        k = (g * need).astype("f4")
        if not s.loop:
            e = uniform_filter1d((mix * g) ** 2, SR // 20, axis=0).mean(1)
            alive = np.nonzero(e > e.max() * 10 ** (-5.6))[0][-1]
            end = min(len(k), int(alive + 0.2 * SR))
            n = min(end, int(1.0 * SR))
            fade = np.ones(end, "f4")
            fade[-n:] = np.linspace(1, 0, n) ** 2
            k = k[:end] * fade
            return {a: x[:end] * k[:, None] for a, x in files.items()}, end
        return {a: x * k[:, None] for a, x in files.items()}, stop

    def _save(s, path, x, wav, done):
        # Vorbis keeps the exact number of samples; MP3 adds silence at both ends, and a loop would stumble
        with sf.SoundFile(str(path), "w", SR, 2, format="OGG", subtype="VORBIS") as f:
            for i in range(0, len(x), SR):  # in pieces: libsndfile falls over with a long one
                f.write(x[i : i + SR])
        done.append(path.name)
        if wav:
            sf.write(str(path.with_suffix(".wav")), x, SR, subtype="PCM_24")
            done.append(path.with_suffix(".wav").name)

    def _report(s, whole, files, table, start, stop, warn, done, sec):
        o = [
            f"{s.id}: {len(whole) / SR:.1f} s, {lufs(whole):.1f} LUFS, peak {20 * math.log10(np.abs(whole).max() + 1e-9):.1f} dB, held back {s.squeezed:.1f} dB at most"
        ]
        if s.loop:
            j = np.abs(whole[start] - whole[stop - 1]).max()
            usual = float(np.percentile(np.abs(np.diff(whole[start:stop], axis=0)), 99.5))
            o.append(
                f"loop {start / SR:.3f}–{stop / SR:.3f} s; the join moves {j:.4f}, and the music itself up to {usual:.4f}{'  <-- A CLICK' if j > 4 * usual + 1e-3 else ''}"
            )
        f = np.abs(np.fft.rfft(whole[: 2 ** int(math.log2(len(whole)))].mean(1))) ** 2
        hz = np.fft.rfftfreq(2 ** int(math.log2(len(whole))), 1 / SR)
        share = [
            f[(hz >= a) & (hz < b)].sum() / f.sum() * 100
            for a, b in ((0, 120), (120, 500), (500, 2000), (2000, 20000))
        ]
        o.append(
            "energy: under 120 Hz {:.0f} %, to 500 {:.0f} %, to 2000 {:.0f} %, above {:.1f} %".format(*share)
        )
        if share[0] > 45:
            warn.append(
                "too much bass: a phone or a television will not give it back, and everything else is hidden"
            )
        o.append("who is heard (dB under the whole, while they play):")
        W = lufs(whole)
        g = 10 ** ((s.loudness - lufs(sum(table.values()))) / 20)
        for (stem, k), x in sorted(table.items(), key=lambda z: -lufs(z[1])):
            o.append(f"  {lufs(x * g) - W:6.1f}  {k.lstrip('*'):18}{stem}")
        o += clashes(s, sec)
        if s.squeezed < -3:
            warn.append(
                f"the strongest moments are pressed down {-s.squeezed:.0f} dB: ask for a lower loudness, or it loses its life"
            )
        o += [f"LOOK AT THIS  {w}" for w in warn] or ["nothing to look at"]
        o.append("files: " + ", ".join(done))
        return "\n".join(o)


def clashes(s, sec):
    """Two instruments a semitone apart that stay: it may be wanted (a leading note, a maj7), and most of the times it is a wrong note"""
    l = sorted((q, d, m, k) for (k, _), v in s.parts.items() if k[0] != "*" for q, d, m, *_ in v)
    out = {}
    for i, (q, d, m, k) in enumerate(l):
        for q2, d2, m2, k2 in l[i + 1 :]:
            if q2 >= q + d:
                break
            both = min(q + d, q2 + d2) - q2
            if both >= 0.95 and abs(m - m2) in (1, 13):
                out.setdefault((int(q2 // s.bar) + 1, *sorted((name_of(m), name_of(m2)))), f"{k}/{k2}")
    return [f"a semitone that stays: bar {b}, {x} and {y} ({w})" for (b, x, y), w in sorted(out.items())[:12]]


class Struck(list):
    """[on, off, midi, velocity], and how it is played"""

    def __init__(s, x, slur=False, on=False, grow=(1, 1, 1)):
        super().__init__(x)
        s.slur, s.on, s.grow = slur, on, grow


def apart(ev, gap=0.015):
    """A note-off silences every voice of its pitch, also the one that has just begun: each note ends before it is struck again"""
    out, last = [], {}
    for e in sorted(ev):
        a, b, n, v = e
        k = last.get(n)
        last[n] = len(out)
        if k is not None and out[k][1] > a - gap:
            a0, b0, _, v0 = out[k]
            if a - a0 < 0.045:  # two parts on one key
                out[k][1], out[k][3] = max(b, b0), max(v, v0)
                last[n] = k
                continue
            out[k][1] = max(a0 + 0.03, a - gap)
        out.append(e)
    return out


# ── The players ──────────────────────────────────────────────────────────────
PRE = 0.5  # seconds before the first beat: a sample needs a moment to speak, and it is started before


def player(root):
    exe = next((p for p in (root / "sfizz").rglob("sfizz_render*") if p.suffix in (".exe", "")), None)
    if not exe:
        raise SystemExit("sfizz is not there: python get_sounds.py FOLDER sfizz")
    return exe


def skip(S):
    """Seconds of the attack that a slurred note leaves out. A section takes a whole second to open: beginning sooner, every note of a line sinks and
    comes back, and it is heard cut into pieces. The violas are the slowest"""
    return 0.8 if "ViolaEnsSusVib" in S.sfz else 0.5 if "EnsSusVib" in S.sfz else 0.2


def beside(root, S, what):
    """The name of what is made from an sfz, that is kept beside it"""
    a = root / S.sfz
    return a.with_name(
        f"{a.stem}{'~open8' if skip(S) > 0.5 else '~open' if skip(S) > 0.2 else ''}~{what}.sfz"
    )


ANY = r"(?:amp|pitch|offset|delay|fil)_random=\S+"


# The softest hits of these were recorded with so few steps that they crackle while they die: the next ones are played softly instead
CRACKLES = {"Timpani": "_v1_", "ContrabassPizz": "_Pizz_(?:E|F|F#|G|G#)0_v1_"}


def without_crackle(t, what):
    """The regions of an sfz without the samples that are called `what`; the ones that came after them answer also to the softest touch"""
    parts = re.split(r"(?=<(?:region|group|global|control)>)", t)
    kept = [m for m in parts if not (m.startswith("<region>") and re.search(what, m))]
    said = lambda m, k: (re.search(k + r"=(\d+)", m) or [0, "0"])[1]  # noqa: E731
    low = {}
    for m in kept:
        if m.startswith("<region>"):
            k = said(m, "lokey")
            low[k] = min(low.get(k, 127), int(said(m, "lovel")))
    for i, m in enumerate(kept):
        if m.startswith("<region>") and int(said(m, "lovel")) == low[said(m, "lokey")]:
            kept[i] = re.sub(r"lovel=\d+", "lovel=0", m)
    return "".join(kept)


def lined(root, S):
    """The sfz as it is used here, beside the original. What bows or blows can tie one note to the next: with controller 20 a note begins inside its own
    sound, and each lets the other go. And nothing is left to chance: the same music is always the same recording."""
    a = root / S.sfz
    f = beside(root, S, "line")
    if f.exists():
        return f
    t = a.read_text(encoding="utf-8", errors="replace")
    if not S.held and not re.search(ANY + "|rand=|ampeg_dynamic=", t):
        return a
    t = re.sub(ANY, "", t)
    # With it, sfizz begins some notes without their attack, that is in the middle of the wave: a pop, now and then, in whatever is plucked or slurred
    t = re.sub(r"ampeg_dynamic=\S+", "", t)
    if a.stem in CRACKLES:
        t = without_crackle(t, CRACKLES[a.stem])
        # and whoever plays the timpani puts a hand on them: twelve seconds of ringing end in the noise of the recording
        t = re.sub(r"ampeg_release=(\S+)", lambda m: f"ampeg_release={min(3.0, float(m[1])):g}", t)

    def by_turns(m):  # a take chosen at random -> one after the other
        lo, hi = (float((re.search(k + r"rand=(\S+)", m[0]) or [0, d])[1]) for k, d in (("lo", 0), ("hi", 1)))
        n = max(1, round(1 / max(0.05, hi - lo)))
        return re.sub(r"(lo|hi)rand=\S+", "", m[0]) + (
            f" seq_length={n} seq_position={round(lo * n) + 1}\n" if n > 1 else ""
        )

    t = re.sub(r"<(?:region|group)>[^<]*", by_turns, t)
    if S.held:
        t = re.sub(r"ampeg_release=\S+", "ampeg_release=0.32", t)
        t = t.replace("<region>", f"<region>\noffset_cc20={int(skip(S) * 48000)} ampeg_attack_oncc20=0.045\n")
    part = f.with_suffix(f".{random.random()}")
    part.write_text(t, encoding="utf-8")
    part.replace(f)
    return f


LIFT = 60  # dB that controller 21 can raise an instrument


def lifted(root, S):
    """The sfz that is played, with controller 21 to raise it: see `play`"""
    a = ready(root, S)
    f = a.with_name(f"{a.stem}~lift.sfz")
    if f.exists() and f.stat().st_mtime >= a.stat().st_mtime:
        return f
    t = a.read_text(encoding="utf-8", errors="replace")
    part = f.with_suffix(f".{random.random()}")
    part.write_text(t.replace("<region>", f"<region>\nvolume_oncc21={LIFT}\n"), encoding="utf-8")
    try:
        part.replace(f)
    except OSError:  # another one has just written the same, and is reading it
        part.unlink()
    return f


def room_above(x):
    """-> value of controller 21 that leaves a take a little under full scale"""
    db = -3 - 20 * math.log10(max(1e-6, float(np.abs(x).max(initial=0))))
    return int(np.clip(db / LIFT * 127, 0, 127)) if x.any() else 0


def coarse(x):
    """Whether a take was written with so few steps that, brought up, it hisses: a soft piano had five, and a whole scale has 32768"""
    a = np.abs(x[x != 0])
    return bool(len(a)) and a.max() / a.min() < 1000


BLOCK = 256  # samples that sfizz works out at a time
# What a sample should be, from the four on each side of it
BETWEEN = np.array([-1, 8, -28, 56, 56, -28, 8, -1], "f4") / 70


def whole(x, ev):
    """sfizz says one sample twice in each note, always in the same place: the first one of the second block after the one where it begins. In a steep wave
    that is heard as a tick. It is put back from its neighbours."""
    x = x.copy()
    for n in {(round((e[0] + PRE) * 1000) * SR // 1000 // BLOCK + 2) * BLOCK for e in ev}:
        if 4 <= n < len(x) - 4:
            x[n] = BETWEEN @ x[[n - 4, n - 3, n - 2, n - 1, n + 1, n + 2, n + 3, n + 4]]
    return x


def severed(x):
    """Whether a take ends while it still sounds: in the mix that is a pop, wherever that instrument stops"""
    top = np.abs(x).max()
    return bool(top) and np.abs(x[-SR // 50 :]).max() > top * 10 ** (-40 / 20)


def take(root, S, ev, cc, bend, tail, lift=0):
    m = mido.MidiFile(ticks_per_beat=1000)  # 1000 ticks are one second
    tr = mido.MidiTrack()
    m.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=1000000))
    if bend:
        tr.append(mido.Message("pitchwheel", pitch=bend))
    l = [(b, 0, mido.Message("note_off", note=n)) for a, b, n, v in ev] + [
        (a, 2, mido.Message("note_on", note=n, velocity=v)) for a, b, n, v in ev
    ]
    l += [(t, 1, mido.Message("control_change", control=c, value=v)) for t, c, v in cc]
    l.append((-PRE, 1, mido.Message("control_change", control=21, value=lift)))
    if S.held:  # who comes from a slur goes straight into the sound
        l += [
            (
                e[0] - 0.002,
                1,
                mido.Message("control_change", control=20, value=127 if getattr(e, "slur", False) else 0),
            )
            for e in ev
        ]
    # sfizz stops at the last message and does not look at where the track ends: something has to happen there, or the last note is cut dead
    l.append((max(z[0] for z in l) + tail, 3, mido.Message("control_change", control=119, value=0)))
    was = 0
    for t, _, x in sorted(l, key=lambda z: (round((z[0] + PRE) * 1000), z[1])):
        k = max(0, round((t + PRE) * 1000))
        tr.append(x.copy(time=k - was))
        was = k
    tr.append(mido.MetaMessage("end_of_track", time=0))
    with tempfile.TemporaryDirectory() as d:
        mid, wav = Path(d) / "a.mid", Path(d) / "a.wav"
        m.save(mid)
        r = subprocess.run(
            [str(player(root)), "--sfz", str(lifted(root, S)), "--midi", str(mid), "--wav", str(wav), "-s", str(SR), "-p", "256", "--use-eot"],
            capture_output=True, text=True,
        )  # fmt: skip
        if r.returncode or not wav.exists():
            raise RuntimeError(f"{S.sfz}: {r.stdout}{r.stderr}")
        x = sf.read(wav, always_2d=True, dtype="float32")[0]
        if lift and np.abs(x).max() > 0.995:
            raise OverflowError(S.sfz)
        return whole(x, ev) * np.float32(10 ** (-LIFT * lift / 127 / 20))


def play(root, S, ev, cc, bend, tail):
    """sfizz leaves notes out without a word when the disk is late, other ones each time: a take is good when two in a row are the same.
    And it writes 16 bits: a soft note used five steps of them, and brought up in the mix it came with a hiss. So the first take says how loud it is,
    and from the second on it plays close to full scale and is brought down afterwards."""
    x = take(root, S, ev, cc, bend, tail)
    for _ in range(6):
        lift = room_above(x)
        try:
            y = take(root, S, ev, cc, bend, tail, lift)
        except OverflowError:  # the take before lacked its loudest note
            x = take(root, S, ev, cc, bend, tail)
            continue
        if x.shape == y.shape and np.abs(x - y).max() < 1e-4:
            if coarse(y):
                raise RuntimeError(f"{S.sfz}: too soft to be written without a hiss, even raised {LIFT} dB")
            if severed(y):
                raise RuntimeError(f"{S.sfz}: it is cut while it still sounds, {tail} s after its last note")
            return gentle(swell(y, ev), ev) if S.held else y
        x = y
    raise RuntimeError(
        f"{S.sfz}: no two takes are alike. Does it choose its samples at random (lorand, hirand)?"
    )


def swell(x, ev):
    """Bows and breath do not hold a note as a machine does: it opens and closes, follows the crescendo while it sounds, joins the next one if they are
    slurred, and at the end of a phrase it dies away. And who plays louder sounds brighter, not only louder."""
    T, G = [0.0], [1.0]
    ev = sorted(ev, key=lambda e: e[0])
    for k, e in enumerate(ev):
        a, b = e[0] + PRE, e[1] + PRE
        if a <= T[-1]:
            continue
        nxt = ev[k + 1][0] + PRE if k + 1 < len(ev) else b + 1
        b = min(b, nxt)
        if b - a < 0.05:
            continue
        long = min(1.0, max(0.0, (b - a - 0.35) / 0.9))
        g = e.grow if isinstance(e, Struck) else (1, 1, 1)
        close = 0.02 if getattr(e, "on", False) else 0.35 if nxt - b > 0.18 else 0.1
        T += [a, a + (b - a) * 0.35, a + (b - a) * 0.7, b - 0.001]
        G += [1 - 0.1 * long, g[0] * (1 + 0.08 * long), g[1] * (1 + 0.03 * long), g[2] * (1 - close * long)]
    c = uniform_filter1d(np.interp(np.arange(len(x)) / SR, T, G), int(0.03 * SR)).clip(0.05, 4)[:, None]
    low = sosfilt(butter(1, 1800, "low", fs=SR, output="sos"), x, axis=0)
    return (low * c + (x - low) * c**1.7).astype("f4")


GRADE = 0.2  # dB for each step of strength: some ten from piano to forte


def gentle(x, ev):
    """What the samples do by themselves and nobody wants: a note that jumps out of its line, because the recording changes from one take to another,
    and one that begins out of the silence already at its full strength."""
    ev = sorted(ev, key=lambda e: e[0])
    got = []
    for e in ev:
        a, b = int((e[0] + PRE + 0.1) * SR), int((min(e[1], e[0] + 1.6) + PRE) * SR)
        w = x[a : max(b, a + 2000)]
        got.append(20 * math.log10(math.sqrt((w**2).mean()) + 1e-9) - GRADE * e[3])
    mid, together = float(np.median(got)), []
    for e, g in zip(ev, got):  # those that begin together are corrected together
        fix = float(np.clip(mid - g, -10, 6))
        if together and e[0] - together[-1][0] < 0.05:
            together[-1][1].append(fix)
            together[-1][2] = max(together[-1][2], e[1])
        else:
            together.append([e[0], [fix], e[1]])
    T, G = [0.0], [together[0][1][0]]
    for a, fix, b in together:
        T += [max(T[-1] + 1e-4, a + PRE - 0.01), max(a + PRE, b + PRE - 0.06)]
        G += [np.mean(fix)] * 2
    T = np.maximum.accumulate(np.array(T) + np.arange(len(T)) * 1e-6)
    gain = 10 ** (uniform_filter1d(np.interp(np.arange(len(x)) / SR, T, G), int(0.05 * SR)) / 20)
    end = -9
    for a, _, b in together:
        d = b - a
        if a - end > 0.12 and d > 0.25:
            i, n = max(0, int((a + PRE - 0.02) * SR)), int(min(0.38, 0.15 + 0.2 * d, 0.6 * d) * SR)
            r = (0.06 + 0.94 * np.sin(np.linspace(0, np.pi / 2, n)) ** 2)[: len(x) - i]
            gain[i : i + len(r)] *= r
            # What still rings of the phrase before goes down to there little by little: all at once, each breath was a pop
            w = min(i, int(0.09 * SR))
            gain[i - w : i] *= 1 - 0.94 * np.sin(np.linspace(0, np.pi / 2, w, endpoint=False)) ** 2
        end = max(end, b)
    return (x * gain[:, None]).astype("f4")


SLICES = 12  # joints from which it can be said that a line is heard cut


def slices(x, ev):
    """For each note that follows another one without a silence: does the sound sink between them? Sections of bows, that open
    slowly, are heard cut into pieces if every note is attacked, and no single note says so. A wind may say its notes one by one"""
    n = int(0.03 * SR)
    m = uniform_filter1d(x.mean(1).astype("f8") ** 2, n)
    db, out = 10 * np.log10(np.maximum(m, 1e-12)), []
    line = sorted((e[0], e[1], e[2]) for e in ev)
    for (a0, b0, n0), (a, b, n1) in zip(line, line[1:]):
        if n0 == n1 or a - a0 < 0.25 or b - a < 0.25 or a - b0 > 0.12:
            continue
        near, joint = (
            db[max(0, int((a + u + PRE) * SR)) : int((a + v + PRE) * SR)]
            for u, v in ((-0.35, 0.6), (-0.05, 0.35))
        )
        if len(joint):
            out.append(bool(np.median(near) - joint.min() > 6))
    return out


def pops(x, ev):
    """Notes that begin at once, in the middle of their wave, and are heard as a pop: [seconds]. Nothing that is plucked, bowed or blown does that"""
    m, out = x.mean(1).astype("f8"), []
    step = np.abs(np.diff(m))
    for a in sorted({e[0] for e in ev}):
        i, w = int((a + PRE) * SR), int(0.006 * SR)
        near = step[max(0, i - w) : i + w]
        if len(near) < w:
            continue
        k = int(near.argmax())
        round_ = np.delete(near, slice(max(0, k - 1), k + 2))
        if near[k] > 0.004 and near[k] > 4 * round_.max():
            out.append(a + PRE)
    return out


def leaps(x, starts, much=40):
    """Where the wave leaps and no note begins: an instrument that is cut, a voice that is thrown away, two pieces badly joined. It looks at the whole
    take, and not only where a fault is expected. -> [(seconds, how many times what is usual there)]"""
    m, near = x.mean(1).astype("f8"), 900
    d = np.abs(np.diff(m, 4))  # what is smooth almost disappears, and a leap stays
    if len(d) < 4 * near or not d.any():
        return []
    bits = np.median(d[: len(d) // 50 * 50].reshape(-1, 50), 1)
    usual = median_filter(bits, 2 * near // 50, mode="nearest")
    loud = np.sqrt(uniform_filter1d(m**2, 2 * near))
    usual = np.append(usual.repeat(50), np.full(50, usual[-1]))[: len(d)]
    floor = np.maximum(usual, 2e-3 * loud[: len(d)] + 1e-4 * np.abs(m).max())
    over = d / floor
    starts = np.array(sorted(starts) or [-9.0])
    out = []
    for k in np.nonzero(over > much)[0]:
        t = k / SR
        last = starts[max(0, np.searchsorted(starts, t + 0.012) - 1)]
        if -0.012 <= t - last < 0.05 or out and t - out[-1][0] < 0.02:
            continue
        step = np.abs(np.diff(m[max(0, k - 60) : k + 60]))
        if step.max() < 0.15 * loud[k] or step.max() < 5 * np.percentile(
            step, 90
        ):  # a corner, and not a leap
            continue
        out.append((t, float(over[k])))
    return out


def missing(x, ev):
    """Notes that were asked for and cannot be heard: [seconds, pitch]"""
    m, got = x.mean(1), defaultdict(list)
    for a, b, n, v in ev:
        i, j = int((a + PRE + (b - a) * 0.4) * SR), int((min(b, a + 0.6) + PRE) * SR)
        w = m[i : max(j, i + int(0.04 * SR))]
        if len(w) < 256:
            continue
        f, t, h = 440 * 2 ** ((n - 69) / 12), np.arange(len(w)) / SR, np.hanning(len(w))
        e = sum(abs(np.dot(w * h, np.exp(-2j * np.pi * f * k * t))) for k in (1, 2, 3)) / h.sum()
        got[n].append((a + PRE, 20 * math.log10(e + 1e-9) - 20 * math.log10(v / 127)))
    return [
        (a, n)
        for n, l in got.items()
        for top in [np.percentile([e for _, e in l], 75)]
        for a, e in l
        if e < max(top - MISSING, -85)
    ]


LOOSE = ("bells", "timpani", "timpani_roll")  # their partials are not where a meter looks for them


def turns(root, S):
    """How many different takes of each note there are, that come one after the other"""
    return min(
        4,
        max(
            [
                1,
                *map(
                    int,
                    re.findall(
                        r"seq_length=(\d+)", lined(root, S).read_text(encoding="utf-8", errors="replace")
                    ),
                ),
            ]
        ),
    )


def listen(root, S, ns, vel, tune=True, slur=False, times=1):
    """Every note alone, and struck as many times as it has takes -> for each of them, {note: (seconds until it is heard, loudness in dB, cents)}; the silent
    ones are not there"""
    gap, all_ = 2.2, [n for n in ns for _ in range(times)]
    got = heard(root, S, all_, vel, tune, slur, gap)
    return [{n: got[i * times + k] for i, n in enumerate(ns) if i * times + k in got} for k in range(times)]


def heard(root, S, ns, vel, tune, slur, gap):
    x = take(
        root, S, [Struck([1 + gap * i, 2.2 + gap * i, n, vel], slur=slur) for i, n in enumerate(ns)], (), 0, 3
    )
    out = {}
    for i, n in enumerate(ns):
        a = int((1 + PRE + gap * i) * SR)
        w = x[a - 441 : a + int(1.1 * SR)]
        e = np.sqrt(uniform_filter1d((w**2).mean(1).astype("f8"), 441).clip(0))[441:]
        near = e[: int(0.6 * SR)]
        if near.max() < 1e-4:
            continue
        t = float(np.argmax(near > (0.85 if plucked(S) else 0.5) * near.max()) / SR)
        db = 20 * math.log10(math.sqrt((e[int(t * SR) : int((t + 0.5) * SR)] ** 2).mean()) + 1e-9)
        out[i] = (t, db, tuning(w[int(0.25 * SR) :].mean(1), n) if tune else None)
    return out


def regions(text):
    """-> [(where it ends, its opcodes with those of its group)]"""
    text = re.sub(r"//.*", lambda m: " " * len(m[0]), text)
    heads, kept, out = [*re.finditer(r"<(\w+)>", text)], {}, []
    order = ["global", "master", "group"]
    for h, nxt in zip(heads, [*heads[1:], None]):
        end = nxt.start() if nxt else len(text)
        ops = dict(re.findall(r"(\w+)=(\S+)", text[h.end() : end]))
        if h[1] in order:
            kept[h[1]] = ops
            for x in order[order.index(h[1]) + 1 :]:
                kept.pop(x, None)
        elif h[1] == "region":
            all_ = {}
            for x in order:
                all_ |= kept.get(x, {})
            out.append((end, all_ | ops))
    return out


def key_of(v):
    return int(v) if re.fullmatch(r"-?\d+", v) else midi_of(v)


def mended(root, S, ns, tune):
    """Free samples come as they were recorded: some notes are out of tune, and others far louder than their neighbours. Each one is heard at three
    strengths, and the sfz that is used here puts it in its place."""
    times = turns(root, S)
    soft = {v: listen(root, S, ns, v, tune, times=times) for v in (45, 80, 112)}
    line = {}
    for v, takes in soft.items():
        got = {n: x for one in reversed(takes) for n, x in one.items()}
        if len(got) > 3:  # it may be brighter upwards, but in a straight line and without steps
            x, y = np.array(list(got)), np.array([d for _, d, _ in got.values()])
            for _ in range(3):
                a, b = np.polyfit(x, y, 1)
                ok = np.abs(y - a * x - b) < 9
                x, y = (x[ok], y[ok]) if ok.sum() > 3 else (x, y)
            line[v] = (float(np.clip(a, -0.25, 0.25)), float(np.mean(y - np.clip(a, -0.25, 0.25) * x)))
    source = ready(root, S)
    text = source.read_text(encoding="utf-8", errors="replace")
    out, was = [], 0
    for end, o in regions(text):
        lo, hi = (key_of(o.get(k, o.get("key", d))) for k, d in (("lokey", "0"), ("hikey", "127")))
        v = min(soft, key=lambda v: abs(v - (int(o.get("lovel", 1)) + int(o.get("hivel", 127))) / 2))
        one = soft[v][(int(o.get("seq_position", 1)) - 1) % times]
        got = [(n, one[n]) for n in range(lo, hi + 1) if n in one]
        out.append(text[was:end].rstrip())
        was = end
        if got:
            cents = [c for _, (_, _, c) in got if c is not None and abs(c) < 65]
            off = float(np.median(cents)) if cents else 0
            jump = (
                float(np.median([d - line[v][0] * n - line[v][1] for n, (_, d, _) in got]))
                if v in line
                else 0
            )
            if plucked(
                S
            ):  # every take waits the same before it is heard: a note may come from one or from another
                wait = float(np.median([t for _, (t, _, _) in got])) - 0.045
                at = max(0, round(float(o.get("offset", 0)) + wait * 48000))
                out.append(f" offset={at} ampeg_attack={0.008 if at else 0.001}")
            out.append(
                f" tune={round(float(o.get('tune', 0)) - off)} volume={float(o.get('volume', 0)) - float(np.clip(jump * 0.8, -9, 9)):.2f}\n"
            )
        else:
            out.append("\n")
    out.append(text[was:])
    f = ready(root, S, False)
    part = f.with_suffix(f".{random.random()}")
    part.write_text("".join(out), encoding="utf-8")
    part.replace(f)


def ready(root, S, must=True):
    f = beside(root, S, "band")
    return f if f.exists() or not must else lined(root, S)


def plucked(S):
    """Many hands that pluck are never quite together: such a note is heard at its height and not where it begins"""
    return "EnsPizz" in S.sfz


def known(root, k):
    """What was learnt by listening to an instrument once: {late: seconds each note takes to be heard, bend: to be in tune, db: how loud it is}"""
    drum = k[0] == "*"
    S = Sound(DRUMS[k[1:]][0], 0, 0, 0, False, 0, 127) if drum else SOUNDS[k]
    f = (
        root
        / "known"
        / (
            re.sub(r"\W", "", k)
            + "-"
            + hashlib.md5(
                f"{'12' if plucked(S) else '13' if skip(S) > 0.5 else '11' if skip(S) > 0.2 else '10'} {S}".encode()
            ).hexdigest()[:8]
            + ".json"
        )
    )
    if f.exists():
        x = json.loads(f.read_text())
        return {**x, **{w: {int(a): b for a, b in x[w].items()} for w in ("late", "late slurred") if w in x}}
    if not (root / S.sfz).exists():
        raise SystemExit(f"{k}: {S.sfz} is not there. See get_sounds.py")
    ns = [DRUMS[k[1:]][1]] if drum else list(range(S.lo, S.hi + 1))
    if not drum:
        ready(root, S, False).unlink(missing_ok=True)
        for _ in range(2):  # the second time, what the first one left
            mended(root, S, ns, k not in LOOSE)
    takes = listen(root, S, ns, 80, not drum and k not in LOOSE, times=1 if drum else turns(root, S))
    got = {n: x for one in reversed(takes) for n, x in one.items()}
    if plucked(S):
        got = {
            n: (float(np.median([one[n][0] for one in takes if n in one])), *x[1:]) for n, x in got.items()
        }
    if not got:
        raise RuntimeError(f"{k} is silent")
    cents = {}
    for n, (_, _, c) in (x for one in takes for x in one.items()):  # of its takes, the worst
        if c is not None and abs(c) >= abs(cents.get(n, 0)):
            cents[n] = c
    db = float(np.median([d for _, d, _ in got.values()]))
    out = {
        "late": {n: round(min(0.17, t), 4) for n, (t, _, _) in got.items()}, "db": round(db, 2), "bend": 0,
        "out of tune": {name_of(n): round(c) for n, c in cents.items() if 19 < abs(c)}, "silent": [name_of(n) for n in ns if n not in got],
        "uneven": {name_of(n): round(d - db, 1) for n, (_, d, _) in got.items() if abs(d - db) > 9},
    }  # fmt: skip
    if S.held:
        out["late slurred"] = {
            n: round(min(0.12, t), 4) for n, (t, _, _) in listen(root, S, ns, 80, False, True)[0].items()
        }
    f.parent.mkdir(exist_ok=True)
    f.write_text(json.dumps(out), encoding="utf-8")
    return out


def tuning(w, n):
    """Cents from where it should be, by its first partials"""
    N = 1 << 18
    f = np.abs(np.fft.rfft(w * np.hanning(len(w)), N))
    f0, best = 440 * 2 ** ((n - 69) / 12), []
    for h in (1, 2):
        a, b = (int(f0 * h * 2 ** (c / 1200) * N / SR) for c in (-70, 70))
        if b - a < 3 or b >= len(f):
            continue
        # The middle of what sounds there, and not its highest point: who plays with vibrato, or in a section, is around the note
        w2 = f[a:b] ** 2
        if a < a + int(np.argmax(w2)) < b - 1:
            best.append(
                (
                    math.sqrt(w2.sum()),
                    1200 * math.log2(float((w2 * np.arange(a, b)).sum() / w2.sum()) * SR / N / (f0 * h)),
                )
            )
    return max(best)[1] if best else None


def hall(seconds):
    """A hall made of noise that dies away: warm, without the metal of a cheap one"""
    g = np.random.default_rng(7)
    t = np.arange(int((seconds + 0.3) * SR)) / SR
    ir = g.standard_normal((len(t), 2)) * np.exp(-6.9 * t / seconds)[:, None]
    ir = sosfilt(butter(2, [180, 5200], "band", fs=SR, output="sos"), ir, axis=0)
    ir = np.vstack([np.zeros((int(0.022 * SR), 2)), ir])
    return (ir / np.sqrt((ir**2).sum(0))).astype("f4")


def lufs(x):
    """How loud it is to somebody, and not to a meter (ITU-R BS.1770, with its gates)"""
    if len(x) < SR // 2:
        x = np.pad(x, ((0, SR // 2 - len(x)), (0, 0)))
    y = x.astype("f8")
    for f0, gain, Q, kind in ((1681.974, 3.99984, 0.70718, "shelf"), (38.13547, 0, 0.50033, "high")):
        K = math.tan(math.pi * f0 / SR)
        a0 = 1 + K / Q + K * K
        if kind == "shelf":
            Vh = 10 ** (gain / 20)
            Vb = Vh**0.4996667741545416
            b = [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0]
        else:
            b = [1, -2, 1]
        y = lfilter(b, [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], y, axis=0)
    c = np.concatenate([[0], np.cumsum((y**2).sum(1))])
    w, h = int(0.4 * SR), int(0.1 * SR)
    i = np.arange(0, len(y) - w + 1, h)
    p = (c[i + w] - c[i]) / w
    p = p[p > 10 ** ((-70 + 0.691) / 10)]
    if not len(p):
        return -99.0
    p = p[p > p.mean() * 0.1]
    return -0.691 + 10 * math.log10(p.mean())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["keys"]:
        t = Path(sys.argv[2]).read_text(encoding="utf-8", errors="replace")
        print("\n".join(sorted(set(re.findall(r"(?:lokey|hikey|key|pitch_keycenter)=\S+", t)))))
    elif sys.argv[1:2] == ["measure"]:
        root = home()

        def one(k):
            try:
                return k, known(root, k)
            except (SystemExit, RuntimeError) as e:
                return k, str(e)

        with ThreadPoolExecutor(4) as ex:
            for k, x in ex.map(one, sys.argv[2:] or [*SOUNDS, *("*" + d for d in DRUMS)]):
                print(
                    f"{k:20}",
                    x
                    if isinstance(x, str)
                    else f"{x['db']:6.1f} dB, late {max(x['late'].values()):.3f} s; out of tune {x['out of tune']}; silent {x['silent']}; uneven {x['uneven']}",
                )
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
