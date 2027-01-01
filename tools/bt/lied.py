"""Songs with the piano their composer wrote, from the OpenScore Lieder Corpus (CC0): the voice is given to the solo instrument.
python -m bt.lied <folder with the corpus in MusicXML> [id ...]   reads the songs of LIST and keeps what is needed in scores/songs
To add one: a line in LIST. The key that suits the flute best, the dynamics and the pedal are worked out here."""

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

from . import level
from .folk import MAJOR
from .music import Piece, pitch
from .music import Section as S

SRC = Path(__file__).resolve().parent.parent / "scores" / "songs"
RIGHTS = "Work in the public domain. Score from the OpenScore Lieder Corpus (CC0), no. {}. The voice goes to the solo instrument; the piano is the original one."
SONG, WORLD, XMAS = "Concert songs", "Songs of the world", "Christmas"
SCH, SCHU, BRA = "Franz Schubert", "Robert Schumann", "Johannes Brahms"
PAL = {
    "night": (("#0b1f3a", "#4a5fa8", "#ffe3a3"), "stars"),
    "water": (("#0b3350", "#3d7fa6", "#fff0c8"), "bubbles"),
    "wood": (("#22301f", "#6f8f5a", "#f4ecc8"), "fireflies"),
    "rose": (("#5b2a4a", "#c86b7a", "#ffe0b0"), "petals"),
    "snow": (("#1c2b3a", "#5f8191", "#f6e7c8"), "snow"),
    "dusk": (("#3a1f3d", "#a5678e", "#ffe6d0"), "fireflies"),
    "sun": (("#4a2a12", "#c08a3e", "#fff1cc"), "petals"),
    "party": (("#5b2a1a", "#c8743c", "#ffe0a8"), "confetti"),
}

# The speed is the one the composer asks for with their word (“Bewegt”, “Sehr langsam”), checked with how long recordings last: never guessed.
# number in the corpus | id | title | subtitle | composer | quarters a minute | colours | about | options: collection, dry (no pedal), minor, level (when the notes look easier than they are), order, staves, last (see `extract`)
# The refrain, that the choir sings. The first time where the voice of the verse is; the second one, an octave higher, as the piano has it
ALOHA = "Eb{0}:.5 F{0}:1 Ab{0}:1 Db{1}:1.5 F{0}:.5 Eb{0}:1 Ab{0}:1 C{1}:1 Ab{0}:1 G{0}:.75 F{0}:.25 G{0}:.5 Ab{0}:.5 Bb{0}:.5 Bb{0}:.5 Db{1}:.5 Db{1}:.5 C{1}:2 Ab{0}:1.5 Eb{0}:.5 F{0}:1 Ab{0}:1 Db{1}:1.5 F{0}:.5 Eb{0}:.5 Eb{0}:.5 Ab{0}:.5 Ab{0}:.5 C{1}:1.5 Ab{0}:.5 G{0}:1.5 Ab{0}:.5 C{1}:.5 Bb{0}:1 G{0}:.5 Ab{0}:3"  # fmt: skip

LIST = [
    (
        6491461,
        "marmota",
        "The marmot",
        "Marmotte, Op. 52 No. 7",
        "Ludwig van Beethoven",
        92,
        "wood",
        "A boy from Savoy goes from village to village with his tame marmot. Beethoven wrote it very young.",
        dict(order=[(0, 20), (0, 20)]),
    ),
    (
        5045654,
        "una-nota",
        "A single note",
        "Ein Ton, Op. 3 No. 3",
        "Peter Cornelius",
        88,
        "night",
        "You play the same note from start to finish. The piano does the rest: listen to how the colour changes.",
        {},
    ),
    (
        5054946,
        "nana-cornelius",
        "Cornelius’s lullaby",
        "Wiegenlied, Op. 1 No. 3",
        "Peter Cornelius",
        72,
        "night",
        "A short, simple lullaby that rocks without hurry.",
        dict(order=[(0, 15), (0, 14), (16, 16)]),
    ),
    (
        7006856,
        "arbol-navidad",
        "The Christmas tree",
        "Christbaum, Op. 8 No. 1",
        "Peter Cornelius",
        96,
        "snow",
        "The first of Cornelius’s Christmas songs: the tree lights up.",
        dict(coll=XMAS),
    ),
    (
        7011202,
        "tres-reyes",
        "The three Kings",
        "Die Könige, Op. 8 No. 3",
        "Peter Cornelius",
        85,
        "night",
        "While you tell of the Kings’ journey, the piano plays an old chorale underneath.",
        dict(coll=XMAS),
    ),
    (
        6910499,
        "estrella-belen",
        "The star of Bethlehem",
        "Betlehems stjärna",
        "Alice Tegnér",
        80,
        "snow",
        "The carol Sweden sings every Christmas.",
        dict(coll=XMAS),
    ),
    (
        5001730,
        "noel-holmes",
        "Noel",
        "Trois anges sont venus ce soir",
        "Augusta Holmès",
        92,
        "snow",
        "Three angels came tonight to bring me lovely things. Much loved in France.",
        dict(coll=XMAS, level=2),
    ),
    (
        6650166,
        "aloha-oe",
        "Aloha ʻOe",
        "Hawaii, 1878",
        "Queen Liliʻuokalani",
        84,
        "water",
        "The most famous farewell in the Pacific was written by the last queen of Hawaii.",
        dict(
            coll=WORLD,
            staves=[0, 3, 4],
            order=[(0, 22), (0, 22)],
            tail=2,
            shift=-1,
            sing=[(51.5, ALOHA.format(4, 5)), (131.5, ALOHA.format(5, 6))],
        ),  # fmt: skip
    ),
    (
        6445119,
        "doncella-lodi",
        "The Maid of Lodi",
        "Song, about 1795",
        "William Shield",
        100,
        "sun",
        "An Italian tune that Shield made fashionable in London.",
        {},
    ),
    (
        5087944,
        "violetas",
        "The violets",
        "Die Veilchen",
        "Louise Reichardt",
        72,
        "rose",
        "A miniature by a composer who lived from her songs and her teaching in Hamburg.",
        {},
    ),
    (
        5001965,
        "flores-primavera",
        "Spring flowers",
        "Frühlingsblumen",
        "Louise Reichardt",
        96,
        "rose",
        "Short, clear and uncomplicated: play it with a smile.",
        {},
    ),
    (
        5654342,
        "domingo",
        "Sunday",
        "Sonntag, Op. 47 No. 3",
        BRA,
        112,
        "sun",
        "I have not seen my love all week; today, at the church door, I have. It sounds like a folk song.",
        {},
    ),
    (
        5098632,
        "golondrinas-brahms",
        "The swallows are leaving",
        "Volkslied, Op. 7 No. 4",
        BRA,
        132,
        "dusk",
        "A young Brahms imitating a folk song.",
        {},
    ),
    (
        5654485,
        "herrero",
        "The blacksmith",
        "Der Schmied, Op. 19 No. 4",
        BRA,
        138,
        "party",
        "The piano is the hammer; you are the one listening from the window. Energetic and very short.",
        dict(dry=1),
    ),
    (
        5004731,
        "caminar",
        "Wandering",
        "Das Wandern, Die schöne Müllerin No. 1",
        SCH,
        88,
        "wood",
        "The miller’s joy is wandering. The brook never stops running in the piano.",
        dict(dry=1),
    ),
    (
        5025982,
        "saludo-manana",
        "Morning greeting",
        "Morgengruß, Die schöne Müllerin No. 8",
        SCH,
        72,
        "sun",
        "Good morning, fair maid of the mill! Very calm, with a clean sound.",
        dict(order=[(0, 4), (6, 24), (5, 24)], last={3: 2.5, 24: 2.5}),
    ),
    (
        4985931,
        "nana-arroyo",
        "The brook’s lullaby",
        "Des Baches Wiegenlied, Die schöne Müllerin No. 20",
        SCH,
        72,
        "water",
        "The brook sings the miller to his rest. The end of the cycle.",
        {},
    ),
    (
        5004835,
        "serenata-schubert",
        "Serenade",
        "Ständchen, D. 957",
        SCH,
        66,
        "night",
        "My songs plead with you through the night. The piano is the guitar under the balcony.",
        {},
    ),
    (
        5133353,
        "serenata-shakespeare",
        "Hark, hark, the lark",
        "Ständchen, D. 889",
        SCH,
        108,
        "sun",
        "Lines by Shakespeare to wake someone up. As light as the bird.",
        dict(dry=1),
    ),
    (
        6180725,
        "a-la-musica",
        "To music",
        "An die Musik, D. 547",
        SCH,
        62,
        "dusk",
        "A letter of thanks to music, in two verses. There is hardly anything lovelier for working on a long line.",
        {},
    ),
    (
        6900961,
        "trucha",
        "The trout",
        "Die Forelle, D. 550",
        SCH,
        76,
        "water",
        "The trout plays in the clear water: you can hear it leap in the piano.",
        {},
    ),
    (
        5014023,
        "organillero",
        "The hurdy-gurdy man",
        "Der Leiermann, Winterreise No. 24",
        SCH,
        52,
        "snow",
        "An old man plays barefoot on the ice and nobody listens. Almost nothing on the page and everything in the air.",
        dict(level=2),
    ),
    (
        4919879,
        "eres-el-reposo",
        "You are rest",
        "Du bist die Ruh, D. 776",
        SCH,
        33,
        "night",
        "Very slow and very bare. The two climbs at the end put your sound to the test.",
        dict(level=3),
    ),
    (
        6486443,
        "canto-caminante",
        "Wanderer’s night song",
        "Wandrers Nachtlied, D. 768",
        SCH,
        44,
        "wood",
        "Over all the hilltops is peace. Fourteen perfect bars.",
        dict(level=2),
    ),
    (
        5098612,
        "pescadora",
        "The fisher girl",
        "Das Fischermädchen, D. 957",
        SCH,
        100,
        "water",
        "A barcarolle: let the six-eight rock you.",
        {},
    ),
    (
        4985965,
        "junto-al-mar",
        "By the sea",
        "Am Meer, D. 957",
        SCH,
        45,
        "dusk",
        "Long phrases over very still chords, and two storms.",
        {},
    ),
    (
        4978382,
        "no-guardo-rencor",
        "I bear no grudge",
        "Ich grolle nicht, Op. 48 No. 7",
        SCHU,
        84,
        "dusk",
        "He says he bears no grudge, but the piano hammers every quaver. A big sound.",
        {"small": True},
    ),
    (
        4987640,
        "noche-de-luna",
        "Moonlit night",
        "Mondnacht, Op. 39 No. 5",
        SCHU,
        32,
        "night",
        "It was as if the sky had quietly kissed the earth. The same phrase, further away each time.",
        dict(level=3),
    ),
    (
        6885211,
        "dedicatoria",
        "Dedication",
        "Widmung, Op. 25 No. 1",
        SCHU,
        144,
        "rose",
        "Schumann’s wedding present to Clara. A surge, calm in the middle, and a surge again.",
        {"small": True},
    ),
    (
        6891758,
        "nogal",
        "The walnut tree",
        "Der Nussbaum, Op. 25 No. 3",
        SCHU,
        66,
        "wood",
        "The tree whispers in front of the house: you and the piano pass the same phrase back and forth.",
        dict(level=3),
    ),
    (
        6909797,
        "flor-de-loto",
        "The lotus flower",
        "Die Lotosblume, Op. 25 No. 7",
        SCHU,
        104,
        "night",
        "The flower fears the sun and opens for the moon. A single curve from start to finish.",
        dict(level=3),
    ),
    (
        6917116,
        "nana-escocesa",
        "Highland lullaby",
        "Hochländisches Wiegenlied, Op. 25 No. 14",
        SCHU,
        76,
        "wood",
        "Schumann imagines a Scottish lullaby to verses by Robert Burns.",
        dict(order=[(0, 13), (1, 13)]),
    ),
    (
        5000397,
        "si-amas-belleza",
        "If you love for beauty",
        "Liebst du um Schönheit, Op. 12 No. 4",
        "Clara Schumann",
        88,
        "rose",
        "If you love for beauty, do not love me: love the sun. One of Clara Schumann’s finest songs.",
        dict(level=2),
    ),
    (
        4919673,
        "lorelei",
        "Lorelei",
        "Song on verses by Heine",
        "Clara Schumann",
        184,
        "water",
        "The siren of the Rhine and the boatman who looks up. Tension to the very last bar.",
        dict(minor=1, level=3),
    ),
    (
        5004640,
        "rosas-palidas",
        "Why are the roses so pale?",
        "Warum sind denn die Rosen so blass, Op. 1 No. 3",
        "Fanny Hensel",
        72,
        "rose",
        "By Mendelssohn’s sister, who for years published under his name.",
        dict(minor=1),
    ),
    (
        5101299,
        "cancion-mayo",
        "May song",
        "Mayenlied, Op. 1 No. 4",
        "Fanny Hensel",
        116,
        "sun",
        "Real May: light, bright and in a hurry to get out into the country.",
        {},
    ),
    (
        6465778,
        "pastoral-haydn",
        "Pastoral song",
        "My mother bids me bind my hair, Hob. XXVIa:27",
        "Joseph Haydn",
        78,
        "wood",
        "Haydn wrote these songs in London, for homes with a piano and good amateurs.",
        {},
    ),
    (
        6474469,
        "nunca-dijo",
        "She never told her love",
        "Hob. XXVIa:34",
        "Joseph Haydn",
        50,
        "dusk",
        "Shakespeare in very few words. The rests matter as much as the notes.",
        dict(level=3),
    ),
    (
        6810863,
        "tras-un-sueno",
        "After a dream",
        "Après un rêve, Op. 7 No. 1",
        "Gabriel Fauré",
        54,
        "dusk",
        "A must. The tune floats over even quavers: count inside and do not rush.",
        dict(level=3),
    ),
    (
        6986302,
        "je-te-veux",
        "Je te veux",
        "Sung waltz, 1903",
        "Erik Satie",
        176,
        "party",
        "Satie’s café-concert waltz. Elegant, with a touch of cheek.",
        dict(order=[(0, 36), (46, 77), (5, 34), (37, 38), (78, 109), (5, 34), (39, 45)]),
    ),
    (
        6987705,
        "diva-imperio",
        "La diva de l’Empire",
        "Sung march, 1904",
        "Erik Satie",
        92,
        "party",
        "A cakewalk rhythm fresh from America. Keep the syncopations very dry.",
        dict(dry=1),
    ),
    (
        6205441,
        "acorde-perdido",
        "The Lost Chord",
        "Song, 1877",
        "Arthur Sullivan",
        76,
        "dusk",
        "Seated at the organ, he found a chord he never heard again. It was the best-selling song of its time.",
        dict(level=2),
    ),
    (
        5026092,
        "suenos-wagner",
        "Dreams",
        "Träume, Wesendonck Lieder No. 5",
        "Richard Wagner",
        54,
        "night",
        "The sketch for the great duet in Tristan und Isolde. A thread of sound over pulsing chords.",
        {},
    ),
    (
        6611337,
        "fado-coimbra",
        "Fado of the tricanas of Coimbra",
        "Fado das tricanas",
        "Chiquinha Gonzaga",
        76,
        "dusk",
        "By the first woman to conduct an orchestra in Brazil.",
        dict(coll=WORLD, dry=1, order=[(0, 32), (0, 30), (33, 34)]),
    ),
    (
        6611874,
        "trigueira",
        "Trigueira",
        "Brazilian song",
        "Chiquinha Gonzaga",
        80,
        "party",
        "It moves like a habanera, with the piano marking the step.",
        dict(coll=WORLD, dry=1),
    ),
    (
        6641589,
        "habanera-viardot",
        "Habanera",
        "Havanaise",
        "Pauline Viardot",
        58,
        "party",
        "Viardot was the daughter of Manuel García, from Seville. Three parts, each more ornamented than the last.",
        dict(dry=1),
    ),
    (
        6456450,
        "cancion-marinero",
        "Sailor’s Song",
        "Hob. XXVIa:31",
        "Joseph Haydn",
        112,
        "party",
        "Cannon, sails and lots of energy: the piano plays the storm.",
        dict(dry=1),
    ),
    (
        6236155,
        "cancion-pastor",
        "The Shepherd’s Song",
        "Op. 16 No. 1",
        "Edward Elgar",
        88,
        "sun",
        "A summer afternoon in the English countryside, years before his great works.",
        {},
    ),
    (
        5079394,
        "venecia",
        "Venice",
        "Venise",
        "Charles Gounod",
        84,
        "water",
        "In red Venice not a boat stirs. All the water is in the piano.",
        dict(level=3),
    ),
]
LOUD = {
    "ppp": 0,
    "pp": 0,
    "p": 1,
    "mp": 1,
    "mf": 2,
    "f": 3,
    "ff": 4,
    "fff": 4,
    "sf": None,
    "sfz": None,
    "fp": 1,
    "fz": None,
    "rf": None,
    "rfz": None,
    "sfp": None,
}


def extract(path, order=None, staves=None, last=None, small=False):
    """What this program needs of a song: one voice, the piano, and how loud each bar is. order: bars (first, last) as they are played, where the repeats are beyond the reader. staves: those that count. last: how long a bar really is, where the score forgets a rest. small: the small notes, how an ornament is played or a higher way that suits the flute, are taken"""
    from music21 import converter, dynamics

    s = converter.parse(str(path))
    parts = [p for i, p in enumerate(s.parts) if not staves or i in staves]
    first = list(parts[0].getElementsByClass("Measure"))
    ts = {x.ratioString for p in parts for x in p.recurse().getElementsByClass("TimeSignature")}
    assert len(ts) == 1, f"{ts}"
    num, den = map(int, ts.pop().split("/"))
    bar = F(num * 4, den)
    keys = {x.sharps for x in parts[0].recurse().getElementsByClass("KeySignature")}
    parts = [
        list(p.getElementsByClass("Measure"))
        if order
        else list(p.expandRepeats().getElementsByClass("Measure"))
        for p in parts
    ]
    size = {id(m): F(x) for p in parts for k, x in (last or {}).items() for m in [p[k]]}
    if order:
        parts = [[p[k] for a, b in order for k in range(a, b + 1)] for p in parts]
    assert len({len(p) for p in parts}) == 1, f"{[len(p) for p in parts]} bars"
    at, end = [], F(0)
    for ms in zip(*parts):
        at.append(end)
        end += size.get(id(ms[0])) or max(
            F(m.highestTime).limit_denominator(48) for m in ms
        )  # some staves leave a bar unfinished
    lead = first[0].duration.quarterLength
    pad = (bar - F(lead).limit_denominator(48)) % bar

    def sung(m):
        """A bar with two voices in the stave of the singer: the second is another way of singing it, in small notes, and it must not slip in between the notes of the first (the one with the words)"""
        vs = [v for v in ([*v.notes] for v in m.voices) if any(not e.duration.isGrace for e in v)]
        own = max(vs, key=lambda v: sum(bool(e.lyric) for e in v), default=None) if not small else None
        return [e for e in m.flatten().notes if own is None or any(e is x for x in own)]

    def notes(p, one):
        out, open_ = [], {}
        for t0, e in ((t0, e) for t0, m in zip(at, p) for e in (sung(m) if one else m.flatten().notes)):
            if e.duration.isGrace or e.quarterLength <= 0:
                continue
            q, d = t0 + F(e.offset).limit_denominator(48) + pad, F(e.quarterLength).limit_denominator(48)
            ns = (
                list(e.notes)
                if e.isChord and not hasattr(e, "chordKindStr") or e.isChord
                else [e]
                if e.isNote
                else []
            )
            for n in [max(ns, key=lambda n: n.pitch.midi)] if one and ns else ns:
                k = n.pitch.midi
                t = n.tie.type if n.tie else e.tie.type if e.tie else None
                if t in ("stop", "continue") and k in open_ and abs(open_[k][0] + open_[k][1] - q) < F(1, 40):
                    open_[k][1] += d
                else:
                    x = [q, d, n.pitch.nameWithOctave.replace("-", "b") if one else k]
                    out.append(x)
                    open_[k] = x
        return sorted(out, key=lambda x: (x[0], -pitch(x[2]) if one else x[2]))

    solo = notes(parts[0], True)
    clean = []
    for x in solo:  # a second voice in the same stave is left out
        if clean and x[0] < clean[-1][0] + clean[-1][1]:
            if x[0] == clean[-1][0]:
                continue
            clean[-1][1] = x[0] - clean[-1][0]
        clean.append(x)
    band = [x for p in parts[1:] for x in notes(p, False)]
    end += pad
    bars = math.ceil(end / bar)
    inside = [a + pad for a in at]
    assert sum(b % bar == 0 for b in inside) > 0.85 * len(inside), "the bar lines do not fall in a grid"
    loud = sorted(
        [float((t0 + F(x.getOffsetInHierarchy(m)).limit_denominator(48) + pad) / bar), LOUD[x.value]]
        for p in parts[1:]
        for t0, m in zip(at, p)
        for x in m.recurse().getElementsByClass(dynamics.Dynamic)
        if LOUD.get(x.value) is not None
    )
    bass = (
        min((x for x in band if x[0] + x[1] >= max(a + b for a, b, _ in band) - F(1, 8)), key=lambda x: x[2])[
            2
        ]
        % 12
    )
    return dict(
        meter=[num, den],
        sharps=first[0].keySignature.sharps if first[0].keySignature else 0,
        keys=len(keys),
        bass=bass,
        bars=bars,
        solo=[[str(a), str(b), n] for a, b, n in clean],
        band=[[str(a), str(b), n] for a, b, n in band],
        loud=loud,
        strange=sorted(
            {
                type(e).__name__
                for p in parts
                for m in p
                for x in m.recurse()
                for e in getattr(x, "expressions", [])
            }
        ),
    )


def pedal(band, end):
    """Down while the harmony holds; up where a new note would rub against what is still sounding, and where the piano is silent"""
    on = sorted({q for q, *_ in band})
    out = []
    start = None
    held = {}
    for q in on:
        new = [n for a, _, n in band if a == q]
        still = [n for a, d, n in band if a < q < a + d - 1e-6]
        rub = any(abs(a - b) in (1, 2, 10, 11, 13, 14) for a in new for b in held if a != b)
        gap = start is not None and not still and q - max(a + d for a, d, _ in band if a < q) > 0.24
        if start is None or (rub and q - start >= 0.5) or gap or q - start >= 6:
            if start is not None:
                out.append((start, max(0.2, (max(a + d for a, d, _ in band if a < q) if gap else q) - start)))
            start, held = q, {}
        held.update(dict.fromkeys(new))
        held.update(dict.fromkeys(still) if not held else {})
    return tuple(out + [(start, end - start)])


def build(row):
    """`sing`: (quarter, notes as the source writes them) of a tune that in the song passes from the voice to a choir, and here stays with who plays.
    `shift`: semitones, where the key is not to be chosen again. `tail`: bars after the last one, for an ending of our own"""
    num, pid, title, subtitle, by, bpm, mood, about, o = row
    d = json.loads((SRC / f"{pid}.json").read_text(encoding="utf-8"))
    num_, den = d["meter"]
    bar = num_ * 4 / den
    d["bars"] += o.get("tail", 0)
    end = d["bars"] * bar
    solo = [[float(F(a)), float(F(b)), n] for a, b, n in d["solo"]]
    for q, line in o.get("sing", ()):
        for x in line.split():
            n, long = x.split(":")
            solo.append([q, float(long), n])
            q += float(long)
    solo.sort(key=lambda x: x[0])
    band = [[float(F(a)), float(F(b)), n] for a, b, n in d["band"]]
    ms = [pitch(n) for *_, n in solo]
    tonic = (7 * d["sharps"]) % 12
    minor = bool(o["minor"]) if "minor" in o else d["bass"] == (tonic + 9) % 12

    def sec(q):
        return q * 60 / bpm

    best = None

    def name(pc):
        return MAJOR[pc % 12].replace("b", "-")

    from music21 import key as mkey

    def rel(k):
        return mkey.Key(k).relative.tonicPitchNameWithCase if minor else k

    for oct_ in (0, 12):
        for sh in [o["shift"]] if "shift" in o else range(-6, 8):
            lo, hi = min(ms) + sh + oct_, max(ms) + sh + oct_
            if lo < 60 or hi > 90:
                continue
            k = rel(name(tonic + sh))
            _, _, pts, _ = level.grade([[a, b, m + sh + oct_] for (a, b, _), m in zip(solo, ms)], sec, k)
            w = (
                pts
                + (0.3 * (62 - lo) if lo < 62 else 0)
                + 0.15 * max(0, hi - 81)
                + 0.06 * abs(sh)
                + 0.5 * (oct_ > 0)
            )
            if best is None or w < best[0]:
                best = (w, sh, oct_, k)
    _, sh, oct_, k = best
    mel, q = [], 0.0
    assert not (oct_ and any(c in n for *_, n in solo for c in ("B#", "Cb")))
    for a, b, n in solo:
        if a > q + 1e-6:
            mel.append(f"R:{a - q!r}")
        mel.append(f"{n[:-1]}{int(n[-1]) + oct_ // 12}:{b!r}")
        q = a + b
    if end - q > 1e-6:
        mel.append(f"R:{end - q!r}")
    loud = d["loud"] or [[0, 1]]
    lv = [next((v for b, v in reversed(loud) if b <= i + 0.5), loud[0][1]) for i in range(d["bars"])]
    secs = []
    for v in lv:
        if secs and (secs[-1].level == v or secs[-1].bars < 2):
            secs[-1].bars += 1
        else:
            secs.append(S(1, v))
    if len(secs) > 1 and secs[-1].bars < 2:
        secs[-2].bars += secs.pop().bars
    move = [[a, b, n + sh] for a, b, n in band]
    pal, amb = PAL[mood]
    return Piece(
        id=pid,
        title=title,
        composer=by,
        collection=o.get("coll", SONG),
        bpm=bpm,
        meter=(num_, den),
        key=k,
        wkey=rel(name(tonic)) if sh else "",
        shift=sh,
        melody=" ".join(mel),
        chords=" | ".join(["C"] * d["bars"]),
        sections=secs,
        style="song",
        beat=1.5 if den == 8 and num_ % 3 == 0 and num_ > 3 else 4 / den,
        subtitle=subtitle,
        about=about,
        palette=pal,
        ambience=amb,
        rubato=0,
        ritard=1.5,
        level=o.get("level", 0),
        rights=RIGHTS.format(num),
        band={"piano": move},
        pedal=() if o.get("dry") else pedal(move, end),
    )


def pieces(ids=()):
    return [build(r) for r in LIST if (SRC / f"{r[1]}.json").exists() and (not ids or r[1] in ids)]


def keep(job):
    path, pid, o = job
    try:
        d = extract(path, **{k: o[k] for k in ("order", "staves", "last", "small") if k in o})
        (SRC / f"{pid}.json").write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
        return f"{pid:22} {d['meter']} {d['bars']} bars, {len(d['solo'])}+{len(d['band'])} notes, {d['sharps']} sharps ({d['keys']} signatures), {len(d['loud'])} dynamics, {d['strange']}"
    except Exception as e:
        return f"FAILED {pid} {type(e).__name__} {str(e)[:200]}"


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor

    sys.stdout.reconfigure(encoding="utf-8")
    SRC.mkdir(parents=True, exist_ok=True)
    W = Path(sys.argv[1])
    want = sys.argv[2:]
    with ProcessPoolExecutor(5) as ex:
        for r in ex.map(
            keep, [(next(W.glob(f"*{r[0]}.musicxml")), r[1], r[-1]) for r in LIST if not want or r[1] in want]
        ):
            print(r, flush=True)
