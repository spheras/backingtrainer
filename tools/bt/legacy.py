"""python -m bt.legacy <folder with the 2017 catalogue> [id ...]
Brings pieces of the first BackingTrainer (solo in MusicXML + accompaniment in MIDI) and plays them with the new instruments."""

import copy
import re
import sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mido
import numpy as np
import soundfile as sf

from . import build, check, render, score, tidy
from .music import Piece
from .music import Section as S

MM = "Transcribed by Mike Magatagan."
BACH = "Johann Sebastian Bach"
MINE = "Work under copyright: for personal use only, not published."  # `private`: tools/publish.py leaves these out

# n: number in the old catalogue; tracks: MIDI track -> instrument; mp3: recorded accompaniment instead of tracks
# alone: a piece for one, without accompaniment
# order: bars of the score (first, last) in the order in which the accompaniment plays them; at: quarter of the MIDI where it starts (movements)
OLD = [
    dict(
        n="00001",
        id="mozart-andante",
        title="Andante in C",
        subtitle="K. 315",
        composer="Wolfgang Amadeus Mozart",
        key="C",
        tracks={1: "piano", 2: "piano"},
        palette=("#174a3a", "#7a9b57", "#ffe9b0"),
        ambience="petals",
        about="Written for flute and orchestra around 1778. Here the piano accompanies you, and the work is complete.",
    ),
    dict(
        n="00006",
        id="faure-sicilienne",
        by=MM,
        title="Sicilienne",
        subtitle="Op. 78",
        composer="Gabriel Fauré",
        key="g",
        tracks={1: "piano", 2: "piano"},
        palette=("#12343b", "#2c7a7b", "#ffd9a0"),
        ambience="fireflies",
        beat=1.5,
        about="A dance that sways, from the music for Pelléas et Mélisande. Essential flute repertoire.",
    ),
    dict(
        n="00007",
        id="massenet-meditation",
        by=MM,
        title="Meditation from Thaïs",
        subtitle="Opera Thaïs, 1894",
        composer="Jules Massenet",
        key="D",
        tracks={1: "piano", 2: "piano"},
        palette=("#5b2a4a", "#c86b7a", "#ffe0b0"),
        ambience="petals",
        about="The violin solo from the opera, which flautists soon made their own. Very long phrases and soft high notes.",
    ),
    dict(
        n="00008",
        id="chopin-nocturno",
        by=MM,
        title="Nocturne",
        subtitle="Op. 9 No. 2",
        composer="Frédéric Chopin",
        key="E-",
        tracks={2: "harp", 3: "harp"},
        palette=("#0b1f3a", "#4a5fa8", "#ffe3a3"),
        ambience="stars",
        beat=1.5,
        about="Chopin’s best-known nocturne, with the harp in the piano’s place. The ornaments are yours: take your time.",
    ),
    dict(
        n="00010",
        id="pequenos-cisnes",
        title="Dance of the Little Swans",
        subtitle="Swan Lake",
        composer="Pyotr Ilyich Tchaikovsky",
        key="g",
        tracks={1: "pvln", 2: "pvla"},
        palette=("#2b2050", "#7a8fd4", "#ffe9f0"),
        ambience="bubbles",
        about="Four dancers holding hands. Short, even tonguing, and no rushing.",
    ),
    dict(
        n="00012",
        id="lago-cisnes",
        title="Swan Lake",
        subtitle="Scene, Act II",
        composer="Pyotr Ilyich Tchaikovsky",
        key="b",
        tracks={1: "harp", 2: "harp"},
        palette=("#0b3350", "#3d7fa6", "#fff0c8"),
        ambience="snow",
        about="The whole scene by the lake, with its orchestra. You have the tune of the oboe, over a harp and bows that tremble; when it comes back the horns are behind you, and after the storm you go down the stairs with everybody.",
    ),
    dict(
        n="00002",
        id="rosalina",
        title="Rosalina’s Observatory",
        subtitle="Super Mario Galaxy",
        composer="Koji Kondo and Mahito Yokota",
        key="D",
        tracks={1: "harp"},
        palette=("#131a4a", "#5a6fd0", "#ffe9b8"),
        ambience="stars",
        private=True,
        order=[(0, 23), (8, 39), (8, 23)],
        about="The observatory waltz, with the harp taking the second flute’s part.",
    ),
    dict(
        n="00003",
        id="flauta-para-hugo",
        title="Flute for Hugo",
        subtitle="Waltz",
        composer="José Amuedo",
        key="C",
        tracks={},
        alone=True,
        sig=(3, 4),
        palette=("#0f3d4c", "#3aa0a0", "#ffe2a8"),
        ambience="fireflies",
        order=[(0, 61), (51, 56), (62, 104), (34, 56), (62, 64), (105, 142)],
        rights="Work by José Amuedo, under the CC BY-SA licence.",
        about="A waltz written for solo flute. At the end it changes to four-four: don’t get caught out.",
    ),
    dict(
        n="00004",
        id="married-life",
        title="Married Life",
        subtitle="Up",
        composer="Michael Giacchino",
        key="F",
        tracks={1: "piano", 2: "piano"},
        palette=("#2c3f6b", "#e58a5b", "#fff0c4"),
        ambience="petals",
        private=True,
        about="The waltz from the film Up, with piano.",
    ),
    dict(
        n="00005",
        id="minueto-duo",
        title="Minuet in F",
        subtitle="In two voices",
        composer="Christian Petzold",
        key="F",
        tracks={1: "clar"},
        palette=("#4a2f1b", "#b98b4e", "#fff0cf"),
        ambience="petals",
        order=[(0, 15), (0, 15), (16, 31), (16, 31)],
        about="The minuet from Anna Magdalena Bach’s notebook as a duet: you take the tune and the clarinet the bass. With its repeats.",
    ),
    dict(
        n="00009",
        id="vals-adios",
        title="Farewell Waltz",
        subtitle="Op. 69 No. 1",
        composer="Frédéric Chopin",
        key="A-",
        tracks={1: "piano", 2: "piano"},
        palette=("#3a1f3d", "#a5678e", "#ffe6d0"),
        ambience="petals",
        by=MM,
        order=[(0, 64), (33, 63), (65, 129)],
        about="A wistful waltz that Chopin gave as a parting gift. Keep the ornaments light and unhurried.",
    ),
    dict(
        n="00011",
        id="aus-liebe",
        title="Aus Liebe",
        subtitle="St Matthew Passion, No. 49",
        composer=BACH,
        key="a",
        tracks={2: "harp", 3: "harp"},
        palette=("#1c2b3a", "#5f8191", "#f6e7c8"),
        ambience="fireflies",
        by=MM,
        about="One of the most beautiful arias with flute ever written. Very long phrases over an accompaniment that barely touches the ground.",
    ),
    dict(
        n="00013",
        id="agua-de-beber",
        title="Água de beber",
        subtitle="Bossa nova",
        composer="Antônio Carlos Jobim",
        key="b",
        mp3=True,
        first=0.075,
        tracks={},
        palette=("#0c4a4a", "#e0a03c", "#fff1c9"),
        ambience="fireflies",
        private=True,
        about="The bossa nova classic, with the backing recording from the old catalogue.",
    ),
    dict(
        n="00014",
        id="ave-maria",
        title="Ave Maria",
        subtitle="Op. 52 No. 6",
        composer="Franz Schubert",
        key="B",
        tracks={1: "piano", 2: "piano"},
        palette=("#1b2a55", "#7c8fd0", "#fff0cc"),
        ambience="stars",
        by=MM,
        order=[(0, 29), (4, 32)],
        about="Long notes over the piano’s constant arpeggio. It is all in the air and the sound.",
    ),
    dict(
        n="00015",
        id="fuga-mi-menor",
        title="Fugue in E minor",
        subtitle="BWV 962",
        composer="Attributed to J. S. Bach",
        key="e",
        tracks={1: "piano", 2: "piano"},
        palette=("#22301f", "#6f8f5a", "#f4ecc8"),
        ambience="fireflies",
        by=MM,
        about="In three voices: you take one and the piano the other two. When the theme enters in another voice, make room for it.",
    ),
    dict(
        n="00016",
        id="fuga-fa-sostenido",
        title="Fugue in F sharp minor",
        subtitle="BWV 859",
        composer=BACH,
        key="f#",
        tracks={1: "clar", 2: "horn", 3: "fag"},
        palette=("#2b1d33", "#7b5c8f", "#f3e3cf"),
        ambience="snow",
        by=MM,
        about="From the first book of The Well-Tempered Clavier, in four voices. The flute comes in last: count your rests carefully.",
    ),
    dict(
        n="00017",
        id="fuga-sol-menor",
        title="Fugue in G minor",
        subtitle="BWV 1000",
        composer=BACH,
        key="g",
        tracks={1: "harp", 2: "harp"},
        palette=("#3a1d1d", "#a5583f", "#ffe7c2"),
        ambience="fireflies",
        by=MM,
        about="Written for the lute, here played by a harp, and very demanding: many repeated notes and few places to breathe.",
    ),
    *[
        dict(
            n="00018",
            id=f"concierto-sol-{k}",
            title=f"Concerto in G · {k}",
            subtitle=f"BWV 986 · {name}",
            composer=BACH,
            key="G",
            tracks={1: "harp"},
            palette=("#17414a", "#4f9a8c", "#fff0bf"),
            ambience="petals",
            by=MM,
            at=at,
            mov=(at, to),
            sig=sig,
            beat=beat,
            again=again,
            about=about,
        )
        for k, name, at, to, sig, beat, again, about in [
            (
                1,
                "Allegro",
                0,
                200,
                (4, 4),
                1,
                None,
                "A concerto for strings that Bach arranged to play alone at the keyboard. Here it goes back to the strings: the harpsichord keeps his left hand, and everybody comes in when the tune returns. Be proud there, and light in between.",
            ),
            (
                2,
                "Adagio",
                200,
                240,
                (4, 4),
                1,
                None,
                "The slow movement, very brief, over rolled chords that the strings hold: time to make every note sing.",
            ),
            (
                3,
                "Allegro",
                240,
                372,
                (12, 8),
                1.5,
                (240, 280.5, 282),
                "The finale, a jig: three notes to a beat and no rushing.",
            ),
        ]
    ],
    *[
        dict(
            n="00019",
            id=f"sonata-la-{k}",
            title=f"Sonata in A · {k}",
            subtitle=f"BWV 1015 · {name}",
            composer=BACH,
            key=key,
            tracks={1: "piano", 2: "piano"},
            palette=("#4a2a12", "#c08a3e", "#fff1cc"),
            ambience="petals",
            by=MM,
            at=at,
            mov=(at, to),
            sig=sig,
            beat=beat,
            again=again,
            about=about,
        )
        for k, name, key, at, to, sig, beat, again, about in [
            (
                1,
                "Andante",
                "A",
                0,
                114,
                (6, 8),
                1.5,
                None,
                "A quiet conversation between the flute and the pianist’s two hands.",
            ),
            (
                2,
                "Allegro assai",
                "A",
                114,
                480,
                (3, 4),
                1,
                None,
                "Busy fingers and little rest. Begin slowly and work it up.",
            ),
            (
                3,
                "Andante un poco",
                "f#",
                480,
                596,
                (4, 4),
                1,
                None,
                "A canon: the pianist’s right hand repeats what you play while the left never stops.",
            ),
            (
                4,
                "Presto",
                "A",
                596,
                1060,
                (2, 2),
                2,
                (596, 784, 788),
                "The finale, fast and fugal. With the repeat written out.",
            ),
        ]
    ],
    dict(
        n="00020",
        id="misty",
        title="Misty",
        subtitle="Jazz ballad",
        composer="Erroll Garner",
        key="E-",
        mp3=True,
        tracks={},
        palette=("#1a2340", "#6f7fae", "#ffd9b0"),
        ambience="stars",
        private=True,
        order=[(0, 32), (1, 32)],
        about="Garner’s ballad, with the backing recording from the old catalogue.",
    ),
    dict(
        n="00021",
        id="canon-cuerda",
        title="Pachelbel’s Canon",
        subtitle="In D, complete and with strings",
        composer="Johann Pachelbel",
        key="D",
        tracks={1: "svn", 2: "vln", 3: "vc"},
        palette=("#1f3a5a", "#7fa8c9", "#fff2d0"),
        ambience="petals",
        about="The whole canon: each voice repeats what you play two bars later, over the cello’s eight notes.",
    ),
]


def track(m, k):
    a, on, out = 0, {}, []
    for e in m.tracks[k]:
        a += e.time
        if e.type == "note_on" and e.velocity:
            on.setdefault(e.note, []).append(a)
        elif e.type in ("note_off", "note_on") and on.get(e.note):
            s = on[e.note].pop(0)
            out.append([s / m.ticks_per_beat, max(0.05, (a - s) / m.ticks_per_beat), e.note])
    return out


def expand(text, o):
    """The score written out in full, in the order in which it is played: Verovio and the old MIDI files did not agree about the repeats"""
    root = ET.fromstring(text)
    part = root.find("part")
    bars = part.findall("measure")
    order = o.get("order")
    if o.get("mov"):  # a movement: from the bar that starts at `mov[0]` quarters
        at, size, div, sig = [], 0, 1, 4.0  # where each bar starts, by its time signature
        for m in bars:
            at.append(round(at[-1] + size, 4) if at else 0)
            div = int(m.findtext("attributes/divisions") or div)
            t = m.find("attributes/time")
            if t is not None:
                sig = int(t.findtext("beats")) * 4 / int(t.findtext("beat-type"))
            pos = top = 0
            for e in m:
                d = int(e.findtext("duration") or 0) / div
                if e.tag == "note" and e.find("chord") is None:
                    pos += d
                elif e.tag == "forward":
                    pos += d
                elif e.tag == "backup":
                    pos -= d
                top = max(top, pos)
            size = top or sig
        end = at[-1] + size

        def ix(q):
            return next(
                (k for k, a in enumerate(at) if abs(a - q) < 0.01), len(bars) if abs(q - end) < 0.01 else None
            )

        a, b = map(ix, o["mov"])
        assert None not in (a, b), f"{o['id']}: no bar starts at {o['mov']}"
        order = [(a, b - 1)]
        if o["again"]:
            s, e1, e2 = map(ix, o["again"])
            order = [(a, e1), (s, e1 - 1), (e2, b - 1)]
    if not order:
        return text
    keep, state = [], {}
    for m in bars:  # clef, key and time in force at the start of each bar
        keep.append({k: copy.deepcopy(v) for k, v in state.items()})
        for at_ in m.findall("attributes"):
            for e in at_:
                state[e.tag] = e
    for m in bars:
        part.remove(m)
    last = None
    n = 0
    for a, b in order:
        for k in range(a, b + 1):
            m = copy.deepcopy(bars[k])
            n += 1
            m.set("number", str(n))
            if k != (last + 1 if last is not None else 0) and keep[k]:
                own = m.find("attributes")
                if own is None:
                    own = ET.Element("attributes")
                    m.insert(0, own)
                have = {e.tag: e for e in own}
                allt = {**keep[k], **have}
                for e in list(own):
                    own.remove(e)
                for t in (
                    "divisions",
                    "key",
                    "time",
                    "staves",
                    "part-symbol",
                    "instruments",
                    "clef",
                    "staff-details",
                    "transpose",
                ):
                    if t in allt:
                        own.append(allt[t])
            for bl in m.findall("barline"):
                for t in ("repeat", "ending", "segno", "coda"):
                    for e in bl.findall(t):
                        bl.remove(e)
                if bl.findtext("bar-style") in ("light-heavy", "heavy-light") and k != bars.index(bars[-1]):
                    m.remove(bl)
            for d in m.findall("direction"):
                w = " ".join(e.text or "" for e in d.iter("words"))
                if (
                    w.strip() in ("*", "v.9")
                    or d.find(".//segno") is not None
                    or d.find(".//coda") is not None
                    or re.search(r"D\. ?[CS]\.|Coda|Fine", w)
                ):
                    m.remove(d)
                    continue
                for e in d.findall("sound"):
                    for t in ("dacapo", "dalsegno", "fine", "tocoda", "coda", "segno", "forward-repeat"):
                        e.attrib.pop(t, None)
            part.append(m)
            last = k
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode")


class Steady:
    """The clock of a recorded accompaniment: constant tempo from its first moment"""

    def __init__(self, bpm, first=0.0):
        self.k, self.first = 60 / bpm, first

    def __call__(self, q):
        return self.first + q * self.k


def one(folder, o):
    f = {x.suffix: x for x in Path(folder).iterdir() if x.name.startswith(f"[{o['n']}]")}
    m = mido.MidiFile(f[".mid"])
    d = build.OUT / o["id"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "score.musicxml").write_text(expand(f[".xml"].read_text(encoding="utf-8"), o), encoding="utf-8")
    tidy.tidy(d / "score.musicxml", False)
    solo, end, bars = score.verify(d / "score.musicxml")
    written = check.read(d / "score.musicxml")[1][0][3]
    solo = [[q, x, n] for q, x, n in solo if x > 0]  # grace notes stay in the score
    solo = check.joined(solo, *check.read(d / "score.musicxml"))
    at = 0 if not o.get("mov") else o["mov"][0]

    def heard(k):
        return [
            [q - at, min(x, end - q + at), n] for q, x, n in track(m, k) if at - 0.01 <= q < at + end - 0.01
        ]

    parts = {}
    for k, i in o["tracks"].items():
        for z in heard(k):
            parts.setdefault("svn" if i == "vln" and z[2] > 84 else i, []).append(
                z
            )  # the section does not reach that high
    mine = {(round(q * 8), n) for q, _, n in solo}
    theirs = [(round(q * 8), n) for q, _, n in heard(0)]
    same = sum(any((q + z, n) in mine for z in (-1, 0, 1)) for q, n in theirs) / len(theirs)
    assert same > 0.9, f"{o['id']}: score and MIDI agree only on {same:.0%} of the notes"
    sig = (
        o.get("sig")
        or [(e.numerator, e.denominator) for t in m.tracks for e in t if e.type == "time_signature"][-1]
    )
    tempo = []
    for t in m.tracks:
        a = 0
        for e in t:
            a += e.time
            if e.type == "set_tempo" and a / m.ticks_per_beat <= at + 0.01:
                tempo.append((a, e.tempo))
    bpm = o.get("bpm") or 60e6 / max(tempo)[1]
    bar = sig[0] * 4 / sig[1]
    n = int(np.ceil(end / bar))
    secs = [S(4, 2)] + [S(8, [1, 2, 3, 2][i % 4]) for i in range(n // 8)]
    left = n - sum(s.bars for s in secs)
    while left < 0:
        secs.pop()
        left = n - sum(s.bars for s in secs)
    if left:
        secs.append(S(left, 1))
    p = Piece(
        id=o["id"],
        title=o["title"],
        composer=o["composer"],
        collection="Repertoire",
        bpm=bpm,
        meter=sig,
        key=o["key"],
        melody="",
        chords=" | ".join(["C"] * n),
        sections=secs,
        style="legacy",
        beat=o.get("beat", 1),
        rubato=0,
        ritard=2,
        subtitle=o["subtitle"],
    )
    sec = Steady(bpm, o.get("first", 0.0)) if o.get("mp3") else render.clock(p)
    fl, acc, dry = render.perform(p, parts, sec, solo, p.id)
    err = render.onsets(dry, solo, sec)
    med = float(np.median(err))
    assert abs(med) < 30, f"{p.id}: {med} ms"
    if o.get("mp3"):
        x, sr = sf.read(f[".mp3"], always_2d=True, dtype="float32")
        assert sr == render.SR
        x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x
        N = max(len(x), len(fl))
        x = np.pad(x, ((0, N - len(x)), (0, 0)))
        fl = np.pad(fl, (0, N - len(fl)))
        fl, acc = render.master(fl * 10 ** ((render.level(x) + 1 - render.level(fl[:, None])) / 20), x)
    alone = bool(o.get("alone"))
    build.sample(d, fl, None if alone else acc, solo, sec)
    if alone:
        (d / "backing.mp3").unlink(missing_ok=True)
    else:
        render.save(d / "backing.mp3", acc)
    rights = (
        MINE
        if o.get("private")
        else o.get("rights") or "Work in the public domain. " + o.get("by", "Score from the 2017 catalogue.")
    )
    meta = dict(
        id=p.id,
        title=p.title,
        subtitle=p.subtitle,
        composer=p.composer,
        collection=p.collection,
        kids=False,
        bpm=round(bpm, 1),
        meter=list(written),
        beat=p.beat,
        swing=False,
        key=p.key,
        bars=len(bars),
        duration=round(len(fl) / render.SR, 2),
        instrument="Flute",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=rights,
        credits=build.CREDITS,
        private=bool(o.get("private")),
        alone=alone,
        parts=["Recording"] if o.get("mp3") else list({render.INST[k][6]: 0 for k in parts}),
        band=[[k, round(q, 3), round(x, 3), n] for k, v in parts.items() for q, x, n in v],
        recipe="legacy7",
    )
    m = build.package(d, meta, solo, fl, sec, end)
    return f"{p.id:20} level {m['level']} ({m['points']}) {m['duration']:.0f}s {len(bars)} bars at {bpm:.0f}, {same:.0%} the same, flute {med:+.0f} ms ({len(err)}/{len(solo)})"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    render.attacks(list(render.INST))
    with ProcessPoolExecutor(2) as ex:
        for o, f in [
            (o, ex.submit(one, sys.argv[1], o)) for o in OLD if len(sys.argv) < 3 or o["id"] in sys.argv[2:]
        ]:
            try:
                print(f.result(), flush=True)
            except Exception as e:
                print("FAILED", o["id"], type(e).__name__, e, flush=True)
    build.index()
    from . import reband

    reband.written(sys.argv[2:] or [o["id"] for o in OLD])
    sys.exit(check.main(sys.argv[2:] or [o["id"] for o in OLD]))
