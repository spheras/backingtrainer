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
RIGHTS = "Obra en dominio público. Partitura de OpenScore Lieder Corpus (CC0), n.º {}. La voz pasa al instrumento solista; el piano es el original."
SONG, WORLD, XMAS = "Canciones de concierto", "Canciones del mundo", "Navidad"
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

# number in the corpus | id | title | subtitle | composer | quarters a minute | colours | about | options: collection, dry (no pedal), minor, level (when the notes look easier than they are), order, staves, last (see `extract`)
LIST = [
    (
        6491461,
        "marmota",
        "La marmota",
        "Marmotte, Op. 52 n.º 7",
        "Ludwig van Beethoven",
        92,
        "wood",
        "Un niño saboyano va de pueblo en pueblo con su marmota amaestrada. Beethoven la escribió muy joven.",
        dict(order=[(0, 20), (0, 20)]),
    ),
    (
        5045654,
        "una-nota",
        "Una sola nota",
        "Ein Ton, Op. 3 n.º 3",
        "Peter Cornelius",
        66,
        "night",
        "Tocas la misma nota de principio a fin. Todo lo demás lo hace el piano: escucha cómo cambia de color.",
        {},
    ),
    (
        5054946,
        "nana-cornelius",
        "Nana de Cornelius",
        "Wiegenlied, Op. 1 n.º 3",
        "Peter Cornelius",
        72,
        "night",
        "Una nana corta y sencilla que se balancea sin prisa.",
        dict(order=[(0, 15), (0, 14), (16, 16)]),
    ),
    (
        7006856,
        "arbol-navidad",
        "El árbol de Navidad",
        "Christbaum, Op. 8 n.º 1",
        "Peter Cornelius",
        96,
        "snow",
        "La primera de las canciones de Navidad de Cornelius: el árbol que se enciende.",
        dict(coll=XMAS),
    ),
    (
        7011202,
        "tres-reyes",
        "Los tres Reyes",
        "Die Könige, Op. 8 n.º 3",
        "Peter Cornelius",
        66,
        "night",
        "Mientras tú cuentas el viaje de los Reyes, el piano toca por debajo un coral antiguo.",
        dict(coll=XMAS),
    ),
    (
        6910499,
        "estrella-belen",
        "La estrella de Belén",
        "Betlehems stjärna",
        "Alice Tegnér",
        80,
        "snow",
        "El villancico que se canta en Suecia cada Navidad.",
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
        "Tres ángeles han venido esta noche a traerme cosas muy bonitas. Muy querida en Francia.",
        dict(coll=XMAS, level=2),
    ),
    (
        6650166,
        "aloha-oe",
        "Aloha ʻOe",
        "Hawái, 1878",
        "Reina Liliʻuokalani",
        84,
        "water",
        "La despedida más famosa del Pacífico la escribió la última reina de Hawái.",
        dict(coll=WORLD, staves=[0, 3, 4], order=[(0, 22), (0, 22)]),
    ),
    (
        6445119,
        "doncella-lodi",
        "La doncella de Lodi",
        "The Maid of Lodi",
        "William Shield",
        100,
        "sun",
        "Una melodía italiana que Shield puso de moda en Londres hacia 1795.",
        {},
    ),
    (
        5087944,
        "violetas",
        "Las violetas",
        "Die Veilchen",
        "Louise Reichardt",
        72,
        "rose",
        "Miniatura de una compositora que vivió de sus canciones y de sus clases en Hamburgo.",
        {},
    ),
    (
        5001965,
        "flores-primavera",
        "Flores de primavera",
        "Frühlingsblumen",
        "Louise Reichardt",
        96,
        "rose",
        "Corta, clara y sin complicaciones: para tocarla con una sonrisa.",
        {},
    ),
    (
        5654342,
        "domingo",
        "Domingo",
        "Sonntag, Op. 47 n.º 3",
        BRA,
        112,
        "sun",
        "En toda la semana no he visto a mi amor; hoy, a la puerta de la iglesia, sí. Aire de canción popular.",
        {},
    ),
    (
        5098632,
        "golondrinas-brahms",
        "Se van las golondrinas",
        "Volkslied, Op. 7 n.º 4",
        BRA,
        76,
        "dusk",
        "Brahms joven imitando una canción del pueblo.",
        {},
    ),
    (
        5654485,
        "herrero",
        "El herrero",
        "Der Schmied, Op. 19 n.º 4",
        BRA,
        138,
        "party",
        "El piano es el martillo; tú, quien lo oye desde la ventana. Enérgica y muy corta.",
        dict(dry=1),
    ),
    (
        5004731,
        "caminar",
        "Caminar",
        "Das Wandern, La bella molinera n.º 1",
        SCH,
        88,
        "wood",
        "La alegría del molinero es caminar. El arroyo no para de correr en el piano.",
        dict(dry=1),
    ),
    (
        5025982,
        "saludo-manana",
        "Saludo de la mañana",
        "Morgengruß, La bella molinera n.º 8",
        SCH,
        72,
        "sun",
        "¡Buenos días, bella molinera! Con mucha calma y el sonido limpio.",
        dict(order=[(0, 4), (6, 24), (5, 24)], last={3: 2.5, 24: 2.5}),
    ),
    (
        4985931,
        "nana-arroyo",
        "Nana del arroyo",
        "Des Baches Wiegenlied, La bella molinera n.º 20",
        SCH,
        72,
        "water",
        "El arroyo canta para que el molinero descanse. El final del ciclo.",
        {},
    ),
    (
        5004835,
        "serenata-schubert",
        "Serenata",
        "Ständchen, D. 957",
        SCH,
        66,
        "night",
        "Mis canciones te suplican en la noche. El piano hace de guitarra bajo el balcón.",
        {},
    ),
    (
        5133353,
        "serenata-shakespeare",
        "Escucha a la alondra",
        "Ständchen, D. 889",
        SCH,
        108,
        "sun",
        "Versos de Shakespeare para despertar a alguien. Ligera como el pájaro.",
        dict(dry=1),
    ),
    (
        6180725,
        "a-la-musica",
        "A la música",
        "An die Musik, D. 547",
        SCH,
        72,
        "dusk",
        "Una carta de agradecimiento a la música, en dos estrofas. De lo más bonito que hay para trabajar la línea.",
        {},
    ),
    (
        6900961,
        "trucha",
        "La trucha",
        "Die Forelle, D. 550",
        SCH,
        76,
        "water",
        "La trucha juega en el agua clara: la oyes saltar en el piano.",
        {},
    ),
    (
        5014023,
        "organillero",
        "El organillero",
        "Der Leiermann, Viaje de invierno n.º 24",
        SCH,
        66,
        "snow",
        "Un viejo toca descalzo sobre el hielo y nadie lo escucha. Casi nada en el papel y todo en el aire.",
        dict(level=2),
    ),
    (
        4919879,
        "eres-el-reposo",
        "Eres el reposo",
        "Du bist die Ruh, D. 776",
        SCH,
        33,
        "night",
        "Muy lenta y muy desnuda. Las dos subidas del final son una prueba de sonido.",
        dict(level=3),
    ),
    (
        6486443,
        "canto-caminante",
        "Canto nocturno del caminante",
        "Wandrers Nachtlied, D. 768",
        SCH,
        44,
        "wood",
        "Sobre todas las cumbres hay calma. Catorce compases perfectos.",
        dict(level=2),
    ),
    (
        5098612,
        "pescadora",
        "La muchacha pescadora",
        "Das Fischermädchen, D. 957",
        SCH,
        100,
        "water",
        "Una barcarola: deja que el seis por ocho te meza.",
        {},
    ),
    (
        4985965,
        "junto-al-mar",
        "Junto al mar",
        "Am Meer, D. 957",
        SCH,
        66,
        "dusk",
        "Frases largas sobre acordes muy quietos, y dos tormentas.",
        {},
    ),
    (
        4978382,
        "no-guardo-rencor",
        "No te guardo rencor",
        "Ich grolle nicht, Op. 48 n.º 7",
        SCHU,
        84,
        "dusk",
        "Dice que no guarda rencor, pero el piano martillea cada corchea. Mucho sonido.",
        {"small": True},
    ),
    (
        4987640,
        "noche-de-luna",
        "Noche de luna",
        "Mondnacht, Op. 39 n.º 5",
        SCHU,
        48,
        "night",
        "Era como si el cielo hubiera besado la tierra en silencio. La misma frase, cada vez más lejos.",
        dict(level=3),
    ),
    (
        6885211,
        "dedicatoria",
        "Dedicatoria",
        "Widmung, Op. 25 n.º 1",
        SCHU,
        144,
        "rose",
        "El regalo de boda de Schumann a Clara. Impulso, calma en el centro, e impulso otra vez.",
        {"small": True},
    ),
    (
        6891758,
        "nogal",
        "El nogal",
        "Der Nussbaum, Op. 25 n.º 3",
        SCHU,
        84,
        "wood",
        "El árbol susurra delante de la casa: tú y el piano os pasáis la misma frase.",
        dict(level=3),
    ),
    (
        6909797,
        "flor-de-loto",
        "La flor de loto",
        "Die Lotosblume, Op. 25 n.º 7",
        SCHU,
        104,
        "night",
        "La flor teme al sol y se abre para la luna. Una sola curva de principio a fin.",
        dict(level=3),
    ),
    (
        6917116,
        "nana-escocesa",
        "Nana de las tierras altas",
        "Hochländisches Wiegenlied, Op. 25 n.º 14",
        SCHU,
        76,
        "wood",
        "Schumann imagina una nana escocesa sobre versos de Robert Burns.",
        dict(order=[(0, 13), (1, 13)]),
    ),
    (
        5000397,
        "si-amas-belleza",
        "Si amas la belleza",
        "Liebst du um Schönheit, Op. 12 n.º 4",
        "Clara Schumann",
        88,
        "rose",
        "Si amas la belleza, no me ames a mí: ama al sol. Una de las mejores canciones de Clara Schumann.",
        dict(level=2),
    ),
    (
        4919673,
        "lorelei",
        "Lorelei",
        "Lorelei",
        "Clara Schumann",
        132,
        "water",
        "La sirena del Rin y el barquero que mira hacia arriba. Tensión hasta el último compás.",
        dict(minor=1, level=3),
    ),
    (
        5004640,
        "rosas-palidas",
        "¿Por qué están tan pálidas las rosas?",
        "Warum sind denn die Rosen so blass, Op. 1 n.º 3",
        "Fanny Hensel",
        72,
        "rose",
        "De la hermana de Mendelssohn, que durante años publicó con el nombre de él.",
        dict(minor=1),
    ),
    (
        5101299,
        "cancion-mayo",
        "Canción de mayo",
        "Mayenlied, Op. 1 n.º 4",
        "Fanny Hensel",
        116,
        "sun",
        "Mayo de verdad: ligera, luminosa y con prisa por salir al campo.",
        {},
    ),
    (
        6465778,
        "pastoral-haydn",
        "Canción pastoral",
        "My mother bids me bind my hair, Hob. XXVIa:27",
        "Joseph Haydn",
        78,
        "wood",
        "Haydn escribió estas canciones en Londres, para casas con piano y buenos aficionados.",
        {},
    ),
    (
        6474469,
        "nunca-dijo",
        "Nunca confesó su amor",
        "She never told her love, Hob. XXVIa:34",
        "Joseph Haydn",
        50,
        "dusk",
        "Shakespeare en muy pocas palabras. Los silencios cuentan tanto como las notas.",
        dict(level=3),
    ),
    (
        6810863,
        "tras-un-sueno",
        "Después de un sueño",
        "Après un rêve, Op. 7 n.º 1",
        "Gabriel Fauré",
        63,
        "dusk",
        "Imprescindible. La melodía flota sobre corcheas iguales: cuenta por dentro y no corras.",
        dict(level=3),
    ),
    (
        6986302,
        "je-te-veux",
        "Je te veux",
        "Vals cantado, 1903",
        "Erik Satie",
        176,
        "party",
        "El vals de café-concierto de Satie. Elegante, con un punto de descaro.",
        dict(order=[(0, 36), (46, 77), (5, 34), (37, 38), (78, 109), (5, 34), (39, 45)]),
    ),
    (
        6987705,
        "diva-imperio",
        "La diva del Empire",
        "Marcha cantada, 1904",
        "Erik Satie",
        92,
        "party",
        "Ritmo de cakewalk recién llegado de América. Las síncopas, muy secas.",
        dict(dry=1),
    ),
    (
        6205441,
        "acorde-perdido",
        "El acorde perdido",
        "The Lost Chord, 1877",
        "Arthur Sullivan",
        76,
        "dusk",
        "Sentado al órgano, encontró un acorde que no volvió a oír. Fue la canción más vendida de su época.",
        dict(level=2),
    ),
    (
        5026092,
        "suenos-wagner",
        "Sueños",
        "Träume, Wesendonck-Lieder n.º 5",
        "Richard Wagner",
        54,
        "night",
        "El boceto del gran dúo de Tristán e Isolda. Un hilo de sonido sobre acordes que laten.",
        {},
    ),
    (
        6611337,
        "fado-coimbra",
        "Fado de las tricanas de Coímbra",
        "Fado das tricanas",
        "Chiquinha Gonzaga",
        76,
        "dusk",
        "De la primera mujer que dirigió una orquesta en Brasil.",
        dict(coll=WORLD, dry=1, order=[(0, 32), (0, 30), (33, 34)]),
    ),
    (
        6611874,
        "trigueira",
        "Trigueira",
        "Canción brasileña",
        "Chiquinha Gonzaga",
        80,
        "party",
        "Aire de habanera, con el piano marcando el paso.",
        dict(coll=WORLD, dry=1),
    ),
    (
        6641589,
        "habanera-viardot",
        "Habanera",
        "Havanaise",
        "Pauline Viardot",
        72,
        "party",
        "Viardot era hija de Manuel García, de Sevilla. Tres partes, y cada una con más adornos que la anterior.",
        dict(dry=1),
    ),
    (
        6456450,
        "cancion-marinero",
        "Canción del marinero",
        "Sailor’s Song, Hob. XXVIa:31",
        "Joseph Haydn",
        112,
        "party",
        "Cañones, velas y mucha energía: el piano hace de tormenta.",
        dict(dry=1),
    ),
    (
        6236155,
        "cancion-pastor",
        "La canción del pastor",
        "The Shepherd’s Song, Op. 16 n.º 1",
        "Edward Elgar",
        88,
        "sun",
        "Una tarde de verano en el campo inglés, años antes de sus grandes obras.",
        {},
    ),
    (
        5079394,
        "venecia",
        "Venecia",
        "Venise",
        "Charles Gounod",
        84,
        "water",
        "En la Venecia roja no se mueve ni una barca. El agua está toda en el piano.",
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
    first = [m for m in parts[0].getElementsByClass("Measure")]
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
    num, pid, title, subtitle, by, bpm, mood, about, o = row
    d = json.loads((SRC / f"{pid}.json").read_text(encoding="utf-8"))
    num_, den = d["meter"]
    bar = num_ * 4 / den
    end = d["bars"] * bar
    solo = [[float(F(a)), float(F(b)), n] for a, b, n in d["solo"]]
    band = [[float(F(a)), float(F(b)), n] for a, b, n in d["band"]]
    ms = [pitch(n) for *_, n in solo]
    tonic = (7 * d["sharps"]) % 12
    minor = bool(o["minor"]) if "minor" in o else d["bass"] == (tonic + 9) % 12
    sec = lambda q: q * 60 / bpm
    best = None
    name = lambda pc: MAJOR[pc % 12].replace("b", "-")
    from music21 import key as mkey

    rel = lambda k: mkey.Key(k).relative.tonicPitchNameWithCase if minor else k
    for oct_ in (0, 12):
        for sh in range(-6, 8):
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
        rubato=0.5,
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
