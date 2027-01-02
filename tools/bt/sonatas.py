"""Baroque sonatas: the flute and the bass as the composer wrote them (scores/abc/NAME-n.abc) and the keyboard he left to the player (NAME-n.chords, see continuo.py), with a cello or, where it runs, a bassoon.
Every movement is a piece.  python -m bt.sonatas [id ...]"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import build, continuo, copied, duos, level, render, score, shann, voice
from .music import Piece, Section
from .recipe import fingerprint

HERE = continuo.HERE
MUTOPIA = "Work in the public domain. Flute and bass from the edition by Björn Sothmann at Mutopia, after Chrysander’s (1879), CC BY-SA 4.0. Our own keyboard part, CC BY-SA 4.0."
HAENDEL = dict(
    composer="George Frideric Handel",
    rights=MUTOPIA,
    collection="Sonatas",
    palette=("#4a2a12", "#c08a3e", "#fff1cc"),
    ambience="petals",
)
# bpm: quarters a minute; low: who doubles the bass; beat: what the metronome ticks; light: detached keyboard; levels: how loud each stretch is (bars, 0-4), the last one until the end
LIST = [
    dict(
        HAENDEL,
        id=f"haendel-do-{k}",
        abc=f"haendel-365-{k}",
        title=f"Sonata in C · {k}",
        subtitle=f"HWV 365 · {name}",
        bpm=bpm,
        beat=beat,
        light=light,
        about=about,
        levels=levels,
        low="fag" if light else "vc",
        level=(3, 4, 3, 4, 4)[k - 1],
        key="a" if k == 3 else "C",
    )
    for k, name, bpm, beat, light, levels, about in [
        (
            1,
            "Larghetto",
            50,
            1,
            0,
            [(8, 2), (4, 1), (6, 2), (6, 3)],
            "The first of five scenes. Long notes that unfold into arpeggios, and dotted rhythms that walk. It ends in suspense, asking for the Allegro.",
        ),
        (
            2,
            "Allegro",
            100,
            1.5,
            1,
            [(26, 2), (21, 3), (26, 2), (22, 1), (37, 3)],
            "The flute and the bass hand the tune to each other. The notes tied over the bar line are the charm of the piece: do not accent them when you get there.",
        ),
        (
            3,
            "Larghetto",
            60,
            1,
            0,
            [(8, 1), (15, 2), (9, 1), (11, 2)],
            "The heart of the sonata, in A minor. The cello repeats its steps and you sing above it with very few notes: it is all in the sound.",
        ),
        (
            4,
            "Tempo di Gavotta",
            152,
            2,
            1,
            [(5, 2), (5, 1), (18, 2), (18, 1), (200, 3)],
            "A dance for two, with repeats. Even, light quavers; the second time, try giving each part another colour.",
        ),
        (
            5,
            "Allegro",
            70,
            1.5,
            1,
            [(16, 3), (16, 1), (16, 2), (16, 3)],
            "The finale, in dance time and full of trills. Begin with short ones: three or four notes are enough. The bass never stops, but you may breathe.",
        ),
    ]
] + [
    dict(
        composer="Anne Danican Philidor",
        rights="Work in the public domain, from the first book of pieces of 1712. Flute and bass from the edition by Franz-Rudolf Kuhnen (noten.kuhnen-musik.de), CC BY-SA 3.0, compared note by note with the engraving of 1712 and corrected in four places. Our own keyboard part, after the composer’s figures, CC BY-SA 4.0.",
        collection="Sonatas",
        palette=("#23304f", "#a9803c", "#f6e6c4"),
        ambience="stars",
        id=f"philidor-re-{k}",
        abc=f"philidor-re-{k}",
        title=f"Sonata in D minor · {k}",
        subtitle=name,
        bpm=bpm,
        beat=beat,
        light=light,
        about=about,
        levels=levels,
        low="fag" if light else "vc",
        key="d",
        above=True,
        **more,
    )
    for k, name, bpm, beat, light, levels, more, about in [
        (
            1,
            "Lentement",
            66,
            2,
            0,
            [(12, 2), (9, 3), (3, 1), (11, 3), (5, 1)],
            dict(tempo={36: 54}),
            "A slow song with silences in it: twice everybody stops together, so do not fill the hole. The small notes lean on the beat and take the weight of the note they lead to. The last five bars go slower still.",
        ),
        (
            2,
            "Fugue",
            108,
            1.5,
            1,
            [(14, 2), (9, 1), (10, 2), (12, 3), (6, 1)],
            {},
            "The bass goes first with the tune and you answer it a bar later. The end comes twice, as composers in Paris liked: the second time, quietly, like an echo.",
        ),
        (
            3,
            "Courante",
            108,
            1,
            0,
            [(9, 3), (9, 1), (23, 2), (23, 3)],
            {},
            "A dance that runs from chord to chord in quavers. Think of one long step in every bar and breathe where the bass moves on; in the repeats, add a trill of your own.",
        ),
        (
            4,
            "Les Notes égales et détachez",
            112,
            2,
            1,
            [(8, 2), (9, 1), (8, 2)],
            {},
            "The title is the instruction: equal notes, and detached. Every step comes down by half a tone over a bass that sighs. Say each crotchet with its own “tu”, as long as its neighbour. It stops on a question, and the Fugue answers it.",
        ),
        (
            5,
            "Fugue",
            84,
            1,
            1,
            [(17, 2), (15, 3), (15, 2), (11, 1), (15, 3), (7, 1)],
            {},
            "The finale: a cheeky tune with a run of semiquavers in its tail, thrown from the flute to the bassoon and back. Keep the quavers short and the runs come easily.",
        ),
    ]
]
LIST += shann.LIST

BACH = "Work in the public domain. Flute and bass from the copy of BWV 1033 in E flat, for the recorder, in the PDMX collection (CC0), put back in its own key. Our own keyboard part, CC BY-SA 4.0."
LIST += [
    dict(
        composer="Johann Sebastian Bach",
        collection="Sonatas",
        rights=BACH,
        palette=("#16324a", "#c9953f", "#f4ead0"),
        ambience="fireflies",
        id=f"bach-1033-{k}",
        abc=f"bach-1033-{k}",
        title=f"Sonata in C · {k}",
        subtitle=f"BWV 1033 · {name}",
        bpm=bpm,
        beat=1,
        light=light,
        about=about,
        levels=levels,
        low="vc",
        key="a" if k == 3 else "C",
        **more,
    )
    for k, name, bpm, light, levels, more, about in [
        (
            1,
            "Andante – Presto",
            58,
            0,
            [(9, 2), (1, 3), (8, 2), (6, 3), (2, 2)],
            dict(tempo={(10, 2): 120, (25, 2): 66}),
            "It begins as an improvisation, strolling up and down the chords, and in bar 10 it breaks into a run over a single bass note that lasts sixteen bars. In the Presto the tune hides in the notes that change: let the repeated ones go by lightly.",
        ),
        (
            2,
            "Allegro",
            92,
            1,
            [(8, 2), (4, 3), (8, 2), (12, 2), (4, 3), (4, 2), (8, 3)],
            {},
            "Semiquavers from the first bar to the last, over a bass that swings from side to side: as good as any study, and much more fun. The turns around one note, as in the opening bar, have to come out as even as the steps. Learn it slowly, two bars at a time, up to the first note of the next one.",
        ),
        (
            3,
            "Adagio",
            52,
            0,
            [(4, 1), (5, 2), (2, 1), (3, 2)],
            {},
            "The slow movement, in A minor, written out with all the ornaments that other composers left to the player. Find first the long notes, which carry the tune, and then let the quick ones fall between them without hurrying.",
        ),
        (
            4,
            "Minuets I and II",
            126,
            1,
            [(16, 2), (16, 3), (16, 1), (20, 2), (20, 3), (16, 2)],
            {},
            "Two minuets to close: the first sunny, the second beginning in the shade of A minor, and then the first once more, without repeats. One long step to the bar. In the second, lean a little on the first quaver of each pair.",
        ),
    ]
]

BACH2 = "Work in the public domain. Flute and bass from the copy of BWV 1034 in the PDMX collection (CC0). Our own keyboard part, CC BY-SA 4.0."
LIST += [
    dict(
        composer="Johann Sebastian Bach",
        collection="Sonatas",
        rights=BACH2,
        palette=("#2b2440", "#b06a4a", "#f3e3cf"),
        ambience="stars",
        id=f"bach-1034-{k}",
        abc=f"bach-1034-{k}",
        title=f"Sonata in E minor · {k}",
        subtitle=f"BWV 1034 · {name}",
        bpm=bpm,
        beat=1,
        light=light,
        about=about,
        levels=levels,
        low="vc",
        key="G" if k == 3 else "e",
    )
    for k, name, bpm, light, levels, about in [
        (
            1,
            "Adagio ma non tanto",
            50,
            0,
            [(4, 2), (4, 1), (4, 2), (4, 3), (4, 2), (5, 3), (5, 2)],
            "Two voices that never stop: you, and a bass that walks underneath with the same seriousness. Most notes are semiquavers, but slow ones, and each has somewhere to go: look for the one that every group leans towards. In the long notes the cello has the tune.",
        ),
        (
            2,
            "Allegro",
            92,
            1,
            [(14, 2), (9, 3), (9, 2), (8, 2), (8, 3), (10, 2), (12, 3)],
            "The flute and the bass chase each other with the same theme. From bar 16 come broken chords with one note that stays still: let it be quiet, and the others will draw the line. It is long and there is little room for air, so learn where to breathe along with the notes.",
        ),
        (
            3,
            "Andante",
            63,
            0,
            [(6, 2), (6, 1), (12, 2), (18, 3), (6, 1), (7, 2)],
            "One of the most beautiful slow movements there are for the flute. The bass repeats the same calm steps again and again, and over them you sing without hurry. The first note lasts a whole bar: start it softly and let it grow until it turns into the next.",
        ),
        (
            4,
            "Allegro",
            112,
            1,
            [(12, 2), (30, 3), (12, 2), (30, 3), (16, 2), (30, 3), (16, 2), (40, 3)],
            "A fiery ending, with repeats. When your note is repeated over and over, the tune has gone down to the bass: play lightly and listen to it, and when the bass stays still it is your turn. Short scales, clear tongue, and never louder than comfortable.",
        ),
    ]
]

LIST += [
    dict(
        composer="Johann Sebastian Bach",
        collection="Sonatas",
        rights=BACH2.replace("1034", "1035"),
        palette=("#4b2f1a", "#cf9a52", "#fbeed6"),
        ambience="petals",
        id=f"bach-1035-{k}",
        abc=f"bach-1035-{k}",
        title=f"Sonata in E · {k}",
        subtitle=f"BWV 1035 · {name}",
        bpm=bpm,
        beat=beat,
        light=light,
        about=about,
        levels=levels,
        low="vc",
        key="c#" if k == 3 else "E",
    )
    for k, name, bpm, beat, light, levels, about in [
        (
            1,
            "Adagio ma non tanto",
            44,
            1,
            0,
            [(4, 2), (4, 3), (4, 2), (2, 1), (4, 2), (2, 3)],
            "A slow song covered in ornaments, all written out. Play first only the long notes, with the pulse, and you will hear how simple the tune is; then let the quick ones hang from them like ribbons. The small notes are quick and melt into the one they lead to.",
        ),
        (
            2,
            "Allegro",
            108,
            1,
            1,
            [(33, 2), (32, 3), (24, 2), (24, 3), (24, 2), (60, 3)],
            "A cheerful country dance in two parts, each played twice. The repeated note at the beginning is the call: short, and with a smile. The second part wanders through other keys and comes home to the opening tune.",
        ),
        (
            3,
            "Siciliano",
            66,
            1.5,
            0,
            [(12, 1), (12, 2), (16, 1), (20, 2)],
            "A shepherds’ dance in C sharp minor, and a secret: the bass plays your tune one bar after you. Rock gently, long and short, and wait for the cello as if somebody were answering you from the other side of the valley.",
        ),
        (
            4,
            "Allegro assai",
            96,
            1,
            1,
            [(27, 2), (27, 3), (27, 2), (40, 3)],
            "The farewell, lively and full of sudden turns: semiquavers, quavers and little trills that push one another. In bars 6, 7 and 8 the bass plays alone: count and come in on time, on the second half of the bar.",
        ),
    ]
]


def one(o):
    head, raw = copied.read(HERE / f"{o['abc']}.abc")
    bad = copied.faults(raw)
    assert not bad, bad
    rows, step = continuo.read(HERE / f"{o['abc']}.chords")
    assert len(rows) == len(raw[0]), (len(rows), len(raw[0]))
    d = build.OUT / o["id"]
    d.mkdir(parents=True, exist_ok=True)
    num, den = map(int, head["M"].split("/"))
    sh = copied.sharps(head["K"])
    order = copied.unfold(raw[0])
    assert order == copied.unfold(raw[1])
    flute, bass = map(continuo.laid, raw)
    rows = [rows[i] for i in order]
    end = float(flute[-1].q + sum(n.d for n in flute[-1].notes))
    sec = duos.Clock(o, [flute, bass], end)
    beat = o["beat"]
    key = o.get("key") or duos.key_of([flute, bass], sh)
    f = d / "score.musicxml"
    copied.musicxml(head, flute, f)
    solo, sung = duos.performed(flute, sec, beat, sh, o.get("above", False))
    seen, last, drawn = score.verify(f)
    duos.same(o["id"], seen, solo, sum(len(n.grace) for b in flute for n in b.notes))
    assert abs(last - end) < 1e-3 and len(drawn) == len(flute), (last, end, len(drawn), len(flute))
    parts = continuo.realize(rows, step, flute, bass, continuo.F(beat).limit_denominator(4), o["light"])
    lost = continuo.astray(parts["piano"], rows, step, flute, bass, continuo.F(beat).limit_denominator(4))
    assert not lost, lost
    low = parts.pop("vc")
    parts[o["low"]] = [n for n in low if o["low"] != "fag" or n[2] < 68 or n[1] >= 0.45]
    bar = num * 4 / den
    n = int(np.ceil(end / bar))
    left, L = n, []
    for b, v in o["levels"]:
        if left > 0:
            L.append(Section(min(b, left), v))
            left -= b
    if left > 0:
        L.append(Section(left, o["levels"][-1][1]))
    p = Piece(
        o["id"],
        o["title"],
        o["composer"],
        o["collection"],
        o["bpm"],
        (num, den),
        key,
        "",
        "",
        L,
        "fixed",
        beat=beat,
        band=parts,
    )
    fl, acc, dry = render.perform(
        p, parts, sec, [[q, x, m] for q, x, m, _ in solo], o["id"], trim={o["low"]: 1, "piano": -1}
    )
    strong = voice.measured(fl, [n[:3] for n in solo], sec)
    k = 0
    for x in sung:  # each ornament as strong as the note it belongs to
        while k + 1 < len(solo) and solo[k + 1][0] <= x[0] + 0.02:
            k += 1
        x[3] = round(strong[k][3] * (1 if x[1] > 0.2 or x[2] == solo[k][2] else 0.85), 3)
    voiced = voice.live(sung, sec, len(fl) / render.SR)
    render.save(d / "backing.mp3", acc)
    build.sample(d, voiced, acc, solo, sec)
    q, t = build.quarters(sec, end, 0.25)
    lvl, why, pts, rng = level.grade([x[:3] for x in solo], sec, key)
    meta = dict(
        id=o["id"],
        title=o["title"],
        subtitle=o["subtitle"],
        composer=o["composer"],
        collection=o["collection"],
        kids=False,
        level=o.get("level") or lvl,
        bpm=o["bpm"],
        meter=[num, den],
        beat=beat,
        swing=False,
        key=key,
        bars=len(flute),
        duration=round(len(fl) / render.SR, 2),
        instrument="Flute",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=o["rights"],
        credits=build.CREDITS,
        parts=[render.INST[i][6] for i in parts],
        band=[[i, round(a, 3), round(b, 3), m] for i, v in parts.items() for a, b, m in v],
        recipe=recipe(o),
        reasons=why,
        points=pts,
        range=rng,
        keyName=score.keyname(key),
        end=end,
        map={"q": q, "t": t},
        solo=strong,
        played=[sung],
    )
    (d / "piece.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    return f"{o['id']:20} level {lvl} ({pts}) {meta['duration']:.0f}s {len(flute)} bars {score.keyname(key)} {sum(x.stat().st_size for x in d.iterdir()) / 1e6:.1f} MB  {'; '.join(why)}"


def recipe(o):
    return fingerprint(
        o,
        ("copied.py", "continuo.py", "sonatas.py", "render.py"),
        tuple(HERE / f"{o['abc']}.{x}" for x in ("abc", "chords")),
        "s",
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    todo = [o for o in LIST if len(sys.argv) < 2 or o["id"] in sys.argv[1:]]
    bad = 0
    render.attacks(["flute", "piano", "vc", "fag"])
    with ProcessPoolExecutor(3) as ex:
        for o, r in [(o, ex.submit(one, o)) for o in todo]:
            try:
                print(r.result(), flush=True)
            except Exception as e:
                bad += 1
                import traceback

                print("FAILED", o["id"], type(e).__name__, e, traceback.format_exc()[-700:], flush=True)
    build.index()
    from . import check

    sys.exit(bad + check.main([o["id"] for o in todo]))
