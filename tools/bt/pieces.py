"""The catalogue. To add a piece, write its melody and its chords here and run  python -m bt.build <id>"""

import json
from pathlib import Path

from .music import Piece
from .music import Section as S

J = " | ".join


def rest(n):
    return f"R:{n}"


def bars(sym, n):
    return J([sym] * n)


ALL = []


def add(**k):
    ALL.append(Piece(**k))


NOCHE = ("#0b1f3a", "#2f5d8a", "#ffe3a3")
BOSQUE = ("#12343b", "#2c7a5b", "#ffb454")
AMANECER = ("#5b2a4a", "#e06c5a", "#ffd28a")
MAR = ("#0b3350", "#1f8a9e", "#ffe08a")
LILA = ("#2b2050", "#7a5cc4", "#ffc2d4")
FUEGO = ("#2a1020", "#b3382c", "#ffb23e")
CAMPO = ("#174a3a", "#5fa84f", "#ffe36e")
NIEVE = ("#16324f", "#5f9ac0", "#fff3d6")
TIERRA = ("#3a2418", "#b06a3b", "#ffd9a0")

# ───────────────────────────────── Primeros pasos (niños)
A = "B4:1 A4 G4:2 | B4:1 A4 G4:2 | G4:1 G4 A4 A4 | B4:4 | B4:1 A4 G4:2 | B4:1 A4 G4:2 | G4:1 B4 A4 A4 | G4:4"
B = "A4:1 A4 A4:2 | B4:1 B4 B4:2 | A4:1 A4 B4 A4 | G4:2 A4:2"
hA = "G | Em | G D7 | G | G | Em | G D7 | G"
add(
    id="tres-notas",
    title="Tres notas y un tren",
    composer="BackingTrainer",
    collection="Primeros pasos",
    bpm=104,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Solo Si, La y Sol",
    about="Con tres notas ya se puede tocar con una banda entera. El tren arranca, coge velocidad y llega a la estación.",
    melody=J([rest(8), A, B, A, "G4:1 R G4 R"]),
    chords=J(["G", "G D7", hA, "D7 | G | D7 | G D7", hA, "G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(8, 3), S(1, 3)],
    palette=CAMPO,
    ambience="bubbles",
    fire=(22,),
    rights="Pieza original de BackingTrainer, GPL-3.0.",
)

A = "A4:1 B4 C5 | B4:2 A4:1 | C5:1 D5 E5 | D5:3 | E5:1 D5 C5 | D5:1 C5 B4 | "
B = "C5:2 E5:1 | D5:2 B4:1 | C5:2 A4:1 | B4:3 | C5:2 E5:1 | D5:2 B4:1 | B4:1 C5 B4 | A4:3"
A1, A2 = A + "C5:1 B4 A4 | B4:3", A + "B4:1 C5 B4 | A4:3"
h = "Am | E7 | C | G | C | G | "
add(
    id="gato-tejado",
    title="El gato en el tejado",
    composer="BackingTrainer",
    collection="Primeros pasos",
    bpm=126,
    meter=(3, 4),
    key="a",
    kids=True,
    style="waltz",
    rubato=0,
    ritard=1.5,
    subtitle="Cinco notas, paso a paso",
    about="Un vals de puntillas. Las notas suben y bajan de una en una, como un gato por las tejas.",
    melody=J([rest(12), A1, A2, B, A2, "A4:1 R:2"]),
    chords=J(
        [
            "Am | Am | E7 | E7",
            h + "Am | E7",
            h + "E7 | Am",
            "F | G | Am | E7 | F | G | E7 | Am",
            h + "E7 | Am",
            "Am",
        ]
    ),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(8, 3), S(1, 3)],
    palette=LILA,
    ambience="stars",
    fire=(36,),
    rights="Pieza original de BackingTrainer, GPL-3.0.",
)

A = "G4:1 G4 D5 D5 | E5 E5 D5:2 | C5:1 C5 B4 B4 | A4 A4 G4:2"
B = "D5:1 D5 C5 C5 | B4 B4 A4:2 | D5:1 D5 C5 C5 | B4 B4 A4:2"
hA, hB = "G | C G | C G | D7 G", "G C | G D7 | G C | G D7"
add(
    id="estrellita",
    title="Estrellita, ¿dónde estás?",
    composer="Tradicional francesa",
    collection="Primeros pasos",
    bpm=104,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Ah! vous dirai-je, maman",
    about="Mozart escribió doce variaciones sobre esta melodía. Aquí la acompaña una banda de marimba, campanitas y cuerdas.",
    melody=J([rest(8), A, B, A, rest(8), B, A, "G4:1 R G5 R"]),
    chords=J(["G | D7", hA, hB, hA, "G C | G D7", hB, hA, "G"]),
    sections=[S(2, 0), S(4, 1), S(4, 2), S(4, 2), S(2, 1), S(4, 3), S(4, 3), S(1, 3)],
    palette=NOCHE,
    ambience="stars",
    fire=(20, 24),
)

R = "G4:1 A4 B4 G4 | G4 A4 B4 G4 | B4 C5 D5:2 | B4:1 C5 D5:2 | D5:.5 E5 D5 C5 B4:1 G4 | D5:.5 E5 D5 C5 B4:1 G4 | "
D = "G4:1 D4 G4:2 | G4:1 D4 G4:2"
g = "G D7 G G | G D7 G G | G | G | G | G | G D7 G G | G D7 G G"
add(
    id="martinillo",
    title="Martinillo",
    composer="Tradicional francesa",
    collection="Primeros pasos",
    bpm=108,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Frère Jacques, en canon",
    about="La segunda vez el clarinete te persigue: entra dos compases después que tú. ¡No te dejes despistar!",
    melody=J([rest(8), R + D, rest(8), R + D, D, "G4:1 R G4 R"]),
    chords=J(["G | G D7", g, "G | G D7", g, "G D7 G G | G D7 G G", "G"]),
    sections=[S(2, 0), S(8, 1), S(2, 1), S(8, 2), S(2, 3), S(1, 3)],
    extra={"clar": J([rest(4 * 14), R + D, rest(4)])},
    palette=AMANECER,
    ambience="bubbles",
    fire=(22,),
)

A = "G4:1 G4 G4 D4 | E4 E4 D4:2 | B4:1 B4 A4 A4 | "
C = "G4:1 G4 G4 D4:.5 D4 | G4:1 G4 G4:2 | G4:.5 G4 G4:1 G4:.5 G4 G4:1 | G4:.5 G4 G4 G4 G4:1 G4"
h = "G | C G | G D7 | G"
r = J([A + "G4:3 D4:1", A + "G4:3 D4:.5 D4", C, A + "G4:4"])
add(
    id="granja-pepito",
    title="En la granja de Pepito",
    composer="Tradicional",
    collection="Primeros pasos",
    bpm=138,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    swing=True,
    rubato=0,
    ritard=1,
    subtitle="Old MacDonald, con ritmo",
    about="Ía, ía, oh. Las corcheas se tocan con balanceo, como en el jazz: la primera un poco más larga que la segunda.",
    melody=J([rest(8), r, r, "G4:1 R G4 R"]),
    chords=J(["G | D7", h, h, bars("G", 4), h, h, h, bars("G", 4), h, "G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(4, 2), S(8, 2), S(4, 3), S(4, 3), S(1, 3)],
    palette=CAMPO,
    ambience="bubbles",
    fire=(34,),
)

A = "G4:1 G4 G4 A4 | B4:2 A4 | G4:1 B4 A4 A4 | G4:4"
B = "A4:1 A4 A4 A4 | E4:2 E4 | A4:1 G4 F#4 E4 | D4:4"
hA, hB = "G | G D7 | G D7 | G", "D7 | Am | A7 | D7"
add(
    id="claro-de-luna",
    title="Au clair de la lune",
    composer="Tradicional francesa",
    collection="Primeros pasos",
    bpm=96,
    meter=(4, 4),
    key="G",
    kids=True,
    style="lullaby",
    rubato=0.2,
    ritard=2,
    subtitle="A la luz de la luna",
    about="Es la primera canción grabada de la historia: en 1860, diecisiete años antes del fonógrafo de Edison.",
    melody=J([rest(8), A, A, B, A, rest(8), B, A, "G4:4"]),
    chords=J(["G | D7", hA, hA, hB, hA, "G | D7", hB, hA, "G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(4, 2), S(2, 0), S(4, 3), S(4, 3), S(1, 2)],
    palette=NOCHE,
    ambience="stars",
    fire=(24,),
)

pk = "D4:.75 D4:.25"
A = f"E4:1 D4 G4 | F#4:2 {pk} | E4:1 D4 A4 | G4:2 {pk} | D5:1 B4 G4 | F#4 E4 C5:.75 C5:.25 | B4:1 G4 A4 | "
h = "G | D7 | D7 | G | G | C | G G D7 | G"
add(
    id="cumpleanos",
    title="Cumpleaños feliz",
    composer="Patty y Mildred Hill",
    collection="Fiesta",
    bpm=126,
    meter=(3, 4),
    key="G",
    kids=True,
    style="waltz",
    rubato=0.15,
    ritard=2,
    subtitle="Para tocar con tarta delante",
    about="Apréndela y serás imprescindible en todas las fiestas. Va tres veces, cada vez con más orquesta.",
    melody=J([rest(9), f"R:2 {pk}", A + f"G4:2 {pk}", A + f"G4:2 {pk}", A + "G4:3", "G4:1 R:2"]),
    chords=J(["G | G | D7 | D7", h, h, h, "G"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(1, 4)],
    palette=AMANECER,
    ambience="confetti",
    fire=(20, 26, 28),
)

# ───────────────────────────────── Navidad
V = "D4:1 B4 A4 G4 | D4:3 D4:.5 D4 | D4:1 B4 A4 G4 | E4:4 | E4:1 C5 B4 A4 | F#4:4 | D5:1 D5 C5 A4 | B4:4 | D4:1 B4 A4 G4 | D4:4 | D4:1 B4 A4 G4 | E4:3 E4:1 | E4:1 C5 B4 A4 | D5 D5 D5 D5 | E5 D5 C5 A4 | G4:2 D5:2"
C = "B4:1 B4 B4:2 | B4:1 B4 B4:2 | B4:1 D5 G4:1.5 A4:.5 | B4:4 | C5:1 C5 C5:1.5 C5:.5 | C5:1 B4 B4 B4:.5 B4 | "
C1, C2 = C + "B4:1 A4 A4 B4 | A4:2 D5:2", C + "D5:1 D5 C5 A4 | G4:4"
h = "G | G | G | G | C | G | "
add(
    id="jingle-bells",
    title="Jingle Bells",
    composer="James Lord Pierpont",
    collection="Navidad",
    bpm=176,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Con cascabeles",
    about="Nació en 1857 para el Día de Acción de Gracias, no para Navidad. Primero la estrofa y luego el estribillo dos veces.",
    melody=J([rest(16), V, C1, C2, C1, C2, "G4:1 R G5 R"]),
    chords=J(
        [
            "G | G | D7 | D7",
            "G | G | G | C | C | D7 | D7 | G | G | G | G | C | Am | D7 | D7 | G",
            h + "A7 | D7",
            h + "D7 | G",
            h + "A7 | D7",
            h + "D7 | G",
            "G",
        ]
    ),
    sections=[S(4, 0), S(16, 1), S(16, 2), S(16, 3), S(1, 3)],
    extra={"bells": True},
    palette=NIEVE,
    ambience="snow",
    fire=(36, 44, 52),
)

A = "D5:1.5 E5:.5 D5:1 | B4:3 | D5:1.5 E5:.5 D5:1 | B4:3 | A5:2 A5:1 | F#5:3 | G5:2 G5:1 | D5:3 | E5:2 E5:1 | G5:1.5 F#5:.5 E5:1 | D5:1.5 E5:.5 D5:1 | B4:3 | E5:2 E5:1 | G5:1.5 F#5:.5 E5:1 | D5:1.5 E5:.5 D5:1 | B4:3 | A5:2 A5:1 | C6:1.5 A5:.5 F#5:1 | G5:3 | B5:3 | G5:1 D5 B4 | D5:1.5 C5:.5 A4:1 | "
h = "G | G | G | G | D7 | D7 | G | G | C | C | G | G | C | C | G | G | D7 | D7 | G | G | G | D7 | G | G"
add(
    id="noche-de-paz",
    title="Noche de paz",
    composer="Franz Xaver Gruber",
    collection="Navidad",
    bpm=92,
    meter=(3, 4),
    key="G",
    style="lullaby",
    rubato=0.5,
    ritard=3,
    subtitle="Stille Nacht, 1818",
    about="Se estrenó en la Nochebuena de 1818, en Oberndorf, con una guitarra. Respira al final de cada verso.",
    melody=J([rest(12), A + "G4:3 | R:3", A + "G4:6"]),
    chords=J(["G | G | D7 | D7", h, h]),
    sections=[S(4, 0), S(8, 1), S(8, 1), S(8, 2), S(8, 2), S(8, 3), S(8, 3)],
    palette=NIEVE,
    ambience="snow",
    fire=(47,),
)

# ───────────────────────────────── Canciones del mundo
O1 = "B4:1 B4 C5 D5 | D5 C5 B4 A4 | G4 G4 A4 B4 | "
O2 = "A4:1 A4 B4 G4 | A4:1 B4:.5 C5 B4:1 G4 | A4:1 B4:.5 C5 B4:1 A4 | G4:1 A4 D4:2"
A1, A2 = O1 + "B4:1.5 A4:.5 A4:2", O1 + "A4:1.5 G4:.5 G4:2"
h = "G | G D7 | G | "
hB = "D7 G | D7 G | D7 G | Em D7"
add(
    id="oda-alegria",
    title="Oda a la alegría",
    composer="Ludwig van Beethoven",
    collection="Grandes melodías",
    bpm=112,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="De la Novena sinfonía",
    about="Beethoven estaba completamente sordo cuando la escribió. Hoy es el himno de Europa.",
    melody=J([rest(8), A1, A2, O2, A2, O2, A2, "G4:1 R G5 R"]),
    chords=J(["G | D7", h + "G D7", h + "D7 G", hB, h + "D7 G", hB, h + "D7 G", "G"]),
    sections=[S(2, 0), S(8, 1), S(8, 2), S(8, 3), S(1, 3)],
    palette=AMANECER,
    ambience="confetti",
    fire=(18, 26),
)

A = "D5:4 | R:1 G4 B4 C5 | D5:4 | R:1 G4 B4 C5 | D5:2 B4 | G4 B4 | A4:4 | R:1 B4 B4 A4 | G4:3 G4:1 | B4:2 D5:1 D5 | C5:4 | R:2 B4:1 C5 | D5:2 B4 | G4 A4 | G4:4 | "
I = "D5:1 D5:.5 E5 D5:1 B4 | R:1 G4:.5 A4 B4:1 C5 | D5:1 D5:.5 E5 G5:1 E5 | D5:.5 B4 G4:1 B4 C5 | D5:.5 E5 D5 B4 C5:1 B4 | G4:.5 A4 B4 D5 E5:1 D5 | C5:1.5 A4:.5 F#4:1 A4 | D5:.5 C5 B4 A4 B4:1 A4 | G4:1 B4:.5 D5 G5:2 | F5:1 D5:.5 B4 D5:1 F5 | E5:1.5 C5:.5 E5:1 G5 | Eb5:1.5 C5:.5 Eb5:1 C5 | D5:.5 E5 D5 B4 G4:1 B4 | A4:.5 B4 C5 E5 D5:1 F#4 | G4:3 R:1 | R:1 G4 B4 C5"
h = "G | G | G | G | G | G | D7 | D7 | G | G7 | C | Cm | G | D7 | G | "
add(
    id="when-the-saints",
    title="When the Saints",
    composer="Tradicional de Nueva Orleans",
    collection="Jazz y swing",
    bpm=164,
    meter=(4, 4),
    key="G",
    style="swing",
    swing=True,
    rubato=0,
    ritard=2,
    subtitle="Con solo escrito",
    about="Tema, un solo escrito nota a nota y tema otra vez, como en un club. Las corcheas van con swing.",
    melody=J([rest(12), "R:1 G4 B4 C5", A + "R:1 G4 B4 C5", I, A + "R:4", "G5:1 R:3"]),
    chords=J(["G | Em | Am | D7", h + "D7", h + "D7", h + "D7", "G"]),
    sections=[S(4, 0), S(16, 1), S(16, 2), S(16, 3), S(1, 4)],
    palette=FUEGO,
    ambience="sparks",
    fire=(36, 52),
)

g = "G4:2 B4:.5 G4 | B4:2 A4:1 | G4:2 E4:1 | D4:2 D4:1 | G4:2 B4:.5 G4 | B4:2 A4:1 | D5:5 B4:1 | D5:2 B4:.5 G4 | B4:2 A4:1 | G4:2 E4:1 | D4:2 D4:1 | G4:2 B4:.5 G4 | B4:2 A4:1 | G4:3 | R:2 D4:1"
g2 = "G4:1.5 A4:.5 B4 G4 | B4:1 C5:.5 B4 A4:1 | G4:1.5 F#4:.5 E4:1 | D4:2 D4:1 | G4:1.5 A4:.5 B4 G4 | B4:1.5 C5:.5 A4:1 | D5:5 E5:.5 F#5 | G5:1.5 D5:.5 B4 G4 | B4:1.5 C5:.5 A4:1 | G4:1.5 F#4:.5 E4:1 | D4:2 D4:1 | G4:1.5 A4:.5 B4 G4 | B4:1 C5:.5 B4 A4:1 | G4:6"
h = "G | G | C | G | G | Em | D | D7 | G | G7 | C | G | G | D7 | G | G"
add(
    id="amazing-grace",
    title="Amazing Grace",
    composer="Tradicional",
    collection="Canciones del mundo",
    bpm=84,
    meter=(3, 4),
    key="G",
    style="hymn",
    rubato=0.6,
    ritard=3,
    subtitle="Himno de 1779",
    about="La primera estrofa, sencilla; la segunda, adornada con notas de paso. Fraseo largo y sonido redondo.",
    melody=J([rest(9), "R:2 D4:1", g, g2]),
    chords=J(["G | C | G | D7", h, h]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(8, 4)],
    palette=TIERRA,
    ambience="fireflies",
    fire=(27,),
)

fj = json.loads((Path(__file__).parent / "greensleeves.json").read_text())
add(
    id="greensleeves",
    title="Greensleeves",
    composer="Tradicional inglesa",
    collection="Canciones del mundo",
    bpm=75,
    meter=(6, 8),
    beat=1.5,
    key="e",
    style="fixed",
    rubato=1,
    ritard=4,
    subtitle="Siglo XVI",
    about="Se la atribuyeron a Enrique VIII, pero es solo una leyenda. Tema, estribillo, una variación en semicorcheas y vuelta.",
    melody=fj["melody"],
    shift=7 - 12 * 0,
    wkey="a",
    chords=fj["chords"],
    sections=[S(4, 0), S(8, 1), S(8, 3), S(8, 2), S(8, 4), S(4, 2)],
    extra={"fixed": fj["parts"]},
    palette=BOSQUE,
    ambience="fireflies",
    fire=(28, 32),
)

v = "B4:1.5 A4:.5 B4 E5 D5 B4 | A4:.5 G4 E4:1.5 G4:.5 B4 C5 | D5:1.5 E5:.5 D5 B4 G4 B4 | A4:2.5 F#4:.5 G4 A4 | B4:1.5 A4:.5 B4 E5 D5 B4 | A4:.5 G4 E4:1.5 F#4:.5 G4 A4 | B4:1.5 C5:.5 B4 A4 G4 A4 | G4:2.5 D5:.5 E5 F#5"
c = "G5:1.5 F#5:.5 F#5 E5 D5 E5 | D5:.5 B4 G4:1.5 D5:.5 E5 F#5 | G5:1.5 F#5:.5 F#5 E5 D5 B4 | A4:2.5 D5:.5 D5 D5 | B5:1.5 A5:.5 A5 G5 E5 G5 | D5:.5 B4 G4:1.5 F#4:.5 G4 A4 | B4:.5 E5 D5 B4 A4 G4 E4 F#4 | "
hv, hc = "G G7 | C | G Em | D7 | G G7 | C Am | G D7 | G", "G C | G | G Em | D7 | G C | G Em | G G Am D7 | "
add(
    id="londonderry",
    title="Londonderry Air",
    composer="Tradicional irlandesa",
    collection="Canciones del mundo",
    bpm=72,
    meter=(4, 4),
    key="G",
    style="ballad",
    rubato=0.9,
    ritard=2,
    subtitle="Danny Boy",
    about="Una de las melodías más queridas de Irlanda. Guarda aire para el Si agudo del estribillo.",
    melody=J([rest(4), "R:2.5 F#4:.5 G4 A4", v, c + "G4:2.5 D5:.5 E5 F#5", c + "G4:8"]),
    chords=J(["G | D7", hv, hc + "G", hc + "G", "G"]),
    sections=[S(2, 0), S(8, 1), S(8, 3), S(8, 4), S(1, 2)],
    palette=CAMPO,
    ambience="fireflies",
    fire=(14, 22),
)

# ───────────────────────────────── Grandes melodías
m1 = "D5:1 G4:.5 A4 B4 C5 | D5:1 G4 G4 | E5:1 C5:.5 D5 E5 F#5 | G5:1 G4 G4 | C5:1 D5:.5 C5 B4 A4 | B4:1 C5:.5 B4 A4 G4 | "
A1, A2 = m1 + "F#4:1 G4:.5 A4 B4 G4 | A4:3", m1 + "A4:1 B4:.5 A4 G4 F#4 | G4:3"
B = "B5:1 G5:.5 A5 B5 G5 | A5:1 D5:.5 E5 F#5 D5 | G5:1 E5:.5 F#5 G5 D5 | C#5:1 B4:.5 C#5 A4:1 | A4:.5 B4 C#5 D5 E5 F#5 | G5:1 F#5 E5 | F#5:1 A4 C#5 | D5:3 | D5:1 G4:.5 F#4 G4:1 | E5:1 G4:.5 F#4 G4:1 | D5:1 C5 B4 | A4:.5 G4 F#4 G4 A4:1 | D4:.5 E4 F#4 G4 A4 B4 | C5:1 B4 A4 | B4:.5 D5 G4:1 F#4 | G4:3"
h1 = "G | G | C | G | Am | G | "
hB = "G | D | Em | A7 | A7 | A7 | D D A7 | D | G | C | G | D7 | D7 | D7 | G G D7 | G"
add(
    id="minueto-sol",
    title="Minueto en Sol",
    composer="Christian Petzold",
    collection="Grandes melodías",
    bpm=126,
    meter=(3, 4),
    key="G",
    style="waltz",
    rubato=0.25,
    ritard=2,
    subtitle="Del cuaderno de Anna Magdalena Bach",
    about="Durante siglos se creyó de Bach. Es un baile: apóyate en el primer tiempo y deja ligeros los otros dos.",
    melody=J([rest(12), A1, A2, B, A1, A2]),
    chords=J(["G | C | D7 | D7", h1 + "D7 | D", h1 + "D7 | G", hB, h1 + "D7 | D", h1 + "D7 | G"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 1), S(8, 2), S(8, 2), S(8, 3)],
    palette=LILA,
    ambience="petals",
    fire=(20, 44),
)

c1 = "F#5:2 E5 | D5 C#5 | B4 A4 | B4 C#5"
c2 = "D5:2 C#5 | B4 A4 | G4 F#4 | G4 E4"
c3 = "D5:1 F#5 A5 G5 | F#5 D5 F#5 E5 | D5 B4 D5 A5 | G5 B5 A5 G5"
c4 = "D5:.5 C#5 D5 D4 C#4 A4 E4 F#4 | D4 D5 C#5 B4 C#5 F#5 A5 B5 | G5 F#5 E5 G5 F#5 E5 D5 C#5 | B4 A4 G4 F#4 E4 G4 F#4 E4"
c5 = "A5:.5 F#5:.25 G5 A5:.5 F#5:.25 G5 A5 A4 B4 C#5 D5 E5 F#5 G5 | F#5:.5 D5:.25 E5 F#5:.5 F#4:.25 G4 A4 B4 A4 G4 A4 F#4 G4 A4 | G4:.5 B4:.25 A4 G4:.5 F#4:.25 E4 F#4 E4 D4 E4 F#4 G4 A4 B4 | G4:.5 B4:.25 A4 B4:.5 C#5:.25 D5 A4 B4 C#5 D5 E5 F#5 G5 A5"
h = "D A | Bm F#m | G D | G A"
add(
    id="canon-pachelbel",
    title="Canon en Re",
    composer="Johann Pachelbel",
    collection="Grandes melodías",
    bpm=66,
    meter=(4, 4),
    key="D",
    style="ballad",
    rubato=0.35,
    ritard=3,
    subtitle="El violín te imita",
    about="El bajo repite las mismas ocho notas de principio a fin. Un violín va cuatro compases por detrás tocando lo que tú acabas de tocar.",
    melody=J([rest(16), c1, c2, c3, c4, c5, c1, "D5:4"]),
    chords=J([h] * 7 + ["D"]),
    sections=[S(4, 0), S(4, 1), S(4, 1), S(4, 2), S(4, 3), S(4, 4), S(4, 4), S(1, 3)],
    extra={"svn": J([rest(32), c1, c2, c3, c4, c5, rest(4)])},
    palette=AMANECER,
    ambience="petals",
    fire=(20, 24),
)

g1 = "B4:1.5 D5:.5 D5:2 | B4:1.5 A4:.5 G4:2 | A4:1.5 B4:.5 D5:1.5 B4:.5 | A4:4 | B4:1.5 D5:.5 D5:2 | B4:1.5 A4:.5 G4:2 | A4:1.5 B4:.5 A4:1.5 G4:.5 | "
hA = "G | G Em | Am G | D7 | G | G Em | D7 | "
add(
    id="largo-nuevo-mundo",
    title="Largo del Nuevo Mundo",
    composer="Antonín Dvořák",
    collection="Grandes melodías",
    bpm=66,
    meter=(4, 4),
    key="G",
    style="hymn",
    rubato=0.7,
    ritard=3,
    subtitle="Sinfonía n.º 9, adaptación",
    about="El famoso solo de corno inglés, escrito en Nueva York en 1893 con nostalgia de Bohemia. Notas largas y mucho aire.",
    melody=J(
        [
            rest(8),
            g1 + "G4:4",
            "E5:1.5 G5:.5 G5:2 | F#5:1 D5 E5:2 | E5:1.5 G5:.5 F#5:1 D5 | E5:4",
            "E5:1.5 G5:.5 G5:2 | F#5:1 D5 E5:2 | E5:1.5 G5:.5 F#5:1 D5 | E5:2 D5",
            g1 + "G4:8",
        ]
    ),
    chords=J(["G | D7", hA + "G", "C | D Em | C D | Em", "C | D Em | C D | Em D7", hA + "G", "G"]),
    sections=[S(2, 0), S(8, 1), S(8, 3), S(8, 2), S(1, 1)],
    palette=TIERRA,
    ambience="fireflies",
    fire=(14,),
)

n = "G4:2 E4:.5 E4 | G4:2 E4:.5 G4 | C5:1 B4 A4 | A4:1 G4 D4:.5 E4 | F4:1 D4 D4:.5 E4 | F4:2 D4:.5 F4 | B4:.5 A4 G4:1 B4 | C5:2 C4:.5 C4 | C5:2 A4:.5 F4 | G4:2 E4:.5 C4 | F4:1 G4 A4 | G4:2 C4:.5 C4 | C5:2 A4:.5 F4 | G4:2 E4:.5 C4 | F4:1 E4 D4 | "
h = "C | C | C | G7 | G7 | G7 | G7 | C | F | C | G7 | C | F | C | G7 | C"
add(
    id="nana-brahms",
    title="Nana",
    composer="Johannes Brahms",
    collection="Grandes melodías",
    bpm=80,
    meter=(3, 4),
    key="G",
    wkey="C",
    shift=7,
    style="lullaby",
    rubato=0.5,
    ritard=3,
    subtitle="Canción de cuna, op. 49 n.º 4",
    about="Brahms la escribió para el bebé de una amiga. Toca como si no quisieras despertar a nadie.",
    melody=J([rest(9), "R:2 E4:.5 E4", n + "C4:2 E4:.5 E4", n + "C4:3"]),
    chords=J(["C | F | C | G7", h, h]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 2), S(8, 3)],
    palette=NOCHE,
    ambience="stars",
    fire=(35,),
)

p1 = "B5:.5 G#5 F#5 E5 F#5 G#5 | B5 G#5 F#5 E5 F#5:.25 G#5 F#5 G#5 | B5:.5 G#5 B5 C#6 G#5 C#6 | B5:.5 G#5 F#5 E5:1.5"
p2 = "B4:.5 G#4 F#4 E4 F#4 G#4 | B4 G#4 F#4 E4 F#4:.25 G#4 F#4 G#4 | B4:.5 G#4 B4 C#5 G#4 C#5 | B4:.5 G#4 F#4 E4:1.5"
p3 = "D5:.5 B4 A4 G4 A4 B4 | D5 B4 A4 G4 A4:.25 B4 A4 B4 | D5:.5 B4 D5 E5 B4 E5 | D5:.5 B4 A4 G4:1.5"
h = "E | E | C#m | E"
add(
    id="la-manana",
    title="La mañana",
    composer="Edvard Grieg",
    collection="Grandes melodías",
    bpm=84,
    meter=(6, 8),
    beat=1.5,
    key="E",
    style="ballad",
    rubato=0.6,
    ritard=3,
    subtitle="De Peer Gynt, adaptación",
    about="Un amanecer en el desierto, y el solo de flauta más famoso de la orquesta. Adaptación libre y abreviada del original.",
    melody=J(
        [
            rest(6),
            p1,
            p2,
            p3,
            "F#5:.5 D#5 B4 F#5 D#5 B4 | A5 F#5 D#5 A5 F#5 D#5 | B5:3 | B5:1.5 R",
            p1,
            "B4:.5 G#4 F#4 E4:1.5 | B4:.5 G#4 F#4 E4:1.5 | B5:.5 G#5 F#5 E5:1.5 | E5:3",
        ]
    ),
    chords=J(["E | B7", h, h, "G | G | Em | G", "B7 | B7 | B7 | B7", h, "E | C#m | E | E"]),
    sections=[S(2, 0), S(4, 1), S(4, 1), S(4, 2), S(4, 3), S(4, 4), S(4, 1)],
    palette=AMANECER,
    ambience="petals",
    fire=(16, 18),
)

j1 = "B4:.5 D5 C5 C5 E5 D5 D5 G5 F#5 | G5 D5 B4 G4 A4 B4 C5 D5 E5 | D5 C5 B4 A4 B4 G4 F#4 G4 A4 | D4 F#4 A4 C5 B4 A4 B4 G4 A4 | B4 D5 C5 C5 E5 D5 D5 G5 F#5 | G5 D5 B4 G4 A4 B4 E4 D5 C5 | B4 A4 G4 D4 G4 F#4 "
h = "G Am G | G Em C | G Am D | D7 D7 G | G Am G | G Em Am | G D7 G"
add(
    id="jesus-alegria",
    title="Jesús, alegría de los hombres",
    composer="Johann Sebastian Bach",
    collection="Grandes melodías",
    bpm=108,
    meter=(9, 8),
    beat=1.5,
    key="G",
    style="ballad",
    rubato=0.2,
    ritard=2,
    subtitle="De la cantata BWV 147",
    about="Tresillos que nunca se paran. Busca una respiración corta y siempre en el mismo sitio.",
    melody=J(["R:3.5 G4:.5 A4", j1 + "G4:.5 G4 A4", j1 + "G4:.5 G4 A4", j1 + "G4:1.5", "G4:4.5"]),
    chords=J(["G", h, h, h, "G"]),
    sections=[S(1, 0), S(7, 1), S(7, 2), S(7, 4), S(1, 2)],
    palette=LILA,
    ambience="petals",
    fire=(15,),
)

a = "B4:.5 C#5 D5 E5 F#5 D5 F#5:1 | F5:.5 C#5 F5:1 E5:.5 C5 E5:1 | B4:.5 C#5 D5 E5 F#5 D5 F#5 B5 | A5 F#5 D5 F#5 A5:2"
b = "F#4:.5 G#4 A#4 B4 C#5 A#4 C#5:1 | D5:.5 A#4 D5:1 C#5:.5 A#4 C#5:1 | F#4:.5 G#4 A#4 B4 C#5 A#4 C#5:1 | D5:.5 A#4 D5:1 C#5:2"
ha, hb = "Bm | C# C | Bm | D", "F# | F#aug F# | F# | F#aug F#"
add(
    id="rey-montana",
    title="En la gruta del rey de la montaña",
    composer="Edvard Grieg",
    collection="Grandes melodías",
    bpm=104,
    meter=(4, 4),
    key="b",
    style="troll",
    rubato=0,
    ritard=0,
    accel=0.65,
    subtitle="De Peer Gynt: ¡cada vez más rápido!",
    about="Empieza de puntillas y acaba en estampida. Si quieres controlarla, bájale la velocidad y ve subiendo poco a poco.",
    melody=J([rest(8), a, b, a, b, a, b, a, a, "B4:1 R B5 R"]),
    chords=J(["Bm | Bm", ha, hb, ha, hb, ha, hb, ha, ha, "Bm"]),
    sections=[S(2, 0), S(8, 0), S(8, 1), S(8, 2), S(8, 3), S(1, 4)],
    palette=FUEGO,
    ambience="sparks",
    fire=(26, 30, 34),
)

pk = "E5:.25 D#5"
e1 = "E5:.25 D#5 E5 B4 D5 C5 | A4:.5 R:.25 C4 E4 A4 | B4:.5 R:.25 E4 G#4 B4 | C5:.5 R:.25 E4 E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.5 R:.25 C4 E4 A4 | B4:.5 R:.25 E4 C5 B4 | "
eb = "E5:.75 G4:.25 F5 E5 | D5:.75 F4:.25 E5 D5 | C5:.75 E4:.25 D5 C5 | B4:.5 E4:.5 " + pk
h = "E | Am | E | Am | E | Am | E | Am"
hb = "C | G | Am | E"
to_b = e1 + "A4:.5 R:.25 B4 C5 D5"
add(
    id="para-elisa",
    title="Para Elisa",
    composer="Ludwig van Beethoven",
    collection="Grandes melodías",
    bpm=66,
    meter=(3, 8),
    beat=0.5,
    key="a",
    style="elise",
    rubato=0.8,
    ritard=3,
    subtitle="Bagatela WoO 59, adaptación",
    about="Nadie sabe con certeza quién era Elisa. La mano izquierda es la original; poco a poco se le une la cuerda.",
    melody=J(["R:1 " + pk, e1 + "A4:.5 R:.5 " + pk, to_b, eb, to_b, eb, e1 + "A4:.5 R:1", "A4:1.5"]),
    chords=J(["Am", h, h, hb, h, hb, h, "Am"]),
    sections=[S(1, 0), S(8, 1), S(8, 1), S(4, 2), S(8, 2), S(4, 3), S(8, 2), S(1, 1)],
    extra={"silent": tuple(s + k for s in (1, 9, 21, 33) for k in (0, 4))},
    palette=LILA,
    ambience="petals",
    fire=(41,),
)

# ───────────────────────────────── Calentar
X = lambda *n: J([f"{x}:3 R:1" for x in n])
add(
    id="notas-largas",
    title="Respira",
    composer="BackingTrainer",
    collection="Calentar",
    bpm=72,
    meter=(4, 4),
    key="G",
    style="ballad",
    rubato=0,
    ritard=2,
    subtitle="Notas largas con piano y cuerda",
    about="El ejercicio que más mejora el sonido, sin el aburrimiento de hacerlo en silencio. Escucha cómo tu nota encaja en cada acorde.",
    melody=J(
        [
            rest(8),
            X("G4", "A4", "B4", "C5", "D5", "E5", "F#5", "G5"),
            X("G5", "F#5", "E5", "D5", "C5", "B4", "A4", "G4"),
            X("F#4", "E4", "D4", "E4"),
            "F#4:4 | G4:3 R:1",
            "G4:4",
        ]
    ),
    chords=J(
        [
            "G | D7",
            "G | D/F# | G/B | C | G | C/E | D | G",
            "Em | Bm | C | G/B | Am | G | D7 | G",
            "D/F# | Em | D7 | C | D7 | G",
            "G",
        ]
    ),
    sections=[S(2, 0), S(8, 1), S(8, 3), S(6, 2), S(1, 1)],
    palette=MAR,
    ambience="bubbles",
    fire=(9,),
    rights="Ejercicio original de BackingTrainer, GPL-3.0.",
)


def st(a):
    x = a.split()
    return f"{x[0]}:.5 {x[1]} {x[2]} {x[3]} {x[4]}:1 {x[2]} | {x[4]}:.5 {x[3]} {x[2]} {x[1]} {x[0]}:2"


E = J(
    [
        st("G4 A4 B4 C5 D5"),
        st("A4 B4 C5 D5 E5"),
        st("B4 C5 D5 E5 F#5"),
        st("C5 D5 E5 F#5 G5"),
        st("D5 E5 F#5 G5 A5"),
        "G4:.5 A4 B4 C5 D5 E5 F#5 G5 | A5:1 F#5 D5 A4",
        "G5:.5 F#5 E5 D5 C5 B4 A4 F#4 | G4:4",
    ]
)
h = "G | G | Am | Am | Bm | Bm | C | C | D7 | D7 | G | D7 | G D7 | G"
add(
    id="escalera-swing",
    title="La escalera con swing",
    composer="BackingTrainer",
    collection="Calentar",
    bpm=132,
    meter=(4, 4),
    key="G",
    style="swing",
    swing=True,
    rubato=0,
    ritard=1,
    subtitle="Escalas de cinco notas",
    about="La escala de Sol a trocitos, subiendo un peldaño cada vez, con contrabajo y piano. Cuando salga limpia, sube la velocidad.",
    melody=J([rest(16), E, E, "G4:1 R:3"]),
    chords=J(["G | Em | Am | D7", h, h, "G"]),
    sections=[S(4, 0), S(14, 1), S(14, 3), S(1, 3)],
    palette=MAR,
    ambience="sparks",
    fire=(32,),
    rights="Ejercicio original de BackingTrainer, GPL-3.0.",
)
