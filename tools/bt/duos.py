"""Duets for two flutes and studies for one, copied by hand from old editions (scores/abc, see copied.py). Nothing is recorded: the app plays the voices with its own flute.
python -m bt.duos [id ...]"""

import json
import re
import sys
from pathlib import Path

import numpy as np

from . import build, continuo, copied, level, render, score, voice
from .recipe import fingerprint

HERE = Path(__file__).resolve().parent.parent / "scores/abc"
LEAD = 0.6
KOEHLER = "Edición antigua en dominio público: 40 dúos progresivos op. 55 de Ernesto Köhler (Zimmermann, Leipzig), copiada nota a nota para esta app del ejemplar de la biblioteca Sibley (Universidad de Rochester)."
LIST = [
    dict(
        id="koehler-andante",
        level=3,
        abc="koehler-55-10",
        title="Andante en Do",
        subtitle="Dúo n.º 10, op. 55",
        composer="Ernesto Köhler",
        bpm=80,
        palette=("#1c3b57", "#6fa3b8", "#ffe8bd"),
        ambience="petals",
        rights=KOEHLER,
        about="Una voz canta y la otra la mece con acordes desplegados. Aprende las dos: en la segunda, que las corcheas suenen iguales y sin acentos.",
    ),
    dict(
        id="koehler-moderato",
        level=3,
        abc="koehler-55-11",
        title="Moderato con gracia",
        subtitle="Dúo n.º 11, op. 55",
        composer="Ernesto Köhler",
        bpm=100,
        palette=("#3d2352", "#a06fb0", "#ffe3cf"),
        ambience="fireflies",
        rights=KOEHLER,
        about="Las dos flautas se persiguen: lo que toca una lo repite la otra ocho compases después. Atención a las notas cortas entre silencios y al becuadro después del ritardando.",
    ),
    dict(
        id="koehler-cancion-alemana",
        level=3,
        abc="koehler-55-17",
        title="Canción alemana",
        subtitle="Dúo n.º 17, op. 55",
        composer="Ernesto Köhler",
        bpm=112,
        palette=("#27503a", "#86ad6a", "#fff0c2"),
        ambience="petals",
        rights=KOEHLER,
        about="Una melodía popular con sus variaciones, a ritmo de vals. En la mitad las voces se cambian los papeles: la melodía pasa a la grave y la otra adorna por arriba.",
    ),
    dict(
        id="mozart-non-piu-andrai",
        level=4,
        abc="koehler-55-18",
        title="Non più andrai",
        subtitle="Las bodas de Fígaro, a dúo",
        composer="Wolfgang Amadeus Mozart",
        bpm=112,
        palette=("#5a1f28", "#c2714f", "#ffe9b8"),
        ambience="confetti",
        rights=KOEHLER,
        about="El aria con la que Fígaro manda al joven Cherubino a la guerra, arreglada para dos flautas por Köhler. Ritmo de marcha: los puntillos bien marcados y los tresillos ligeros.",
    ),
    dict(
        id="koehler-lamentoso",
        level=4,
        abc="koehler-55-22",
        title="Andantino lamentoso",
        subtitle="Dúo n.º 22, op. 55",
        composer="Ernesto Köhler",
        bpm=78,
        beat=1.5,
        palette=("#101f3d", "#5b78b5", "#f8dcc0"),
        ambience="stars",
        rights=KOEHLER,
        about="El más expresivo de la colección. La primera voz suspira de dos en dos; en la parte central, la segunda va en semicorcheas ligadas de seis en seis. Sin correr.",
    ),
    dict(
        id="chopin-mazurca-duo",
        level=4,
        abc="koehler-55-25",
        title="Mazurca",
        subtitle="Op. 7 n.º 1, a dúo",
        composer="Fryderyk Chopin",
        bpm=152,
        palette=("#4b2140", "#c9668a", "#ffe6c9"),
        ambience="petals",
        rights=KOEHLER,
        about="La mazurca más famosa de Chopin para dos flautas, en Do mayor. Puntillos con brío, tresillo ligero y el peso en el segundo o el tercer tiempo, como en el baile.",
    ),
]
LLEDO = "Obra en dominio público. Edición de Llorenç Lledó en LilyPond, con licencia CC BY-SA 4.0, pasada a esta app."
TELEMANN = dict(composer="Georg Philipp Telemann", rights=LLEDO, collection="Flauta sola")
# tempo: another speed from that bar on, counted as played
for n, key, look, moves in [
    (
        2,
        "La menor",
        dict(palette=("#26203f", "#8a6fa8", "#ffe2c4"), ambience="stars"),
        [
            (
                "Grave y Vivace",
                4,
                dict(bpm=54, tempo={12: 108}),
                "Once compases lentos y libres, como quien empieza a contar algo, y de pronto un Vivace a dos voces: tu flauta hace la grave y la aguda. Toca cada una con su propio color.",
            ),
            (
                "Adagio",
                4,
                dict(bpm=44),
                "Nueve compases en Do mayor, llenos de adornos escritos. Cuenta en corcheas al principio: los tresillos y las fusas han de sonar improvisados, pero caen a tiempo.",
            ),
            (
                "Allegro",
                4,
                dict(bpm=88),
                "Una danza con sus dos repeticiones. Busca las notas graves que hacen de bajo y apóyate en ellas; lo demás, ligero.",
            ),
        ],
    ),
    (
        6,
        "Re menor",
        dict(palette=("#3a1a1a", "#b0603f", "#ffe7bf"), ambience="petals"),
        [
            (
                "Dolce",
                4,
                dict(bpm=66),
                "La flauta canta y se acompaña a sí misma: el Re grave es el bajo, y las corcheas ligadas, la melodía. Respira después de cada bajo y nunca en mitad de la ligadura.",
            ),
            (
                "Allegro",
                5,
                dict(bpm=92),
                "Una fuga para una sola flauta. El tema son las seis primeras notas: cada vez que vuelva, arriba o abajo, que se reconozca.",
            ),
            (
                "Spirituoso",
                3,
                dict(bpm=168, beat=2),
                "Un rondó: el estribillo vuelve siempre igual y entre medias hay tres paseos distintos. Es la puerta de entrada a estas fantasías; empieza por aquí.",
            ),
        ],
    ),
    (
        8,
        "Mi menor",
        dict(palette=("#132f3a", "#4f93a0", "#f6e6c2"), ambience="fireflies"),
        [
            (
                "Largo",
                5,
                dict(bpm=46),
                "Dos voces que se contestan a saltos. Practica solo las notas graves, luego solo las agudas, y júntalas al final. Los compases marcados piano son un eco.",
            ),
            (
                "Spirituoso",
                5,
                dict(bpm=120, beat=1.5),
                "Una giga, siempre de tres en tres. Las dos primeras notas, cortas y firmes, anuncian el tema cada vez que vuelve. Decide de antemano dónde respiras.",
            ),
            (
                "Allegro",
                4,
                dict(bpm=104),
                "Una danza a contrapié: el acento cae donde no se espera, en la segunda corchea. Cuenta bien los tres tiempos y deja que la nota larga empuje.",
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
            title=f"Fantasía n.º {n} · {k}",
            subtitle=f"{key} · {name}",
            key="C" if (n, k) == (2, 2) else {2: "a", 6: "d", 8: "e"}[n],
            level=lvl,
            about=about,
        )
        for k, (name, lvl, how, about) in enumerate(moves, 1)
    ]
ANDERSEN = dict(
    composer="Joachim Andersen",
    collection="Estudios",
    palette=("#1d3b34", "#6fa58c", "#fbeecb"),
    ambience="petals",
    rights="Edición antigua en dominio público: 18 pequeños estudios op. 41 de Joachim Andersen (Leichssenring, Hamburgo), copiada nota a nota para esta app del ejemplar de la Biblioteca Real de Dinamarca.",
)
LIST += [
    dict(
        ANDERSEN,
        id=f"andersen-41-{n}",
        abc=f"andersen-41-{n:02}",
        title=f"Estudio n.º {n}",
        subtitle=f"{key} · {name}",
        bpm=bpm,
        level=lvl,
        about=about,
    )
    for n, key, name, bpm, lvl, about in [
        (
            1,
            "Do mayor",
            "Moderato",
            76,
            4,
            "Escalas que suben como un suspiro y bajan de un tirón. Busca que las dieciséis semicorcheas suenen iguales; si alguna se atropella, baja la velocidad y sube después de cinco en cinco.",
        ),
        (
            3,
            "Sol mayor",
            "Andantino",
            80,
            4,
            "Todo en tresillos, con un arco grande en cada uno. La nota de abajo es el bajo: apóyala y deja que la de arriba salga sola, sin apretar los labios.",
        ),
        (
            4,
            "Mi menor",
            "Allegro animato",
            126,
            4,
            "Cuatro notas picadas y una respuesta ligada, una y otra vez. Es para la lengua: corta, ligera y siempre en el mismo sitio.",
        ),
        (
            8,
            "Fa sostenido menor",
            "Allegretto",
            100,
            3,
            "Casi una canción sin palabras. Tres sostenidos y muchos accidentales que tiran de una nota a la otra: escucha adónde quieren ir.",
        ),
    ]
]
BACH = dict(
    composer="Johann Sebastian Bach",
    collection="Flauta sola",
    palette=("#3b2a1a", "#a98550", "#fff0d0"),
    ambience="fireflies",
    rights="Obra en dominio público. Edición de Jacob Shapiro en Mutopia a partir del manuscrito, CC0.",
)
LIST += [
    dict(
        BACH,
        id=f"bach-partita-{k}",
        abc=f"bach-1013-{k}",
        title=f"Partita en La menor · {k}",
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
            "La gran obra para flauta sola del Barroco. No hay un solo sitio previsto para respirar: marca los tuyos con lápiz antes de empezar, siempre después de una nota de llegada.",
        ),
        (
            2,
            "Corrente",
            84,
            5,
            "Corre, como dice su nombre, pero en tres. Los saltos esconden dos o tres voces: toca primero solo la primera nota de cada grupo y oirás la melodía.",
        ),
        (
            3,
            "Sarabande",
            56,
            4,
            "La puerta de entrada a la partita: lenta, noble y muy cantable. El segundo tiempo pesa más que el primero. Con las repeticiones, para adornar un poco la segunda vez.",
        ),
        (
            4,
            "Bourrée anglaise",
            80,
            5,
            "Un baile con carácter para terminar. Las corcheas, sueltas; las semicorcheas, ligeras. Cada frase empieza antes del compás: que se note el impulso.",
        ),
    ]
]
LIST += [
    dict(
        id="quantz-capricho",
        abc="quantz-capricho",
        title="Capricho en Re",
        subtitle="Para flauta sola",
        composer="Johann Joachim Quantz",
        collection="Flauta sola",
        bpm=84,
        level=5,
        palette=("#20304f", "#7f93c7", "#ffe9c0"),
        ambience="petals",
        rights="Obra en dominio público. Edición de Björn Sothmann en Mutopia a partir del manuscrito de Copenhague, con licencia CC BY-SA 4.0, pasada a esta app.",
        about="Del maestro de flauta de Federico el Grande. Escalas y arpegios en Re mayor, la tonalidad más cómoda del instrumento: un calentamiento de lujo.",
    )
]
FORCE = {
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
                        elif "a tempo" in w:
                            marks.append((q, "back"))
        marks = sorted(set(marks))
        stop = [q for q, k in marks if k == "back"]
        for q, k in marks:
            if k == "slow":
                to = min([x for x in stop if x > q] or [q + bar])
                i = (g >= q) & (g < to)
                f[i] = np.minimum(f[i], 1 - 0.32 * ((g[i] - q) / (to - q)) ** 0.8)
        held = {
            (float(n.q), float(n.q + n.d)) for v in voices for b in v for n in b.notes if "fermata" in n.marks
        }
        last = (g > end - bar) & (f == 1)
        f[last] = 1 - 0.3 * (g[last] - end + bar) / bar
        for a, b in held:
            f[(g >= a - 1e-6) & (g < b - 1e-6)] *= 0.5 if b - a < 2 else 0.7
        bpm = np.full(len(g), float(o["bpm"]))
        for n, x in o.get("tempo", {}).items():
            new = float(voices[0][n - 1].q)
            bpm[g >= new - 1e-6] = x
            near = (g >= new - bar) & (g < new - 1e-6)
            f[near] = 1 - 0.25 * (g[near] - new + bar) / bar
        self.g, self.t = g, LEAD + np.r_[0, np.cumsum(st * 60 / (bpm * f)[:-1])]

    def __call__(self, q):
        return float(np.interp(q, self.g, self.t))


def performed(bars, sec, beat):
    """-> the notes of the score [q, d, midi, strength], ties joined, and the same as they are played, with their ornaments, staccatos and breaths"""
    N = [n for b in bars for n in b.notes]
    start = {id(n): float(b.q) for b in bars for n in b.notes}
    out, sung = [], []
    force, hair, slurs, tied, k = FORCE["mf"], None, 0, False, 0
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
            inside = slurs - n.closes > 0
            if tied:
                out[-1][1] += d
                sung[-1][1] += d
                s = sung[-1]
            else:
                x = q - start[id(n)]
                g = (
                    force
                    * (1.07 if x < 0.01 else 1.02 if x % beat < 0.01 else 0.97)
                    * (1.22 if "accent" in n.marks else 1)
                    * (1 + 0.004 * (n.midi - 76))
                    * (1 + 0.03 * rnd.standard_normal())
                    * (1 if n.d > 0.3 else 0.94)
                )
                out.append([q, d, n.midi, g])
                long = d
                if "staccato" in n.marks:
                    long = min(d * 0.5, 0.5)
                elif not inside and not n.tie:
                    long = d * 0.9
                for j, y in enumerate(n.grace):  # just before the beat, taken from the note before
                    w = 0.085 / (sec(q) - sec(q - 0.25) if q >= 0.25 else 0.15) * 0.25
                    m = PCS(y)
                    a = q - w * (len(n.grace) - j)
                    if a < 0:
                        continue
                    if sung and sung[-1][0] + sung[-1][1] > a:
                        sung[-1][1] = max(0.03, a - sung[-1][0])
                    sung.append([a, w, m, g * 0.8])
                if "trill" in n.marks:  # from the note itself, about twelve a second, resting on the note
                    up = n.midi + next(u for u in (1, 2) if (n.midi + u) % 12 in SCALE)
                    w = d / max(4, round((sec(q + d) - sec(q)) * 11 / 2) * 2)
                    c = round(d / w)
                    for j in range(c - 1):
                        sung.append([q + j * w, w, up if j % 2 else n.midi, g * (0.95 if j % 2 else 1)])
                    sung.append([q + (c - 1) * w, d - (c - 1) * w, n.midi, g])
                else:
                    sung.append([q, long, n.midi, g])
            tied = n.tie
        else:
            tied = False
        slurs = max(0, slurs - n.closes)
    r = lambda L: [[round(a, 4), round(b, 4), m, round(float(g), 3)] for a, b, m, g in L]
    return r(out), r(sung)


PCS = lambda y: copied.PC[y[0]] + y[1] + 12 * (y[2] + 1)
SCALE = set()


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
    SCALE.clear()
    SCALE.update((7 * f + x) % 12 for f in [sh] for x in (0, 2, 4, 5, 7, 9, 11))
    beat = o.get("beat", 1)
    parts = []
    for k, bars in enumerate(voices):
        f = d / ("score2.musicxml" if k else "score.musicxml")
        copied.musicxml(head, bars, f, "Flauta" + (f" {k + 1}" if len(voices) > 1 else ""))
        solo, sung = performed(bars, sec, beat)
        seen, last, drawn = score.verify(f)
        same(o["id"], seen, solo, sum(len(n.grace) for b in bars for n in b.notes))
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
        subtitle=o["subtitle"],
        composer=o["composer"],
        collection=o.get("collection", "Dúos de flauta" if len(voices) > 1 else "Estudios"),
        kids=False,
        level=o.get("level") or lvl,
        bpm=o["bpm"],
        meter=[num, den],
        beat=beat,
        swing=False,
        key=key,
        bars=len(voices[0]),
        duration=round(long, 2),
        instrument="Flauta",
        palette=list(o["palette"]),
        ambience=o["ambience"],
        fire=[],
        about=o["about"],
        rights=o["rights"],
        credits="Sonidos: VSCO 2 Community Edition (Versilian Studios, CC0).",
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
    return f"{o['id']:26} nivel {lvl} ({pts}) {long:.0f}s {len(voices[0])} compases {score.keyname(key)} {sum(f.stat().st_size for f in d.iterdir()) / 1e3:.0f} KB  {'; '.join(why)}"


def same(id, seen, mine, tiny):
    """What Verovio draws is what was copied: every note at its moment, and beyond them only the second halves of the ties and the ornaments"""
    want = {(round(q, 2), m) for q, _, m, _ in mine}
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
    return minor.replace("b", "-") if low.midi % 12 == (sh * 7 + 9) % 12 else major.replace("b", "-")


def recipe(o):
    return fingerprint(o, ("copied.py", "duos.py"), (HERE / f"{o['abc']}.abc",), "d")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for o in LIST:
        if len(sys.argv) < 2 or o["id"] in sys.argv[1:]:
            print(one(o), flush=True)
    build.index()
    from . import check

    sys.exit(check.main(sys.argv[1:] or [o["id"] for o in LIST]))
