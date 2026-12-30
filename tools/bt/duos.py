"""Duets for two flutes and studies for one, copied by hand from old editions (scores/abc, see copied.py). Nothing is recorded: the app plays the voices with its own flute.
python -m bt.duos [id ...]"""

import json
import re
import sys
from pathlib import Path

import numpy as np

from . import build, check, continuo, copied, duets, etudes, french, level, render, score, solos, voice
from .recipe import fingerprint

HERE = Path(__file__).resolve().parent.parent / "scores/abc"
LEAD = 0.6
KOEHLER = "Old edition in the public domain: 40 Progressive Duets op. 55 by Ernesto Köhler (Zimmermann, Leipzig), copied note by note for this app from the one in the Sibley Library (University of Rochester)."
LIST = [
    dict(
        id="echo-what-if",
        abc="echo-what-if",
        title="And What If…?",
        subtitle="For flute alone",
        composer="Echo",
        collection="Repertoire",
        key="D",
        bpm=126,
        beat=1.5,
        palette=("#1f4a4a", "#e08a4f", "#fdf0d0"),
        ambience="bubbles",
        rights="Work by Echo, under the CC0 licence. Echo is not a person: this music was composed by an artificial intelligence.",
        about="Three short notes and a little jump: “and what if…?”. Each question brings another one, higher up or in a key where nobody expected it, until, after a while of thinking it over with long, joined notes, one goes too far, falls all the way down and there is silence. Then it begins again, very low. Make every question sound like one, light at the end, and leave the last without an answer.",
    ),
    dict(
        id="koehler-andante",
        level=3,
        abc="koehler-55-10",
        title="Andante in C",
        subtitle="Duet No. 10, Op. 55",
        composer="Ernesto Köhler",
        bpm=80,
        palette=("#1c3b57", "#6fa3b8", "#ffe8bd"),
        ambience="petals",
        rights=KOEHLER,
        about="One voice sings and the other rocks it with broken chords. Learn both: in the second, keep the quavers even and free of accents.",
    ),
    dict(
        id="koehler-moderato",
        level=3,
        abc="koehler-55-11",
        title="Moderato con grazia",
        subtitle="Duet No. 11, Op. 55",
        composer="Ernesto Köhler",
        bpm=100,
        palette=("#3d2352", "#a06fb0", "#ffe3cf"),
        ambience="fireflies",
        rights=KOEHLER,
        about="The two flutes chase each other: what one plays, the other repeats eight bars later. Watch the short notes between rests, and the natural after the ritardando.",
    ),
    dict(
        id="koehler-cancion-alemana",
        level=3,
        abc="koehler-55-17",
        title="German song",
        subtitle="Duet No. 17, Op. 55",
        composer="Ernesto Köhler",
        bpm=112,
        palette=("#27503a", "#86ad6a", "#fff0c2"),
        ambience="petals",
        rights=KOEHLER,
        about="A folk tune with its variations, in waltz time. Halfway through the voices swap roles: the tune goes to the lower one and the other decorates above.",
    ),
    dict(
        id="mozart-non-piu-andrai",
        level=4,
        abc="koehler-55-18",
        title="Non più andrai",
        subtitle="The Marriage of Figaro, as a duet",
        composer="Wolfgang Amadeus Mozart",
        bpm=112,
        palette=("#5a1f28", "#c2714f", "#ffe9b8"),
        ambience="confetti",
        rights=KOEHLER,
        about="The aria in which Figaro packs young Cherubino off to war, arranged for two flutes by Köhler. March time: dotted rhythms well marked and light triplets.",
    ),
    dict(
        id="koehler-lamentoso",
        level=4,
        abc="koehler-55-22",
        title="Andantino lamentoso",
        subtitle="Duet No. 22, Op. 55",
        composer="Ernesto Köhler",
        bpm=78,
        beat=1.5,
        palette=("#101f3d", "#5b78b5", "#f8dcc0"),
        ambience="stars",
        rights=KOEHLER,
        about="The most expressive of the set. The first voice sighs two by two; in the middle section the second runs in semiquavers slurred in sixes. No rushing.",
    ),
    dict(
        id="chopin-mazurca-duo",
        level=4,
        abc="koehler-55-25",
        title="Mazurka",
        subtitle="Op. 7 No. 1, as a duet",
        composer="Frédéric Chopin",
        bpm=152,
        palette=("#4b2140", "#c9668a", "#ffe6c9"),
        ambience="petals",
        rights=KOEHLER,
        about="Chopin’s most famous mazurka for two flutes, in C major. Lively dotted rhythms, a light triplet and the weight on the second or third beat, as in the dance.",
    ),
]
LLEDO = "Work in the public domain. LilyPond edition by Llorenç Lledó, CC BY-SA 4.0, brought into this app."
TELEMANN = dict(composer="Georg Philipp Telemann", rights=LLEDO, collection="Solo flute")
# tempo: another speed from that bar on, counted as played
for n, key, look, moves in [
    (
        2,
        "A minor",
        dict(palette=("#26203f", "#8a6fa8", "#ffe2c4"), ambience="stars"),
        [
            (
                "Grave and Vivace",
                4,
                dict(bpm=54, tempo={12: 108}),
                "Eleven slow, free bars, like someone about to tell a story, and then a Vivace in two voices: your flute plays both the low one and the high one. Give each its own colour.",
            ),
            (
                "Adagio",
                4,
                dict(bpm=44),
                "Nine bars in C major, full of written-out ornaments. Count in quavers at first: the triplets and the fast notes should sound improvised, yet land on time.",
            ),
            (
                "Allegro",
                4,
                dict(bpm=88),
                "A dance with both its repeats. Look for the low notes that act as a bass and lean on them; keep everything else light.",
            ),
        ],
    ),
    (
        6,
        "D minor",
        dict(palette=("#3a1a1a", "#b0603f", "#ffe7bf"), ambience="petals"),
        [
            (
                "Dolce",
                4,
                dict(bpm=66),
                "The flute sings and accompanies itself: the low D is the bass, and the slurred quavers are the tune. Breathe after each bass note, never in the middle of a slur.",
            ),
            (
                "Allegro",
                5,
                dict(bpm=92),
                "A fugue for a single flute. The theme is the first six notes: each time it comes back, high or low, let it be recognised.",
            ),
            (
                "Spirituoso",
                3,
                dict(bpm=168, beat=2),
                "A rondo: the refrain always comes back the same, with three different walks in between. It is the way into these fantasias; start here.",
            ),
        ],
    ),
    (
        8,
        "E minor",
        dict(palette=("#132f3a", "#4f93a0", "#f6e6c2"), ambience="fireflies"),
        [
            (
                "Largo",
                5,
                dict(bpm=46),
                "Two voices answering each other in leaps. Practise only the low notes, then only the high ones, and put them together at the end. The bars marked piano are an echo.",
            ),
            (
                "Spirituoso",
                5,
                dict(bpm=120, beat=1.5),
                "A gigue, always in threes. The first two notes, short and firm, announce the theme each time it returns. Decide beforehand where you will breathe.",
            ),
            (
                "Allegro",
                4,
                dict(bpm=104),
                "A dance on the wrong foot: the accent falls where you do not expect it, on the second quaver. Count the three beats well and let the long note push.",
            ),
        ],
    ),
]:
    LIST += [
        dict(
            TELEMANN,
            **look,
            **how,
            id=f"telemann-fantasia-{n}-{k}",
            abc=f"telemann-fantasia-{n}-{k}",
            title=f"Fantasia No. {n} · {k}",
            subtitle=f"{key} · {name}",
            key="C" if (n, k) == (2, 2) else {2: "a", 6: "d", 8: "e"}[n],
            level=lvl,
            about=about,
        )
        for k, (name, lvl, how, about) in enumerate(moves, 1)
    ]
ANDERSEN = dict(
    composer="Joachim Andersen",
    collection="Studies",
    palette=("#1d3b34", "#6fa58c", "#fbeecb"),
    ambience="petals",
    rights="Old edition in the public domain: 18 Small Studies op. 41 by Joachim Andersen (Leichssenring, Hamburg), copied note by note for this app from the one in the Royal Danish Library.",
)
LIST += [
    dict(
        ANDERSEN,
        id=f"andersen-41-{n}",
        abc=f"andersen-41-{n:02}",
        title=f"Study No. {n}",
        subtitle=f"{key} · {name}",
        bpm=bpm,
        level=lvl,
        about=about,
    )
    for n, key, name, bpm, lvl, about in [
        (
            1,
            "C major",
            "Moderato",
            76,
            4,
            "Scales that rise like a sigh and come down in one go. Make all sixteen semiquavers sound alike; if some of them trip, lower the speed and then bring it back up five by five.",
        ),
        (
            3,
            "G major",
            "Andantino",
            80,
            4,
            "All in triplets, each under one wide arc. The bottom note is the bass: lean on it and let the top one come out by itself, without squeezing the lips.",
        ),
        (
            4,
            "E minor",
            "Allegro animato",
            126,
            4,
            "Four tongued notes and a slurred answer, over and over. It is for the tongue: short, light and always in the same place.",
        ),
        (
            8,
            "F sharp minor",
            "Allegretto",
            100,
            3,
            "Almost a song without words. Three sharps and many accidentals that pull from one note to the next: listen to where they want to go.",
        ),
    ]
]
BACH = dict(
    composer="Johann Sebastian Bach",
    collection="Solo flute",
    palette=("#3b2a1a", "#a98550", "#fff0d0"),
    ambience="fireflies",
    rights="Work in the public domain. Edition by Jacob Shapiro at Mutopia from the manuscript, CC0.",
)
LIST += [
    dict(
        BACH,
        id=f"bach-partita-{k}",
        abc=f"bach-1013-{k}",
        title=f"Partita in A minor · {k}",
        subtitle=f"BWV 1013 · {name}",
        key="a",
        bpm=bpm,
        level=lvl,
        about=about,
    )
    for k, name, bpm, lvl, about in [
        (
            1,
            "Allemande",
            72,
            5,
            "The great Baroque work for flute alone. There is not one place meant for breathing: pencil in your own before you start, always after a note of arrival.",
        ),
        (
            2,
            "Corrente",
            84,
            5,
            "It runs, as its name says, but in three. The leaps hide two or three voices: play only the first note of each group first, and you will hear the tune.",
        ),
        (
            3,
            "Sarabande",
            56,
            4,
            "The way into the partita: slow, noble and very singable. The second beat weighs more than the first. With the repeats, so you can decorate a little the second time.",
        ),
        (
            4,
            "Bourrée anglaise",
            80,
            5,
            "A dance with character to finish. Quavers detached, semiquavers light. Each phrase starts before the bar line: let that push be heard.",
        ),
    ]
]
LIST += [
    dict(
        id="quantz-capricho",
        abc="quantz-capricho",
        title="Capriccio in D",
        subtitle="For flute alone",
        composer="Johann Joachim Quantz",
        collection="Solo flute",
        bpm=84,
        level=5,
        palette=("#20304f", "#7f93c7", "#ffe9c0"),
        ambience="petals",
        rights="Work in the public domain. Edition by Björn Sothmann at Mutopia from the Copenhagen manuscript, CC BY-SA 4.0, brought into this app.",
        about="By Frederick the Great’s flute teacher. Scales and arpeggios in D major, the most comfortable key on the instrument: a luxury warm-up.",
    )
]
LIST += duets.LIST + french.LIST + etudes.LIST
LIST += [
    dict(
        TELEMANN,
        **look,
        **how,
        id=f"telemann-fantasia-{n}-{k}",
        abc=f"telemann-fantasia-{n}-{k}",
        title=f"Fantasia No. {n} · {k}",
        subtitle=f"{name} · {move}",
        key=key,
        level=lvl,
        about=about,
    )
    for n, name, key, look, moves in solos.FANTASIAS
    for k, (move, lvl, how, about) in enumerate(moves, 1)
]
LIST += [
    dict(
        ANDERSEN,
        **how,
        id=f"andersen-41-{n}",
        abc=f"andersen-41-{n:02}",
        title=f"Study No. {n}",
        subtitle=f"{key} · {name}",
        level=lvl,
        about=about,
    )
    for n, key, name, how, lvl, about in solos.STUDIES
]
FORCE = {
    "ppp": 0.22,
    "pp": 0.3,
    "p": 0.42,
    "mp": 0.52,
    "mf": 0.62,
    "f": 0.8,
    "ff": 0.95,
    "sf": 0.9,
    "fz": 0.9,
    "sfz": 0.95,
}


class Clock:
    """Steady, but slower where the score says so, longer on the fermatas and giving way at the end"""

    def __init__(self, o, voices, end):
        st = 0.05
        g = np.arange(0, end + st / 2, st)
        f = np.ones(len(g))
        marks = []
        bar = float(voices[0][-2].size)
        for v in voices:
            for b in v:
                for n in b.notes:
                    q = float(b.q + 0) + float(n.q - b.q)
                    for w in n.words:
                        if re.search(r"rit|rall|allarg", w):
                            marks.append((q, "slow"))
                        elif re.search(r"string|accel|incalz", w):
                            marks.append((q, "fast"))
                        elif re.search(r"a tempo|Tempo I\b|\bI tempo|istesso tempo", w):
                            marks.append((q, "back"))
        marks = sorted(set(marks))
        for n in o.get("tempo", {}):  # another speed also ends what was slowing down or hurrying
            n, into = n if isinstance(n, tuple) else (n, 0)
            marks.append((float(voices[0][n - 1].q) + into, "back"))
        marks = sorted(set(marks))
        stop = [q for q, k in marks if k == "back"]
        for q, k in marks:
            if k == "slow":
                to = min([x for x in stop if x > q] or [q + bar])
                i = (g >= q) & (g < to)
                f[i] = np.minimum(f[i], 1 - 0.32 * ((g[i] - q) / (to - q)) ** 0.8)
            elif k == "fast":  # until something else is said, or to the end
                to = min([x for x, y in marks if x > q and y != "fast"] or [end])
                i = (g >= q) & (g < to)
                f[i] = 1 + 0.15 * (g[i] - q) / (to - q)
        held = {
            (float(n.q), float(n.q + n.d)) for v in voices for b in v for n in b.notes if "fermata" in n.marks
        }
        last = (g > end - bar) & (f == 1)
        f[last] = 1 - 0.3 * (g[last] - end + bar) / bar
        for a, b in held:
            f[(g >= a - 1e-6) & (g < b - 1e-6)] *= 0.5 if b - a < 2 else 0.7
        bpm = np.full(len(g), float(o["bpm"]))
        was = 0
        for n, x in o.get("tempo", {}).items():  # a bar, or (bar, quarters into it)
            n, into = n if isinstance(n, tuple) else (n, 0)
            new = float(voices[0][n - 1].q) + into
            bpm[g >= new - 1e-6] = x
            wide = min(bar, (new - was) / 2)
            near = (g >= new - wide) & (g < new - 1e-6)
            f[near] = np.minimum(f[near], 1 - 0.25 * (g[near] - new + wide) / wide)
            was = new
        self.g, self.t = g, LEAD + np.r_[0, np.cumsum(st * 60 / (bpm * f)[:-1])]

    def __call__(self, q):
        return float(np.interp(q, self.g, self.t))


def shaken(q, d, note, other, wide, times):
    """A short ornament: `times` quick notes, `wide` quarters each, that end on the note itself. -> [[quarter, length, midi]]"""
    wide = min(wide, d / (times + 1))
    run = [other if (times - 1 - j) % 2 else note for j in range(times)]
    return [[q + j * wide, wide, m] for j, m in enumerate(run[:-1])] + [
        [q + (times - 1) * wide, d - (times - 1) * wide, note]
    ]


def performed(bars, sec, beat, sh, above=False):
    """-> the notes of the score [q, d, midi, strength], ties joined, and the same as they are played, with their ornaments, staccatos and breaths. `sh`: sharps in the key; `above`: the trills begin on the note above, as in the French and the Italian baroque"""
    N = [n for b in bars for n in b.notes]
    over = copied.trills(bars, sh)
    round_ = copied.turns(bars, sh)
    start = {id(n): float(b.q) for b in bars for n in b.notes}
    out, sung = [], []
    force, hair, slurs, tied = FORCE["mf"], None, 0, False
    ends = {}
    for i, n in enumerate(N):  # where each hairpin finishes
        if any(w in ("<(", ">(") for w in n.words):
            ends[i] = next(
                (float(m.q) for m in N[i + 1 :] if any(w in ("<)", ">)") for w in m.words)), float(n.q) + 2
            )
    base = force
    rnd = np.random.default_rng(5)
    for i, n in enumerate(N):
        q, d = float(n.q), float(n.d)
        for w in n.words:
            if w in FORCE:
                base = force = FORCE[w]
                hair = None
            elif w in ("<(", ">("):
                hair = (q, ends[i], force, force * (1.4 if w[0] == "<" else 0.68))
            elif re.search("dim", w):
                hair = (q, q + 6, force, force * 0.7)
        if hair:
            a, b, x, y = hair
            force = x + (y - x) * min(1, max(0, (q - a) / max(0.1, b - a)))
            hair = hair if q < b + 4 else None
        elif abs(force - base) > 0.01:
            force += (base - force) * 0.15  # after a swell, back to where it was
        slurs += n.opens
        if n.name:
            inside = slurs - n.closes > 0 and "breath" not in n.marks
            if tied:
                out[-1][1] += d
                sung[-1][1] += d
            else:
                x = q - start[id(n)]
                g = (
                    force
                    * (1.07 if x < 0.01 else 1.02 if x % beat < 0.01 else 0.97)
                    * (1.22 if {"accent", "marcato"} & set(n.marks) else 1)
                    * (1 + 0.004 * (n.midi - 76))
                    * (1 + 0.03 * rnd.standard_normal())
                    * (1 if n.d > 0.3 else 0.94)
                )
                if n.lean and n.grace:  # they take half of the note, which is what Verovio shows
                    w = d / 2 / len(n.grace)
                    s = min(float(n.lean), w)
                    for j, y in enumerate(n.grace):
                        out.append([q + j * w, w, PCS(y), g])
                        sung.append([q + j * s, s, PCS(y), g * 1.04])
                    out.append([q + d / 2, d / 2, n.midi, g])
                    q, d, g = q + s * len(n.grace), d - s * len(n.grace), g * 0.92
                else:
                    out.append([q, d, n.midi, g])
                long = d
                if {"staccato", "wedge"} & set(n.marks):
                    long = min(d * 0.5, 0.5)
                elif not inside and not n.tie:
                    long = d * 0.9
                if "breath" in n.marks and not n.tie:  # the air comes out of this note, never out of the next
                    long = min(long, max(d * 0.5, d - 0.22 * d / (sec(q + d) - sec(q))))
                for j, y in enumerate(
                    [] if n.lean else n.grace
                ):  # just before the beat, taken from the note before
                    w = 0.085 / (sec(q) - sec(q - 0.25) if q >= 0.25 else 0.15) * 0.25
                    m = PCS(y)
                    a = q - w * (len(n.grace) - j)
                    if a < 0:
                        continue
                    if sung and sung[-1][0] + sung[-1][1] > a:
                        sung[-1][1] = max(0.03, a - sung[-1][0])
                    sung.append([a, w, m, g * 0.8])
                if "trill" in n.marks:  # from the note itself, about twelve a second, resting on the note
                    up = n.midi + over[id(n)][0]
                    least = 2 if above and sec(q + d) - sec(q) < 0.28 else 4
                    w = d / max(least, round((sec(q + d) - sec(q)) * 11 / 2) * 2)
                    c = round(d / w)
                    for j in range(c - 1):
                        sung.append(
                            [q + j * w, w, up if j % 2 != above else n.midi, g * (0.95 if j % 2 else 1)]
                        )
                    sung.append([q + (c - 1) * w, d - (c - 1) * w, n.midi, g])
                elif {"prall", "mordent"} & set(n.marks):  # a bite of a trill, on the beat
                    low = "mordent" in n.marks
                    fast = 0.075 * d / (sec(q + d) - sec(q))
                    room = sec(q + d) - sec(q)
                    times = 3 if low or not above else 4 if room > 0.4 else 2
                    other = n.midi + over[id(n)][0] * (-1 if low else 1)
                    sung += [[*x, g] for x in shaken(q, long, n.midi, other, fast, times)]
                else:
                    sung.append([q, long, n.midi, g])
                if "turn" in n.marks:  # at the end of the note, leaning on the next one
                    up, low = round_[id(n)]
                    w = min(d / 6, 0.12 / (sec(q + d) - sec(q)) * d)
                    m = n.midi
                    tail = [m + up, m, m - low, m]
                    if not n.tie and i + 1 < len(N) and N[i + 1].name and N[i + 1].midi == m:
                        tail.pop()  # the next note is the last of the turn
                    sung[-1][1] = d - w * len(tail)
                    sung += [[q + d - w * (len(tail) - j), w, y, g * 0.9] for j, y in enumerate(tail)]
                if n.after:
                    w = 0.085 / (sec(q + d) - sec(q + d - 0.25)) * 0.25
                    a = q + d - w * len(n.after)
                    while len(sung) > 1 and sung[-1][0] >= a:
                        sung.pop()
                    sung[-1][1] = min(sung[-1][1], a - sung[-1][0])
                    sung += [[a + w * j, w, PCS(y), g * 0.85] for j, y in enumerate(n.after)]
            tied = n.tie
        else:
            tied = False
        slurs = max(0, slurs - n.closes)

    def r(L):
        return [[round(a, 4), round(b, 4), m, round(float(g), 3)] for a, b, m, g in L]

    return r(out), r(sung)


def PCS(y):
    return copied.PC[y[0]] + y[1] + 12 * (y[2] + 1)


def one(o):
    head, voices = copied.read(HERE / f"{o['abc']}.abc")
    bad = copied.faults(voices)
    assert not bad, bad
    voices = [continuo.laid(v) for v in voices]
    d = build.OUT / o["id"]
    d.mkdir(parents=True, exist_ok=True)
    num, den = map(int, head["M"].split("/"))
    sh = copied.sharps(head["K"])
    end = float(max(b.q + sum(n.d for n in b.notes) for b in voices[0]))
    sec = Clock(o, voices, end)
    key = o.get("key") or key_of(voices, sh)
    beat = o.get("beat", 1)
    parts = []
    for k, bars in enumerate(voices):
        f = d / ("score2.musicxml" if k else "score.musicxml")
        copied.musicxml(head, bars, f, "Flute" + (f" {k + 1}" if len(voices) > 1 else ""))
        solo, sung = performed(bars, sec, beat, sh, o.get("above", False))
        seen, last, drawn = score.verify(f)
        same(
            o["id"],
            seen,
            solo,
            sum(len(n.after) + (0 if n.lean else len(n.grace)) for b in bars for n in b.notes),
        )
        assert abs(last - end) < 1e-3 and len(drawn) == len(bars), (
            f"{o['id']}: drawn {last} quarters in {len(drawn)} bars, written {end} in {len(bars)}"
        )
        parts.append((solo, sung))
    long = sec(end) + 2.4
    y = [voice.live(s, sec, long) for _, s in parts]
    g = 10 ** ((-21 - render.level(sum(y)[:, None])) / 20)  # as loud as the rest of the catalogue
    for p in parts:
        for L in p:
            for n in L:
                n[3] = round(n[3] * g, 3)
    q = np.arange(0, end + 1e-6, 0.25)
    lvl, why, pts, rng = level.grade([n[:3] for n in parts[0][0]], sec, key)
    solo = parts[0][0]
    meta = dict(
        id=o["id"],
        title=o["title"],
        subtitle=o["subtitle"].replace("{key}", score.keyname(key)),
        composer=o["composer"],
        collection=o.get("collection", "Flute duets" if len(voices) > 1 else "Studies"),
        kids=o.get("kids", False),
        level=o.get("level") or lvl,
        bpm=o["bpm"],
        meter=[num, den],
        beat=beat,
        swing=False,
        key=key,
        bars=len(voices[0]),
        duration=round(long, 2),
        instrument="Flute",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=o["rights"],
        credits="Sounds: Cams Flute (Campbell Barton).",
        parts=[],
        band=[],
        recipe=recipe(o),
        reasons=why,
        points=pts,
        range=rng,
        keyName=score.keyname(key),
        end=end,
        map={"q": [round(float(x), 3) for x in q], "t": [round(sec(x), 4) for x in q]},
        solo=solo,
        played=[s for _, s in parts],
        **({"second": parts[1][0], "duo": True} if len(voices) > 1 else {"alone": True}),
    )
    (d / "piece.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    build.sample(d, sum(y), None, solo, sec)
    return f"{o['id']:26} level {lvl} ({pts}) {long:.0f}s {len(voices[0])} bars {score.keyname(key)} {sum(f.stat().st_size for f in d.iterdir()) / 1e3:.0f} KB  {'; '.join(why)}"


def same(id, seen, mine, tiny):
    """What Verovio draws is what was copied: every note at its moment, and beyond them only the second halves of the ties and the ornaments"""
    want = {(round(q, 2), m) for q, _, m, _ in mine}
    seen = check.on_time(seen, mine)
    got = {(round(q, 2), m) for q, _, m in seen}
    more = [
        x
        for x in seen
        if (round(x[0], 2), x[2]) not in want
        and not any(q < x[0] < q + d and m == x[2] for q, d, m, _ in mine)
    ]
    assert want <= got and len(more) <= tiny and all(d < 0.1 for _, d, _ in more), (
        f"{id}: not drawn {sorted(want - got)[:5]}, too many {more[:5]}"
    )


def key_of(voices, sh):
    """Major or minor: what the piece ends on, in its lowest voice"""
    low = [n for b in voices[-1] for n in b.notes if n.name][-1]
    major = "Gb Db Ab Eb Bb F C G D A E B F#".split()[sh + 6]
    minor = "eb bb f c g d a e b f# c# g# d#".split()[sh + 6]
    k = minor if low.midi % 12 == (sh * 7 + 9) % 12 else major
    return k[0] + k[1:].replace("b", "-")  # the first b of B minor is its name


def recipe(o):
    return fingerprint(o, ("copied.py", "duos.py"), (HERE / f"{o['abc']}.abc",), "d")


if __name__ == "__main__":
    from .firsts import DUOS

    sys.stdout.reconfigure(encoding="utf-8")
    LIST += DUOS
    for o in LIST:
        if len(sys.argv) < 2 or o["id"] in sys.argv[1:]:
            print(one(o), flush=True)
    build.index()
    sys.exit(check.main(sys.argv[1:] or [o["id"] for o in LIST]))
