"""What each hand of a reduction plays, voice by voice, to hand it over to the instruments it was written for (bt/reband.py).

An arrangement for piano keeps, in `scores/abc/ID.band`, the voices of the strings that it was taken from: `rh & ...` is often the second violins and the violas.
    h = Hands(p)                          # p, what `write(s, p)` is given
    s.add("violins", h("rh", 0))          # the first voice of the right hand, with the loudness that is written in the print
    s.add("violas", line(h("rh"), -1))    # of its chords, the lowest note
Notes are those of `Song.add`: [quarter, quarters, midi, marks, strength at the beginning, at the end]."""

import numpy as np

from . import continuo, copied, recital
from .band import DYNAMICS


class Hands:
    def __init__(h, p):
        here = recital.HERE
        raw = copied.read(here / f"{p.id}.abc")[1][0]
        staves = recital.read(here / f"{p.id}.band")[1]
        order, bars = copied.unfold(raw), continuo.laid(raw)
        h.starts = [float(b.q) for b in bars]
        h.bar = p.bar
        h.end = p.end
        h.staves, marks = recital.spread(staves, order, bars)
        marks = marks + [(float(n.q), w) for b in bars for n in b.notes for w in n.words]
        loud, h.hits = recital.swell(marks, h.end)
        x, y = zip(*sorted((v, DYNAMICS[k]) for k, v in recital.FORCE.items() if k in DYNAMICS))
        h.loud = lambda q: float(np.interp(loud(q), x, y))

    def at(h, k):
        """The quarter where the written bar `k` begins (the first is 0)"""
        return h.starts[k] if k < len(h.starts) else h.end

    def where(h, k):
        """The same, as `Song.play` counts: in bars that all last the same"""
        return h.at(k) / h.bar

    def __call__(h, stave, layer=None, a=0, b=10**6, level=1.0):
        """What a hand plays from the written bar `a` to `b`. layer: one of its voices; level: how much of the written strength"""
        return [
            [float(n[0]), float(n[1]), n[2], "." if "." in n[5] else "", *(min(1, h.loud(float(x)) * level) for x in (n[0], n[0] + n[1]))]
            for n in sorted(h.staves[stave], key=lambda n: (n[0], n[2]))
            if (layer is None or n[3].layer == layer) and h.at(a) - 1e-6 <= n[0] < h.at(b) - 1e-6
        ]  # fmt: skip


def moments(notes):
    out = {}
    for n in notes:
        out.setdefault(round(n[0], 4), []).append(n)
    return [sorted(v, key=lambda n: n[2]) for _, v in sorted(out.items())]


def line(notes, *which):
    """Of each chord, its note number `which`: 0 the lowest, 1 the next, -1 the highest; where there are fewer, the nearest"""
    out = []
    for v in moments(notes):
        seen = {max(-len(v), min(len(v) - 1, k)) % len(v) for k in which}
        out += [list(v[k]) for k in sorted(seen)]
    return out


def held(notes, most=4.0):
    """Each chord lasts until the next one: what is struck in the reduction was held by who bowed or blew it"""
    v = moments(notes)
    out = []
    for now, after in zip(v, [*v[1:], None]):
        for n in now:
            d = min(most, after[0][0] - n[0]) if after else n[1]
            out.append([n[0], max(d, n[1]), n[2], "", *n[4:]])
    return out


def gathered(notes, size, end=None):
    """A broken chord, whole: what sounds in each stretch of `size` quarters"""
    out = {}
    for n in notes:
        k = int((n[0] + 1e-6) // size)
        out.setdefault(k, {}).setdefault(n[2], n)
    return [
        [k * size, size if end is None else min(size, end - k * size), m, "", *n[4:]]
        for k, v in sorted(out.items())
        for m, n in sorted(v.items())
    ]


def within(notes, lo, hi):
    """Whoever cannot go so low or so high plays it an octave away"""
    out = {}
    for n in notes:
        m = n[2]
        while m < lo:
            m += 12
        while m > hi:
            m -= 12
        out.setdefault((n[0], m), [n[0], n[1], m, *n[3:]])
    return list(out.values())


def marked(notes, mark):
    return [[*n[:3], mark, *n[4:]] for n in notes]


def moved(notes, by):
    return [[*n[:2], n[2] + by, *n[3:]] for n in notes]


def sounding(notes, size, end):
    """What is sounding at the beginning of each stretch of `size` quarters, for who says the chord and lets it ring"""
    return [
        [k * size, size, n[2], "", *n[4:]]
        for k in range(int(end // size))
        for n in notes
        if n[0] - 1e-6 <= k * size < n[0] + n[1] - 1e-6
    ]


def gently(s, *who, rest=0.9):
    """Who holds its notes comes in from almost nothing after a silence of `rest` quarters"""
    for (k, _), notes in s.parts.items():
        if k not in who:
            continue
        end = -9.0
        for i, n in sorted(enumerate(notes), key=lambda x: x[1][0]):
            if n[0] - end > rest and n[1] >= 0.9:
                notes[i] = (*n[:4], n[4] * 0.4, n[5])
            end = max(end, n[0] + n[1])


def besides(p, notes):
    """Without what the flute plays at the same moment: a reduction for two hands doubles the tune, and a band does not"""
    tune = {(round(n[0], 2), n[2] % 12) for n in p.notes()}
    return [n for n in notes if (round(n[0], 2), n[2] % 12) not in tune]


def alone(notes, yes=True):
    """Where one note is struck by itself, which is a voice that speaks; or where it is not (yes=False), which are chords"""
    return [n for v in moments(notes) if (len(v) == 1) == yes for n in v]


def brief(notes, most=0.5):
    """Short ones: nobody holds them longer than `most` quarters"""
    return [[n[0], min(most, n[1]), n[2], ".", *n[4:]] for n in notes]


def pad(notes, size, low, voices=3):
    """The harmony of a broken chord, close together from `low` upwards: what the strings hold while a harp breaks it"""
    out = []
    for k in sorted({int((n[0] + 1e-6) // size) for n in notes}):
        here = [n for n in notes if int((n[0] + 1e-6) // size) == k]
        weight = {}
        for n in here:
            weight[n[2] % 12] = weight.get(n[2] % 12, 0) + n[1]
        best = sorted(weight, key=weight.get, reverse=True)[:voices]
        out += [[k * size, size, low + (c - low) % 12, "", *here[0][4:]] for c in best]
    return sorted(out)


def steady(notes, least=0.45):
    """A line without its quickest notes, which some instruments cannot say: the one before lasts until the next that stays"""
    out = []
    for n in sorted(notes):
        if n[1] < least and out and n[0] - out[-1][0] < 4:
            out[-1][1] = max(out[-1][1], n[0] + n[1] - out[-1][0])
        elif n[1] >= least:
            out.append(list(n))
    return out
