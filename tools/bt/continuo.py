"""A keyboard part for the baroque sonatas, which were written for flute and bass and left the rest to the player.
`harmony` works out the chords from the two voices; what it proposes is kept in scores/abc/*.chords to be corrected by hand. `realize` plays them.
  python -m bt.continuo NAME [STEP]        proposes the chords of scores/abc/NAME.abc (STEP: quarters between changes)"""

import math
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent / "scores/abc"
KIND = {
    "": (0, 4, 7),
    "m": (0, 3, 7),
    "7": (0, 4, 7, 10),
    "m7": (0, 3, 7, 10),
    "maj7": (0, 4, 7, 11),
    "dim": (0, 3, 6),
    "dim7": (0, 3, 6, 9),
    "m7b5": (0, 3, 6, 10),
}
DELAY = {"sus4": (0, 5, 7)}  # only where the composer asks for it, with a 4 over the bass
BARE = {
    "5": (0, 7)
}  # and a fourth that is not perfect: the flute has it, and the hand keeps to the bass and its fifth
COST = {"": 0, "m": 0, "7": 0.6, "m7": 1.5, "maj7": 2, "dim": 0.5, "dim7": 0.8, "m7b5": 1.3}
SHARP, FLAT = "C C# D D# E F F# G G# A A# B".split(), "C Db D Eb E F Gb G Ab A Bb B".split()


def laid(bars):
    """The bars one after another, with their repeats, as they are played"""
    from copy import deepcopy

    from .copied import unfold

    out, q = [], F(0)
    order = unfold(bars)
    up = sum(n.d for n in bars[0].notes) < bars[0].size  # the bar of the upbeat is number 0
    for k, i in enumerate(order):
        b = deepcopy(bars[i])
        for n in b.notes:
            n.q += q - b.q
        if k and i < order[k - 1]:  # it goes back: which bars come again
            j = next(
                (
                    j
                    for j in range(k, len(order) - 1)
                    if order[j + 1] != order[j] + 1 or order[j + 1] not in order[:k]
                ),
                len(order) - 1,
            )
            told = [w for m in bars[i : order[j] + 1] for n in m.notes for w in n.words if w[0] == "^"]
            still = told == [w for w in b.notes[0].words if w[0] == "^"]  # nothing else was said since
            b.notes[0].words = [
                f"^Rep. {max(1, order.index(i) + 1 - up)}–{order.index(order[j]) + 1 - up}",
                *(w for w in b.notes[0].words if w[0] != "^" or not still),
            ]
        b.q = q
        q += sum(n.d for n in b.notes)
        last = k + 1 == len(order)
        b.end = (
            "end"
            if last
            else "double"  # where a strain ends; not where a first ending is passed over
            if order[k + 1] <= i or b.end in ("repeat", "end") or bars[i + 1].start == "repeat"
            else b.end
        )
        b.start = ""
        b.ending = 0
        if not last:  # the last fermata is for the last time
            for n in b.notes:
                n.marks = [m for m in n.marks if m != "fermata" or order[k + 1] == i + 1]
        out.append(b)
    return out


def harmony(bars1, bars2, sharps, step, given=()):
    """-> [[chord] for every step of every bar]: the cheapest way through all of them. `given`: what the figures of the composer ask for, [(quarter, how long, pitch classes)]"""
    kinds, cost = KIND | (DELAY if given else {}), COST | {"sus4": 4}
    N1 = [n for b in bars1 for n in b.notes if n.name]
    N2 = [n for b in bars2 for n in b.notes if n.name]
    scale = {(7 * sharps + x) % 12 for x in (0, 2, 4, 5, 7, 9, 11)}
    cells = [
        (b.q + step * k, min(step, b.q + sum(n.d for n in b.notes) - b.q - step * k), k)
        for b in bars1
        for k in range(math.ceil(sum(n.d for n in b.notes) / step))
    ]
    states = [(r, k) for r in range(12) for k in kinds]
    tones = {s: {(s[0] + x) % 12 for x in kinds[s[1]]} for s in states}

    def weight(q, d, voice):
        out = {}
        for i, n in enumerate(voice):
            a, z = max(q, n.q), min(q + d, n.q + n.d)
            if a < z:
                w = float((z - a) / d)
                pc = n.midi % 12
                first = a == q
                near = i + 1 < len(voice) and 0 < abs(voice[i + 1].midi - n.midi) <= 2
                w *= 1.5 if first and not near else 1.1 if first else 0.55 if near else 1
                out[pc] = out.get(pc, 0) + w
        return out

    def bass(q):
        return next((n.midi % 12 for n in N2 if n.q <= q < n.q + n.d), None)

    local = []
    for s in states:  # how far the chord lies from the key
        t = tones[s]
        out = len(t - scale)
        local.append(cost[s[1]] + 0.45 * out + (0.15 if s[0] not in scale else 0))
    best = [(0, None)] * len(states)
    trail = []
    for q, d, k in cells:
        w1, w2, b = weight(q, d, N1), weight(q, d, N2), bass(q)
        asked = [
            (float(min(q + d, a + z) - max(q, a)) / float(d), c)
            for a, z, c in given
            if a < q + d and a + z > q
        ]
        now = []
        order = min(range(len(states)), key=lambda i: best[i][0])
        low = best[order][0]
        for i, s in enumerate(states):
            t = tones[s]
            e = (
                local[i] * 0.5
                + 2.2 * sum(w for pc, w in w1.items() if pc not in t)
                + 1.7 * sum(w for pc, w in w2.items() if pc not in t)
            )
            if b is not None:
                e += (
                    2.4
                    if b not in t
                    else 0
                    if b == s[0]
                    else 0.25
                    if b in ((s[0] + 3) % 12, (s[0] + 4) % 12)
                    else 1.3
                    if b == (s[0] + 7) % 12
                    else 0.8
                )
            e -= 0.25 * sum(pc in t for pc in set(w1) | set(w2))
            e += sum(w * (5 * len(c - t) + 2 * len(t - c)) for w, c in asked)
            move = 0.55 if k == 0 else 0.8 if k % 2 == 0 else 1.1
            stay = best[i][0]
            j = order
            go = low + move
            for p, z in enumerate(states):
                if (z[0] - s[0]) % 12 == 7:
                    c = best[p][0] + move - (0.75 if z[1] == "7" else 0.35)
                elif (z[0] - s[0]) % 12 == 11 and z[1] in ("dim", "dim7", "m7b5"):
                    c = best[p][0] + move - 0.5
                else:
                    continue
                if c < go:
                    go, j = c, p
            now.append((min(stay, go) + e, i if stay <= go else j))
        trail.append([x[1] for x in now])
        best = now
    i = min(range(len(states)), key=lambda i: best[i][0])
    path = [i]
    for back in reversed(trail[1:]):
        i = back[i]
        path.append(i)
    names = FLAT if sharps < 0 else SHARP
    path.reverse()
    out, at = [], 0
    for b in bars1:
        n = math.ceil(sum(x.d for x in b.notes) / step)
        out.append([names[states[p][0]] + states[p][1] for p in path[at : at + n]])
        at += n
    return out


def write(rows, step, path):
    """One bar after another; '.' is the chord before, and '-' silence"""
    out, last = [], None
    for i, r in enumerate(rows):
        s = []
        for c in r:
            s.append("." if c == last else c)
            last = c
        out.append(" ".join(s) + (" |" if (i + 1) % 6 else " |\n"))
    Path(path).write_text(
        f"{step}\n" + " ".join(out).replace("\n ", "\n").rstrip(" |\n") + "\n", encoding="utf-8", newline="\n"
    )


def read(path):
    """-> [[chord] of every bar], quarters between changes. '-' is silence; lines that begin with % are remarks"""
    l = [x for x in Path(path).read_text(encoding="utf-8").splitlines() if x and x[0] != "%"]
    step = F(l[0])
    last, rows = None, []
    for b in " ".join(l[1:]).split("|"):
        row = []
        for c in b.split():
            last = last if c == "." else c
            row.append(last)
        rows.append(row)
    return rows, step


def tones(name):
    i = 2 if len(name) > 1 and name[1] in "#b" else 1
    r = (dict(zip("CDEFGAB", (0, 2, 4, 5, 7, 9, 11)))[name[0]] + {"#": 1, "b": -1}.get(name[1:2], 0)) % 12
    return [(r + x) % 12 for x in (KIND | DELAY | BARE)[name[i:]]]


def spans(rows, step, bars, beat):
    """When the hand is struck: [[quarter, how long, chord]]. A chord that lasts is struck again on every beat; "-" is silence"""
    out = []
    for b, row in zip(bars, rows):
        long = sum(n.d for n in b.notes)
        assert len(row) == math.ceil(long / step), f"bar at {b.q}: {row}"
        for k, c in enumerate(row):
            if c == "-":  # the bass rests and the hand with it
                continue
            q = b.q + k * step
            d = min(step, long - k * step)
            if out and out[-1][2] == c and k * step % beat and out[-1][0] + out[-1][1] == q:
                out[-1][1] += d
            else:
                out.append([q, d, c])
    return out


def leading(name, after=None):
    """The pitch class of a chord that must not sound twice because it pulls to another note: the third of a dominant, the root of a diminished chord. `after`: the chord that follows"""
    t = tones(name)
    kind = name[2 if name[1:2] in ("#", "b") else 1 :]
    if kind in ("dim", "dim7"):
        return t[0]
    if kind == "7" or kind == "" and after and (tones(after)[0] - t[0]) % 12 == 5:
        return t[1]
    return None


def shape(v, c, lead, under, low, sung, d):
    """What a position of the hand costs by itself. `under`: the pitch class of the bass; `low`: the bass notes under the chord, the first one first; `sung`: [(note of the flute, the part of the chord that it lasts, whether it sounds when the chord is struck)]"""
    t = tones(c)
    kind = c[2 if c[1:2] in ("#", "b") else 1 :]
    have = [x % 12 for x in v]
    all_ = {*have, under}
    s = 0.35 * abs(sum(v) / len(v) - 64) + 0.7 * max(0, v[-1] - 72) + (3 if len(v) == 2 else 0)
    if (
        kind != "5"
    ):  # what gives the chord its name is its third (or its fourth) and its seventh; the fifth may be left out
        s += 7 * (t[1] not in all_) + 2.5 * (t[0] not in all_)
        s += (2.5 if (t[2] - t[0]) % 12 != 7 else 0.7) * (t[2] not in all_)
        s += 4 * (len(t) > 3 and t[3] not in all_)
    twice = [x for x in {*have, under} if [*have, under].count(x) > 1]
    s += 9 * (lead in twice)
    s += 4 * (len(t) > 3 and t[3] in twice) + 4 * (kind == "sus4" and t[1] in twice)
    s += 1.5 * (kind == "" and under == t[1] and t[1] in twice)
    s += 0.6 * (len(have) - len(set(have)))
    s += 0.5 * sum(b - a < 3 for a, b in zip(v, v[1:]))
    if low:
        s += (6 if v[0] <= low[0] else 1.2 if v[0] - low[0] < 3 else 0) + 1.5 * (v[0] <= max(low))
        s += 0.8 * (v[0] < 55 and v[1] - v[0] < 5)  # muddy
    if sung:
        s += 0.9 * max(0, v[-1] - min(n for n, _, _ in sung))
    for n, part, first in sung:
        for x in v:
            if (n - x) % 12 in (1, 11):
                s += (3.5 if first else 1.8) * min(1, 2 * part) * min(1, 0.4 + float(d) * part)
            elif abs(n - x) == 2:
                s += 0.5 * part
    return s


def pairs(a, b):
    """Which note of one position goes to which of the next"""
    if len(a) == len(b):
        return list(zip(a, b))
    if len(a) > len(b):
        return [(min(a, key=lambda y: abs(x - y)), x) for x in b]
    return [(y, min(b, key=lambda x: abs(x - y))) for y in a]


def parallel(a, b, c, d):
    """Whether two voices that go from (a, c) to (b, d) keep a fifth or an octave: 2 if they move the same way, 1 if they part"""
    if a == b or c == d or (c - a) % 12 not in (0, 7) or (d - b) % 12 != (c - a) % 12:
        return 0
    return 2 if (b > a) == (d > c) else 1


def step_to(a, b, bass, tune, seventh):
    """What it costs to go from one position to the next. `bass` and `tune`: the notes of the bass and of the flute at each one, or None; `seventh`: the pitch class that has to come down"""
    two = pairs(a, b)
    s = 0.45 * sum(abs(x - y) for x, y in two) + 0.25 * abs(a[-1] - b[-1])
    for y, x in two:
        if bass:
            s += (0, 5, 16)[parallel(*bass, y, x)]
        if tune:
            s += (0, 0.5, 2.5)[parallel(*tune, y, x)]
        if seventh is not None and y % 12 == seventh and not 0 <= y - x <= 2:
            s += 1.2
    for i, (y, x) in enumerate(two):
        for z, w in two[i + 1 :]:
            s += (0, 2, 6)[parallel(y, x, z, w)]
    return s


def positions(c, low, sung):
    """Every way of taking the chord with two or three notes, near the middle of the keyboard. Always at least one: the hand never plays another chord"""
    t = set(tones(c))
    pool = [m for m in range(50, 80) if m % 12 in t]
    out = [v for k in (2, 3) for v in combinations(pool, k) if v[-1] - v[0] <= 12]
    room = [v for v in out if (not low or v[0] > low[0]) and (not sung or v[-1] <= max(66, sung))]
    return room or out


def held(bars):
    """The notes of the bass, those that are tied as one: [[quarter, how long, midi]]"""
    out, tie = [], False
    for n in (n for b in bars for n in b.notes if n.name):
        if tie and out[-1][2] == n.midi and abs(out[-1][0] + out[-1][1] - float(n.q)) < 1e-6:
            out[-1][1] += float(n.d)
        else:
            out.append([float(n.q), float(n.d), n.midi])
        tie = n.tie
    return out


def astray(piano, rows, step, bars1, bars2, beat):
    """Where the right hand of a finished piece is not on the chord that is written for that moment: [(quarter, the chord or "-", the notes that sound)]. `piano`: [[q, d, midi]], both hands"""
    left = Counter((round(q, 2), m) for q, _, m in held(bars2))
    hand = {}
    for q, _, m in piano:
        k = round(float(q), 2), m
        if left[k]:
            left[k] -= 1
        else:
            hand.setdefault(k[0], []).append(m)
    out = []
    for q, _, c in spans(rows, step, bars1, beat):
        v = hand.pop(round(float(q), 2), [])
        if len(v) < 2 or {m % 12 for m in v} - set(tones(c)):
            out.append((float(q), c, sorted(v)))
    return sorted(out + [(q, "-", sorted(v)) for q, v in hand.items()])


def realize(rows, step, bars1, bars2, beat, light=False):
    """Right hand: two or three notes of each chord, chosen for the whole line at once so that they move little, stay under the flute, keep apart from the bass (no fifths nor octaves in a row) and never double a leading note; "-" is silence. -> {instrument: [[q, d, midi]]}"""
    N1 = [n for b in bars1 for n in b.notes if n.name]
    N2 = [n for b in bars2 for n in b.notes if n.name]
    line = spans(rows, step, bars1, beat)
    best, trail, was = None, [], None
    for i, (q, d, c) in enumerate(line):
        over = [n for n in N1 if n.q < q + d and n.q + n.d > q]
        sung = [(n.midi, float((min(q + d, n.q + n.d) - max(q, n.q)) / d), n.q <= q) for n in over]
        low = [n.midi for n in N2 if n.q < q + d and n.q + n.d > q]
        first = low[0] if low else None
        tune = over[0].midi if over and over[0].q <= q else None
        after = next((x[2] for x in line[i + 1 :] if x[2] != c), None)
        lead, under = leading(c, after), None if first is None else first % 12
        cost = {
            v: shape(v, c, lead, under, low, sung, d)
            for v in positions(c, low, min((n for n, _, _ in sung), default=None))
        }
        some = sorted(cost, key=cost.get)[:36]
        if was is None:
            best = {v: cost[v] + 0.3 * sum(abs(x - y) for x, y in pairs((60, 64, 67), v)) for v in some}
            trail.append(dict.fromkeys(some))
        else:
            end, first_, tune_, c_ = was
            near = 1 if q - end < 1 else 0.3  # after a silence the ear has let go
            bass = None if None in (first, first_) else (first_, first)
            top = None if None in (tune, tune_) else (tune_, tune)
            t = tones(c_)
            seventh = t[3] if len(t) > 3 and c != c_ else None
            now, back = {}, {}
            for v in some:
                back[v], now[v] = min(
                    ((u, s + near * step_to(u, v, bass, top, seventh)) for u, s in best.items()),
                    key=lambda x: x[1],
                )
                now[v] += cost[v]
            best = now
            trail.append(back)
        was = q + d, first, tune, c
    hand = []
    if line:
        v = min(best, key=best.get)
        for (q, d, _), back in zip(reversed(line), reversed(trail)):
            hand.append((q, d, v))
            v = back[v]
        hand.reverse()
    piano = [[float(q), float(d) * (0.8 if light else 0.97), m] for q, d, v in hand for m in v]
    left = [[q, d * (0.75 if light and d <= 1 else 0.92), m] for q, d, m in held(bars2)]
    return {"piano": sorted(piano + [n[:] for n in left]), "vc": [n[:] for n in left]}


if __name__ == "__main__":
    from . import copied

    head, (one, two) = copied.read(HERE / f"{sys.argv[1]}.abc")
    step = F(sys.argv[2]) if sys.argv[2:] else F(1)
    f = HERE / f"{sys.argv[1]}.chords"
    assert not f.exists() or "-f" in sys.argv, (
        f"{f} exists: it may have been corrected by hand (-f writes it again)"
    )
    write(harmony(one, two, copied.sharps(head["K"]), step), step, f)
    print(f.read_text(encoding="utf-8"))
