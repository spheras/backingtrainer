"""A keyboard part for the baroque sonatas, which were written for flute and bass and left the rest to the player.
`harmony` works out the chords from the two voices; what it proposes is kept in scores/abc/*.chords to be corrected by hand. `realize` plays them.
  python -m bt.continuo NAME [STEP]        proposes the chords of scores/abc/NAME.abc (STEP: quarters between changes)"""

import math
import sys
from fractions import Fraction as F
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
            b.notes[0].words = [
                f"^Rep. {max(1, order.index(i) + 1 - up)}–{order.index(order[j]) + 1 - up}",
                *b.notes[0].words,
            ]
        b.q = q
        q += sum(n.d for n in b.notes)
        last = k + 1 == len(order)
        b.end = (
            "end"
            if last
            else "double"
            if order[k + 1] != i + 1
            else ""
            if b.end in ("repeat", "end")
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
    return [(r + x) % 12 for x in (KIND | DELAY)[name[i:]]]


def realize(rows, step, bars1, bars2, beat, light=False):
    """Right hand: three notes that move as little as they can, never above the flute, struck again on the strong beats; "-" is silence. -> {instrument: [[q, d, midi]]}"""
    N1 = [n for b in bars1 for n in b.notes if n.name]
    spans = []
    for b, row in zip(bars1, rows):
        long = sum(n.d for n in b.notes)
        assert len(row) == math.ceil(long / step), f"bar at {b.q}: {row}"
        for k, c in enumerate(row):
            if c == "-":  # the bass rests and the hand with it
                continue
            q = b.q + k * step
            d = min(step, long - k * step)
            if spans and spans[-1][2] == c and k * step % beat and spans[-1][0] + spans[-1][1] == q:
                spans[-1][1] += d
            else:
                spans.append([q, d, c])
    hand, prev = [], (60, 64, 67)
    for q, d, c in spans:
        if c == "-":
            continue
        sung = [n.midi for n in N1 if n.q < q + d and n.q + n.d > q]
        low = [n.midi for b in bars2 for n in b.notes if n.name and n.q < q + d and n.q + n.d > q]
        t = tones(c)
        under = (low[0] % 12) if low else None
        top = min(76, (min(sung) if sung else 79) + 2)
        lead = {(tones(c)[0] + 4) % 12} if "7" in c and "m" not in c else set()
        want = [x for x in t if x != under or len(t) < 4 and x != (tones(c)[1])]
        pool = [
            m
            for m in range(
                max(52, (max(low) if low else 48) + 2 if (max(low) if low else 48) < 60 else 55),
                max(66, top) + 1,
            )
            if m % 12 in t
        ]
        best = None
        for i, a in enumerate(pool):
            for j in range(i + 1, len(pool)):
                for z in pool[j + 1 :]:
                    v = (a, pool[j], z)
                    if z - a > 13 or len({x % 12 for x in v}) < 3:
                        continue
                    have = {x % 12 for x in v}
                    s = (
                        sum(abs(x - y) for x, y in zip(v, prev)) * 0.5
                        + abs(sum(v) / 3 - 64) * 0.35
                        + 2.5 * len([x for x in want if x not in have])
                        + (2 if under in lead and under in have else 0)
                        + (1 if any(abs(x - m) in (1, 2) for x in v for m in sung) else 0)
                    )
                    if under is not None:
                        s += 6 * sum(
                            1
                            for x, y in zip(v, prev)
                            if x != y
                            and realize.low is not None
                            and (x - low[0]) % 12 in (0, 7)
                            and (y - realize.low) % 12 == (x - low[0]) % 12
                            and (x > y) == (low[0] > realize.low)
                        )  # no parallel fifths or octaves with the bass
                    if best is None or s < best[0]:
                        best = (s, v)
        v = best[1] if best else prev
        hand.append((q, d, v))
        prev = v
        realize.low = low[0] if low else None
    realize.low = None
    piano = [[float(q), float(d) * (0.8 if light else 0.97), m] for q, d, v in hand for m in v]
    bass = [[float(n.q), float(n.d), n.midi, n.tie] for b in bars2 for n in b.notes if n.name]
    joined = []
    for q, d, m, tie in bass:
        if joined and joined[-1][3] and joined[-1][2] == m and abs(joined[-1][0] + joined[-1][1] - q) < 1e-6:
            joined[-1][1] += d
            joined[-1][3] = tie
        else:
            joined.append([q, d, m, tie])
    left = [[q, d * (0.75 if light and d <= 1 else 0.92), m] for q, d, m, _ in joined]
    return {"piano": sorted(piano + [n[:] for n in left]), "vc": [n[:] for n in left]}


realize.low = None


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
