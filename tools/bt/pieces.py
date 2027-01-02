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


NIGHT = ("#0b1f3a", "#2f5d8a", "#ffe3a3")
FOREST = ("#12343b", "#2c7a5b", "#ffb454")
DAWN = ("#5b2a4a", "#e06c5a", "#ffd28a")
SEA = ("#0b3350", "#1f8a9e", "#ffe08a")
LILAC = ("#2b2050", "#7a5cc4", "#ffc2d4")
FIRE = ("#2a1020", "#b3382c", "#ffb23e")
MEADOW = ("#174a3a", "#5fa84f", "#ffe36e")
SNOW = ("#16324f", "#5f9ac0", "#fff3d6")
EARTH = ("#3a2418", "#b06a3b", "#ffd9a0")

# ───────────────────────────────── First steps (children)
A = "B4:1 A4 G4:2 | B4:1 A4 G4:2 | G4:1 G4 A4 A4 | B4:4 | B4:1 A4 G4:2 | B4:1 A4 G4:2 | G4:1 B4 A4 A4 | G4:4"
B = "A4:1 A4 A4:2 | B4:1 B4 B4:2 | A4:1 A4 B4 A4 | G4:2 A4:2"
hA = "G | Em | G D7 | G | G | Em | G D7 | G"
add(
    id="tres-notas",
    title="Three notes and a train",
    composer="Tutti Academy",
    collection="First steps",
    bpm=104,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Only B, A and G",
    about="Three notes are enough to play with a whole band. The train sets off, gathers speed and pulls into the station.",
    melody=J([rest(8), A, B, A, "G4:1 R G4 R", rest(16)]),
    chords=J(["G", "G D7", hA, "D7 | G | D7 | G D7", hA, "G | G | G | G | G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(8, 3), S(1, 3), S(4, 1)],
    palette=MEADOW,
    ambience="bubbles",
    fire=(22,),
    rights="Original Tutti Academy piece, GPL-3.0.",
)

A = "A4:1 B4 C5 | B4:2 A4:1 | C5:1 D5 E5 | D5:3 | E5:1 D5 C5 | D5:1 C5 B4 | "
B = "C5:2 E5:1 | D5:2 B4:1 | C5:2 A4:1 | B4:3 | C5:2 E5:1 | D5:2 B4:1 | B4:1 C5 B4 | A4:3"
A1, A2 = A + "C5:1 B4 A4 | B4:3", A + "B4:1 C5 B4 | A4:3"
h = "Am | E7 | C | G | C | G | "
add(
    id="gato-tejado",
    title="The cat on the roof",
    composer="Tutti Academy",
    collection="First steps",
    bpm=126,
    meter=(3, 4),
    key="a",
    kids=True,
    style="waltz",
    rubato=0,
    ritard=1.5,
    subtitle="Five notes, step by step",
    about="A waltz on tiptoe. The notes go up and down one at a time, like a cat along the tiles.",
    melody=J([rest(12), A1, A2, B, A2, "A4:1 R:2", rest(12)]),
    chords=J(
        [
            "Am | Am | E7 | E7",
            h + "Am | E7",
            h + "E7 | Am",
            "F | G | Am | E7 | F | G | E7 | Am",
            h + "E7 | Am",
            "Am | Am | Am | Am | Am",
        ]
    ),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(8, 3), S(1, 3), S(4, 1)],
    palette=LILAC,
    ambience="stars",
    fire=(36,),
    rights="Original Tutti Academy piece, GPL-3.0.",
)

A = "G4:1 G4 D5 D5 | E5 E5 D5:2 | C5:1 C5 B4 B4 | A4 A4 G4:2"
B = "D5:1 D5 C5 C5 | B4 B4 A4:2 | D5:1 D5 C5 C5 | B4 B4 A4:2"
hA, hB = "G | C G | C G | D7 G", "G C | G D7 | G C | G D7"
add(
    id="estrellita",
    title="Twinkle, Twinkle, Little Star",
    composer="Traditional, French",
    collection="First steps",
    bpm=104,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="Ah! vous dirai-je, maman",
    about="Mozart wrote twelve variations on this tune. Here a band of marimba, bells and strings plays along.",
    melody=J([rest(8), A, B, A, rest(8), B, A, "G4:1 R G5 R", rest(16)]),
    chords=J(["G | D7", hA, hB, hA, "G C | G D7", hB, hA, "G | G | G | G | G"]),
    sections=[S(2, 0), S(4, 1), S(4, 2), S(4, 2), S(2, 1), S(4, 3), S(4, 3), S(1, 3), S(4, 1)],
    palette=NIGHT,
    ambience="stars",
    fire=(20, 24),
)

R = "G4:1 A4 B4 G4 | G4 A4 B4 G4 | B4 C5 D5:2 | B4:1 C5 D5:2 | D5:.5 E5 D5 C5 B4:1 G4 | D5:.5 E5 D5 C5 B4:1 G4 | "
D = "G4:1 D4 G4:2 | G4:1 D4 G4:2"
g = "G D7 G G | G D7 G G | G | G | G | G | G D7 G G | G D7 G G"
add(
    id="martinillo",
    title="Frère Jacques",
    composer="Traditional, French",
    collection="First steps",
    bpm=108,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="As a round",
    about="The second time the clarinet chases you: it comes in two bars after you. Don’t let it throw you off!",
    melody=J([rest(8), R + D, rest(8), R + D, D, "G4:1 R G4 R", rest(16)]),
    chords=J(["G | G D7", g, "G | G D7", g, "G D7 G G | G D7 G G", "G | G | G | G | G"]),
    sections=[S(2, 0), S(8, 1), S(2, 1), S(8, 2), S(2, 3), S(1, 3), S(4, 1)],
    extra={"clar": J([rest(4 * 14), R + D, rest(4)])},
    palette=DAWN,
    ambience="bubbles",
    fire=(22,),
)

A = "G4:1 G4 G4 D4 | E4 E4 D4:2 | B4:1 B4 A4 A4 | "
C = "G4:1 G4 G4 D4:.5 D4 | G4:1 G4 G4:2 | G4:.5 G4 G4:1 G4:.5 G4 G4:1 | G4:.5 G4 G4 G4 G4:1 G4"
h = "G | C G | G D7 | G"
r = J([A + "G4:3 D4:1", A + "G4:3 D4:.5 D4", C, A + "G4:4"])
add(
    id="granja-pepito",
    title="Old MacDonald",
    composer="Traditional",
    collection="First steps",
    bpm=138,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    swing=True,
    rubato=0,
    ritard=1,
    subtitle="With rhythm",
    about="E-I-E-I-O. The quavers swing, as in jazz: the first a little longer than the second.",
    melody=J([rest(8), r, r, "G4:1 R G4 R", rest(16)]),
    chords=J(["G | D7", h, h, bars("G", 4), h, h, h, bars("G", 4), h, "G | G | G | G | G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(4, 2), S(8, 2), S(4, 3), S(4, 3), S(1, 3), S(4, 1)],
    palette=MEADOW,
    ambience="bubbles",
    fire=(34,),
)

A = "G4:1 G4 G4 A4 | B4:2 A4 | G4:1 B4 A4 A4 | G4:4"
B = "A4:1 A4 A4 A4 | E4:2 E4 | A4:1 G4 F#4 E4 | D4:4"
hA, hB = "G | G D7 | G D7 | G", "D7 | Am | A7 | D7"
add(
    id="claro-de-luna",
    title="Au clair de la lune",
    composer="Traditional, French",
    collection="First steps",
    bpm=96,
    meter=(4, 4),
    key="G",
    kids=True,
    style="lullaby",
    rubato=0,
    ritard=2,
    subtitle="By the light of the moon",
    about="The first song ever recorded: in 1860, seventeen years before Edison’s phonograph.",
    melody=J([rest(8), A, A, B, A, rest(8), B, A, "G4:4", rest(16)]),
    chords=J(["G | D7", hA, hA, hB, hA, "G | D7", hB, hA, "G | G | G | G | G"]),
    sections=[S(2, 0), S(8, 1), S(4, 2), S(4, 2), S(2, 0), S(4, 3), S(4, 3), S(1, 2), S(4, 1)],
    palette=NIGHT,
    ambience="stars",
    fire=(24,),
)

pk = "D4:.75 D4:.25"
A = f"E4:1 D4 G4 | F#4:2 {pk} | E4:1 D4 A4 | G4:2 {pk} | D5:1 B4 G4 | F#4 E4 C5:.75 C5:.25 | B4:1 G4 A4 | "
h = "G | D7 | D7 | G | G | C | G G D7 | G"
add(
    id="cumpleanos",
    title="Happy Birthday",
    composer="Patty and Mildred Hill",
    collection="Party",
    bpm=126,
    meter=(3, 4),
    key="G",
    kids=True,
    style="waltz",
    rubato=0,
    ritard=2,
    subtitle="To play with a cake in front of you",
    about="Learn it and you will be needed at every party. It goes round three times, with more orchestra each time.",
    melody=J([rest(9), f"R:2 {pk}", A + f"G4:2 {pk}", A + f"G4:2 {pk}", A + "G4:3", "G4:1 R:2", rest(12)]),
    chords=J(["G | G | D7 | D7", h, h, h, "G | G | G | G | G"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(1, 4), S(4, 1)],
    palette=DAWN,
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
    collection="Christmas",
    bpm=176,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="With sleigh bells",
    about="It was born in 1857 and does not mention Christmas even once. First the verse, then the chorus twice.",
    melody=J([rest(16), V, C1, C2, C1, C2, "G4:1 R G5 R", rest(16)]),
    chords=J(
        [
            "G | G | D7 | D7",
            "G | G | G | C | C | D7 | D7 | G | G | G | G | C | Am | D7 | D7 | G",
            h + "A7 | D7",
            h + "D7 | G",
            h + "A7 | D7",
            h + "D7 | G",
            "G | G | G | G | G",
        ]
    ),
    sections=[S(4, 0), S(16, 1), S(16, 2), S(16, 3), S(1, 3), S(4, 1)],
    extra={"bells": True},
    palette=SNOW,
    ambience="snow",
    fire=(36, 44, 52),
)

A = "D5:1.5 E5:.5 D5:1 | B4:3 | D5:1.5 E5:.5 D5:1 | B4:3 | A5:2 A5:1 | F#5:3 | G5:2 G5:1 | D5:3 | E5:2 E5:1 | G5:1.5 F#5:.5 E5:1 | D5:1.5 E5:.5 D5:1 | B4:3 | E5:2 E5:1 | G5:1.5 F#5:.5 E5:1 | D5:1.5 E5:.5 D5:1 | B4:3 | A5:2 A5:1 | C6:1.5 A5:.5 F#5:1 | G5:3 | B5:3 | G5:1 D5 B4 | D5:1.5 C5:.5 A4:1 | "
h = "G | G | G | G | D7 | D7 | G | G | C | C | G | G | C | C | G | G | D7 | D7 | G | G | G | D7 | G | G"
add(
    id="noche-de-paz",
    title="Silent Night",
    composer="Franz Xaver Gruber",
    collection="Christmas",
    bpm=92,
    meter=(3, 4),
    key="G",
    style="lullaby",
    rubato=0,
    ritard=3,
    subtitle="Stille Nacht, 1818",
    about="First sung on Christmas Eve 1818, in Oberndorf, with a guitar. Breathe at the end of each line.",
    melody=J([rest(12), A + "G4:3 | R:3", A + "G4:6", rest(12)]),
    chords=J(["G | G | D7 | D7", h, h, "G | D7 | G | G"]),
    sections=[S(4, 0), S(8, 1), S(8, 1), S(8, 2), S(8, 2), S(8, 3), S(8, 3), S(4, 1)],
    palette=SNOW,
    ambience="snow",
    fire=(47,),
)

# ───────────────────────────────── Songs of the world
O1 = "B4:1 B4 C5 D5 | D5 C5 B4 A4 | G4 G4 A4 B4 | "
O2 = "A4:1 A4 B4 G4 | A4:1 B4:.5 C5 B4:1 G4 | A4:1 B4:.5 C5 B4:1 A4 | G4:1 A4 D4:2"
A1, A2 = O1 + "B4:1.5 A4:.5 A4:2", O1 + "A4:1.5 G4:.5 G4:2"
h = "G | G D7 | G | "
hB = "D7 G | D7 G | D7 G | Em D7"
add(
    id="oda-alegria",
    title="Ode to Joy",
    composer="Ludwig van Beethoven",
    collection="Great melodies",
    bpm=112,
    meter=(4, 4),
    key="G",
    kids=True,
    style="kidsband",
    rubato=0,
    ritard=1,
    subtitle="From the Ninth Symphony",
    about="Beethoven was completely deaf when he wrote it. Today it is the anthem of Europe.",
    melody=J([rest(8), A1, A2, O2, A2, O2, A2, "G4:1 R G5 R"]),
    chords=J(["G | D7", h + "G D7", h + "D7 G", hB, h + "D7 G", hB, h + "D7 G", "G"]),
    sections=[S(2, 0), S(8, 1), S(8, 2), S(8, 3), S(1, 3)],
    palette=DAWN,
    ambience="confetti",
    fire=(18, 26),
)

A = "D5:4 | R:1 G4 B4 C5 | D5:4 | R:1 G4 B4 C5 | D5:2 B4 | G4 B4 | A4:4 | R:1 B4 B4 A4 | G4:3 G4:1 | B4:2 D5:1 D5 | C5:4 | R:2 B4:1 C5 | D5:2 B4 | G4 A4 | G4:4 | "
I = "D5:1 D5:.5 E5 D5:1 B4 | R:1 G4:.5 A4 B4:1 C5 | D5:1 D5:.5 E5 G5:1 E5 | D5:.5 B4 G4:1 B4 C5 | D5:.5 E5 D5 B4 C5:1 B4 | G4:.5 A4 B4 D5 E5:1 D5 | C5:1.5 A4:.5 F#4:1 A4 | D5:.5 C5 B4 A4 B4:1 A4 | G4:1 B4:.5 D5 G5:2 | F5:1 D5:.5 B4 D5:1 F5 | E5:1.5 C5:.5 E5:1 G5 | Eb5:1.5 C5:.5 Eb5:1 C5 | D5:.5 E5 D5 B4 G4:1 B4 | A4:.5 B4 C5 E5 D5:1 F#4 | G4:3 R:1 | R:1 G4 B4 C5"
h = "G | G | G | G | G | G | D7 | D7 | G | G7 | C | Cm | G | D7 | G | "
add(
    id="when-the-saints",
    title="When the Saints",
    composer="Traditional, New Orleans",
    collection="Jazz and swing",
    bpm=164,
    meter=(4, 4),
    key="G",
    style="swing",
    swing=True,
    rubato=0,
    ritard=2,
    subtitle="With a written solo",
    about="Theme, a solo written out note by note and theme again, as in a club. The quavers swing.",
    melody=J([rest(12), "R:1 G4 B4 C5", A + "R:1 G4 B4 C5", I, A + "R:4", "G5:1 R:3"]),
    chords=J(["G | Em | Am | D7", h + "D7", h + "D7", h + "D7", "G"]),
    sections=[S(4, 0), S(16, 1), S(16, 2), S(16, 3), S(1, 4)],
    palette=FIRE,
    ambience="sparks",
    fire=(36, 52),
)

g = "G4:2 B4:.5 G4 | B4:2 A4:1 | G4:2 E4:1 | D4:2 D4:1 | G4:2 B4:.5 G4 | B4:2 A4:1 | D5:5 B4:1 | D5:2 B4:.5 G4 | B4:2 A4:1 | G4:2 E4:1 | D4:2 D4:1 | G4:2 B4:.5 G4 | B4:2 A4:1 | G4:3 | R:2 D4:1"
g2 = "G4:1.5 A4:.5 B4 G4 | B4:1 C5:.5 B4 A4:1 | G4:1.5 F#4:.5 E4:1 | D4:2 D4:1 | G4:1.5 A4:.5 B4 G4 | B4:1.5 C5:.5 A4:1 | D5:5 E5:.5 F#5 | G5:1.5 D5:.5 B4 G4 | B4:1.5 C5:.5 A4:1 | G4:1.5 F#4:.5 E4:1 | D4:2 D4:1 | G4:1.5 A4:.5 B4 G4 | B4:1 C5:.5 B4 A4:1 | G4:6"
h = "G | G | C | G | G | Em | D | D7 | G | G7 | C | G | G | D7 | G | G"
add(
    id="amazing-grace",
    title="Amazing Grace",
    composer="Traditional",
    collection="Songs of the world",
    bpm=84,
    meter=(3, 4),
    key="G",
    style="hymn",
    rubato=0,
    ritard=3,
    subtitle="Hymn, 1779",
    about="The first verse plain; the second decorated with passing notes. Long phrases and a round sound. The last four bars are ours: the band says amen, and you with it.",
    melody=J([rest(9), "R:2 D4:1", g, g2, "B4:2 A4:1 G4:2 E4:1 G4:6"]),
    chords=J(["G | C | G | D7", h, h, "G | C | G | G"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 3), S(8, 4), S(4, 1)],
    palette=EARTH,
    ambience="fireflies",
    fire=(27,),
)

fj = json.loads((Path(__file__).parent / "greensleeves.json").read_text())
add(
    id="greensleeves",
    title="Greensleeves",
    composer="Traditional, English",
    collection="Songs of the world",
    bpm=75,
    meter=(6, 8),
    beat=1.5,
    key="e",
    style="fixed",
    rubato=0,
    ritard=4,
    subtitle="16th century",
    about="It was credited to Henry VIII, but that is only a legend. Theme, chorus, a variation in semiquavers and back again.",
    melody=fj["melody"],
    shift=7 - 12 * 0,
    wkey="a",
    chords=fj["chords"],
    sections=[S(4, 0), S(8, 1), S(8, 3), S(8, 2), S(8, 4), S(4, 2)],
    extra={"fixed": fj["parts"]},
    palette=FOREST,
    ambience="fireflies",
    fire=(28, 32),
)

v = "B4:1.5 A4:.5 B4 E5 D5 B4 | A4:.5 G4 E4:1.5 G4:.5 B4 C5 | D5:1.5 E5:.5 D5 B4 G4 B4 | A4:2.5 F#4:.5 G4 A4 | B4:1.5 A4:.5 B4 E5 D5 B4 | A4:.5 G4 E4:1.5 F#4:.5 G4 A4 | B4:1.5 C5:.5 B4 A4 G4 A4 | G4:2.5 D5:.5 E5 F#5"
c = "G5:1.5 F#5:.5 F#5 E5 D5 E5 | D5:.5 B4 G4:1.5 D5:.5 E5 F#5 | G5:1.5 F#5:.5 F#5 E5 D5 B4 | A4:2.5 D5:.5 D5 D5 | B5:1.5 A5:.5 A5 G5 E5 G5 | D5:.5 B4 G4:1.5 F#4:.5 G4 A4 | B4:.5 E5 D5 B4 A4 G4 E4 F#4 | "
hv, hc = "G G7 | C | G Em | D7 | G G7 | C Am | G D7 | G", "G C | G | G Em | D7 | G C | G Em | G G Am D7 | "
add(
    id="londonderry",
    title="Londonderry Air",
    composer="Traditional, Irish",
    collection="Songs of the world",
    bpm=72,
    meter=(4, 4),
    key="G",
    style="ballad",
    rubato=0,
    ritard=2,
    subtitle="Danny Boy",
    about="One of Ireland’s best-loved tunes. Save some air for the high B in the chorus.",
    melody=J([rest(4), "R:2.5 F#4:.5 G4 A4", v, c + "G4:2.5 D5:.5 E5 F#5", c + "G4:8"]),
    chords=J(["G | D7", hv, hc + "G", hc + "G", "G"]),
    sections=[S(2, 0), S(8, 1), S(8, 3), S(8, 4), S(1, 2)],
    palette=MEADOW,
    ambience="fireflies",
    fire=(14, 22),
)

# ───────────────────────────────── Great melodies
m1 = "D5:1 G4:.5 A4 B4 C5 | D5:1 G4 G4 | E5:1 C5:.5 D5 E5 F#5 | G5:1 G4 G4 | C5:1 D5:.5 C5 B4 A4 | B4:1 C5:.5 B4 A4 G4 | "
A1, A2 = m1 + "F#4:1 G4:.5 A4 B4 G4 | A4:3", m1 + "A4:1 B4:.5 A4 G4 F#4 | G4:3"
B = "B5:1 G5:.5 A5 B5 G5 | A5:1 D5:.5 E5 F#5 D5 | G5:1 E5:.5 F#5 G5 D5 | C#5:1 B4:.5 C#5 A4:1 | A4:.5 B4 C#5 D5 E5 F#5 | G5:1 F#5 E5 | F#5:1 A4 C#5 | D5:3 | D5:1 G4:.5 F#4 G4:1 | E5:1 G4:.5 F#4 G4:1 | D5:1 C5 B4 | A4:.5 G4 F#4 G4 A4:1 | D4:.5 E4 F#4 G4 A4 B4 | C5:1 B4 A4 | B4:.5 D5 G4:1 F#4 | G4:3"
h1 = "G | G | C | G | Am | G | "
hB = "G | D | Em | A7 | A7 | A7 | D D A7 | D | G | C | G | D7 | D7 | D7 | G G D7 | G"
add(
    id="minueto-sol",
    title="Minuet in G",
    composer="Christian Petzold",
    collection="Great melodies",
    bpm=126,
    meter=(3, 4),
    key="G",
    style="waltz",
    rubato=0,
    ritard=2,
    subtitle="From the Notebook for Anna Magdalena Bach",
    about="For centuries people thought it was by Bach. It is a dance: lean on the first beat and keep the other two light.",
    melody=J([rest(12), A1, A2, B, A1, A2]),
    chords=J(["G | C | D7 | D7", h1 + "D7 | D", h1 + "D7 | G", hB, h1 + "D7 | D", h1 + "D7 | G"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 1), S(8, 2), S(8, 2), S(8, 3)],
    palette=LILAC,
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
    title="Canon in D",
    composer="Johann Pachelbel",
    collection="Great melodies",
    bpm=66,
    meter=(4, 4),
    key="D",
    style="ballad",
    rubato=0,
    ritard=3,
    subtitle="The violin copies you",
    about="The bass repeats the same eight notes from start to finish. A violin follows four bars behind, playing what you have just played.",
    melody=J([rest(16), c1, c2, c3, c4, c5, c1, "D5:4"]),
    chords=J([h] * 7 + ["D"]),
    sections=[S(4, 0), S(4, 1), S(4, 1), S(4, 2), S(4, 3), S(4, 4), S(4, 4), S(1, 3)],
    extra={"svn": J([rest(32), c1, c2, c3, c4, c5, rest(4)])},
    palette=DAWN,
    ambience="petals",
    fire=(20, 24),
)

g1 = "B4:1.5 D5:.5 D5:2 | B4:1.5 A4:.5 G4:2 | A4:1.5 B4:.5 D5:1.5 B4:.5 | A4:4 | B4:1.5 D5:.5 D5:2 | B4:1.5 A4:.5 G4:2 | A4:1.5 B4:.5 A4:1.5 G4:.5 | "
hA = "G | G Em | Am G | D7 | G | G Em | D7 | "
add(
    id="largo-nuevo-mundo",
    title="Largo from the New World",
    composer="Antonín Dvořák",
    collection="Great melodies",
    bpm=66,
    meter=(4, 4),
    key="G",
    style="hymn",
    rubato=0,
    ritard=3,
    subtitle="Symphony No. 9 · its tune",
    about="The famous cor anglais solo, written in New York in 1893 while longing for Bohemia. Long notes and plenty of air. Here is only the tune: the whole movement lasts eleven minutes.",
    melody=J(
        [
            rest(8),
            g1 + "G4:4",
            "E5:1.5 G5:.5 G5:2 | F#5:1 D5 E5:2 | E5:1.5 G5:.5 F#5:1 D5 | E5:4",
            "E5:1.5 G5:.5 G5:2 | F#5:1 D5 E5:2 | E5:1.5 G5:.5 F#5:1 D5 | E5:2 D5",
            g1 + "G4:8",
            rest(16),
        ]
    ),
    chords=J(
        [
            "Eb | Cm",
            hA + "G",
            "C | D Em | C D | Em",
            "C | D Em | C D | Em D7",
            hA + "G",
            "G",
            "Bb | E | Eb Cm | G",
        ]
    ),
    sections=[S(2, 0), S(8, 1), S(8, 3), S(8, 2), S(1, 1), S(4, 0)],
    palette=EARTH,
    ambience="fireflies",
    fire=(14,),
)

n = "G4:2 E4:.5 E4 | G4:2 E4:.5 G4 | C5:1 B4 A4 | A4:1 G4 D4:.5 E4 | F4:1 D4 D4:.5 E4 | F4:2 D4:.5 F4 | B4:.5 A4 G4:1 B4 | C5:2 C4:.5 C4 | C5:2 A4:.5 F4 | G4:2 E4:.5 C4 | F4:1 G4 A4 | G4:2 C4:.5 C4 | C5:2 A4:.5 F4 | G4:2 E4:.5 C4 | F4:1 E4 D4 | "
h = "C | C | C | G7 | G7 | G7 | G7 | C | F | C | G7 | C | F | C | G7 | C"
add(
    id="nana-brahms",
    title="Lullaby",
    composer="Johannes Brahms",
    collection="Great melodies",
    bpm=80,
    meter=(3, 4),
    key="G",
    wkey="C",
    shift=7,
    style="lullaby",
    rubato=0,
    ritard=3,
    subtitle="Cradle song, Op. 49 No. 4",
    about="Brahms wrote it for a friend’s baby. Play as if you did not want to wake anyone.",
    melody=J([rest(9), "R:2 E4:.5 E4", n + "C4:2 E4:.5 E4", n + "C4:3", rest(12)]),
    chords=J(["C | F | C | G7", h, h, "C | F | C | C"]),
    sections=[S(4, 0), S(8, 1), S(8, 2), S(8, 2), S(8, 3), S(4, 1)],
    palette=NIGHT,
    ambience="stars",
    fire=(35,),
)

p1 = "B5:.5 G#5 F#5 E5 F#5 G#5 | B5 G#5 F#5 E5 F#5:.25 G#5 F#5 G#5 | B5:.5 G#5 B5 C#6 G#5 C#6 | B5:.5 G#5 F#5 E5:1.5"
p2 = "B4:.5 G#4 F#4 E4 F#4 G#4 | B4 G#4 F#4 E4 F#4:.25 G#4 F#4 G#4 | B4:.5 G#4 B4 C#5 G#4 C#5 | B4:.5 G#4 F#4 E4:1.5"
p3 = "D5:.5 B4 A4 G4 A4 B4 | D5 B4 A4 G4 A4:.25 B4 A4 B4 | D5:.5 B4 D5 E5 B4 E5 | D5:.5 B4 A4 G4:1.5"
h = "E | E | C#m | E"
add(
    id="la-manana",
    title="Morning Mood",
    composer="Edvard Grieg",
    collection="Great melodies",
    bpm=84,
    meter=(6, 8),
    beat=1.5,
    key="E",
    style="ballad",
    rubato=0,
    ritard=2,
    subtitle="From Peer Gynt, arrangement",
    about="Sunrise in the desert, and the most famous flute solo in the orchestra. A free, shortened arrangement of the original.",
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
    palette=DAWN,
    ambience="petals",
    fire=(16, 18),
)

# Violin I of Bach, whole, as it stands in his score: where the choir sings alone, it rests
add(
    id="jesus-alegria",
    title="Jesu, Joy of Man’s Desiring",
    composer="Johann Sebastian Bach",
    collection="Great melodies",
    bpm=108,
    meter=(9, 8),
    beat=1.5,
    key="G",
    style="ballad",
    rubato=0,
    ritard=2,
    subtitle="Chorale from Cantata BWV 147",
    about="Triplets that never stop, and between them a hymn comes in, phrase by phrase, as if it had always been there. You play the violins of Bach; the winds sing what his choir sang.",
    melody=J(
        [
            "R:.5 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | C5 D5 E5 D5 C5 B4 A4 B4 G4 | F#4 G4 A4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4",
            "E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4 B4 D5 G5 D5 B4 G4 B4 D5 | G5:1 R:3.5 | R:4.5 | R | R:.5 D4 E4 F#4 A4 G4 A4 C5 B4",
            "C5 A4 F#4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4 B4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4",
            "C5 D5 E5 D5 C5 B4 A4 B4 G4 | F#4 G4 A4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4:1 R:3.5",
            "R:4.5 | R | R:.5 D4 E4 F#4 A4 G4 A4 C5 B4 | C5 A4 F#4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4",
            "E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4 B4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | C5 D5 E5 D5 C5 B4 A4 B4 G4 | F#4 G4 A4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5",
            "D5 G5 F#5 G5 D5 B4 G4 A4 B4 | E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4 B4 D5 G5 D5 B4 G4 B4 C#5 | D5 D4 E4 F#4 A4 G#4 G#4 B4 A4 | A4 C5 B4 C5 A4 E4 C4 D4 E4 | F4 D5 C5 D5 B4 G#4 E4 F#4 G#4",
            "A4 C5 B4 C5 E5 D5 D5 F5 E5 | E5 A5 G#5 A5 E5 C5 A4 B4 C5 | F5 E5 D5 C5 B4 A4 E4 A4 G#4 | A4 C5 E5 A5:1 R:1.5 R:.5 | R C5 D5 E5 G5 F5 G5 A#5 A5 | A5 C6 B5 C6 A5 F5 D5 E5 F5",
            "E5 G5 F5 G5 E5 C5 G4 A4 A#4 | A4 C5 B4 C5 A4 F4 D4 E4 F4 | E4 C4 D4 E4 G4 F#4 G4 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | C5 D5 E5 D5 C5 B4 A4 B4 G4",
            "F#4 D4 E4 F#4 A4 G4 A4 C5 B4 | C5 A4 F#4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4 B4 D5 G5 D5 B4 G4 B4 D5",
            "F5 D5 B4 G4 B4 D5 E5 C5 A4 | F#4 A4 C5 D5 B4 G4 E4 G4 B4 | C5 A4 F#4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | C5 D5 E5 D5 C5 B4 A4 B4 G4",
            "F#4 G4 A4 D4 F#4 A4 C5 B4 A4 | B4 G4 A4 B4 D5 C5 C5 E5 D5 | D5 G5 F#5 G5 D5 B4 G4 A4 B4 | E4 D5 C5 B4 A4 G4 D4 G4 F#4 | G4:3 R:1.5",
        ]
    ),
    chords=J(
        [
            "G G Am7 | G Em7 Em7 | Am G C | D7 D D7 | G Em7 C | G Em7 Em7 | Am C#dim D7 | G",
            "G Bm C | D Em7 Bm | Em D7 G | D D D7 | D7 D D7 | G Bm Am7 | G G Em | Am7 Bm7 D7",
            "G G Am7 | G Em7 Em7 | Am G C | D7 D D7 | G Em7 C | G Em7 Em7 | Am C#dim D7 | G Bm C",
            "D Em7 Bm | Em D7 G | D D D7 | D7 D D7 | G Bm Am7 | G G Em | Am Bm7 D7 | G G Am7",
            "G Em7 Em7 | Am G C | D7 D D7 | G Em7 C | G Em7 Em7 | Am C#dim D7 | G G Em7 | D D7 G#dim",
            "Am Am7 F | Dm7 Bm7 E7 | Am F Dm | Am F Am | Dm Ebdim E7 | Am Am G | C Am7 C7 | Dm7 Dm7 G7",
            "C C C7 | F Dm7 G7 | C C Bm7 | G G Am7 | G Em7 Em7 | Am7 G C | D7 D D7 | D7 D D7",
            "G Bm Am7 | G G Em | Am7 Bm7 D7 | G | G7 G Am7 | Am7 G Em | Em D G | G G Am7",
            "G Em7 Em7 | Am G C | D7 D D7 | G Em7 C | G Em7 Em7 | Am C#dim D7 | G",
        ]
    ),
    sections=[S(8, 1), S(15, 2), S(16, 2), S(6, 3), S(6, 3), S(16, 4), S(4, 2)],
    palette=LILAC,
    ambience="petals",
    fire=(46, 56),
)

a = "B4:.5 C#5 D5 E5 F#5 D5 F#5:1 | F5:.5 C#5 F5:1 E5:.5 C5 E5:1 | B4:.5 C#5 D5 E5 F#5 D5 F#5 B5 | A5 F#5 D5 F#5 A5:2"
b = "F#4:.5 G#4 A#4 B4 C#5 A#4 C#5:1 | D5:.5 A#4 D5:1 C#5:.5 A#4 C#5:1 | F#4:.5 G#4 A#4 B4 C#5 A#4 C#5:1 | D5:.5 A#4 D5:1 C#5:2"
# How it comes home at the end of each round, the F sharp part an octave higher, and how it all falls down
home = a.rsplit("|", 1)[0] + "| F#5:.5 D5 F#5 B5 "
top = "F#5:.5 G#5 A#5 B5 C#6 A#5 C#6:1 | D6:.5 A#5 D6:1 C#6:.5 A#5 C#6:1 | F#5:.5 G#5 A#5 B5 C#6 A#5 C#6:1 | D6:.5 A#5 D6:1 C#6:2"
shout, flee = "R:1 B5 R:2 | R:1 B5 R:2", "B4:.5 C#5 D5 E5 F#5 D5 F#5 B5 | A#5 F#5 A#5 C#6 B5:2"
fall = [shout, flee, shout, flee, shout, "R:1 B5 B5 B5 | B5:1 B5 B5 B5", rest(8), "R:1 B5 R:2"]
ha, hb = "Bm | C# C | Bm | D", "F# | F#aug F# | F# | F#aug F#"
add(
    id="rey-montana",
    title="In the Hall of the Mountain King",
    composer="Edvard Grieg",
    collection="Great melodies",
    bpm=104,
    meter=(4, 4),
    key="b",
    style="troll",
    rubato=0,
    ritard=0,
    accel=0.65,
    subtitle="From Peer Gynt: faster and faster!",
    about="It starts on tiptoe and ends in a stampede. To keep it under control, lower the speed and work it up little by little.",
    melody=J([rest(8), *[a, a, b, b, a, home + "B4:2"] * 2, a, a, top, top, a, home + "B5:2", *fall]),
    chords=J(
        ["Bm | Bm", *[ha, ha, hb, hb, ha, "Bm | C# C | Bm | Bm"] * 3]
        + [
            "Bdim | Bm | G Bm | F# Bm",
            "Bdim | Bm | G Bm | F# Bm",
            "Bdim | Bdim | Bdim | Bdim",
            "Bm | Bm | Bm",
        ]
    ),
    sections=[S(2, 0), S(24, 0), S(24, 1), S(16, 2), S(8, 3), S(15, 4)],
    palette=FIRE,
    ambience="sparks",
    fire=(50, 58, 66, 74, 78, 82, 88),
)

pk = "E5:.25 D#5"
e1 = "E5:.25 D#5 E5 B4 D5 C5 | A4:.5 R:.25 C4 E4 A4 | B4:.5 R:.25 E4 G#4 B4 | C5:.5 R:.25 E4 E5 D#5 | E5 D#5 E5 B4 D5 C5 | A4:.5 R:.25 C4 E4 A4 | B4:.5 R:.25 E4 C5 B4 | "
eb = "E5:.75 G4:.25 F5 E5 | D5:.75 F4:.25 E5 D5 | C5:.75 E4:.25 D5 C5 | B4:.5 E4:.5 " + pk
h = "E | Am | E | Am | E | Am | E | Am"
hb = "C | G | Am | E"
to_b = e1 + "A4:.5 R:.25 B4 C5 D5"
add(
    id="para-elisa",
    title="Für Elise",
    composer="Ludwig van Beethoven",
    collection="Great melodies",
    bpm=66,
    meter=(3, 8),
    beat=0.5,
    key="a",
    style="elise",
    rubato=0,
    ritard=3,
    subtitle="Bagatelle WoO 59, arrangement",
    about="Nobody knows for certain who Elise was. The left hand is the original; little by little the strings join in.",
    melody=J(["R:1 " + pk, e1 + "A4:.5 R:.5 " + pk, to_b, eb, to_b, eb, e1 + "A4:.5 R:1", "A4:1.5"]),
    chords=J(["Am", h, h, hb, h, hb, h, "Am"]),
    sections=[S(1, 0), S(8, 1), S(8, 1), S(4, 2), S(8, 2), S(4, 3), S(8, 2), S(1, 1)],
    extra={"silent": tuple(s + k for s in (1, 9, 21, 33) for k in (0, 4))},
    palette=LILAC,
    ambience="petals",
    fire=(41,),
)

# The whole work. What the first hand plays over the reach of a flute, or while it breathes, is in the band
eb2 = "E5:.75 G4:.25 F5 E5 | D5:.75 F4:.25 E5 D5 | C5:.75 E4:.25 D5 C5 | B4:.5 R:.25 E4 E5 R | R:.25 E5 E6 D#5 E5 D#5 | E5 D#5 E5 D#5 E5 D#5"
e_run = "C5:.125 G5 G4 G5 A4 G5 B4 G5 C5 G5 D5 G5 | E5 G5 C6 B5 A5 G5 F5 E5 D5 G5 F5 D5"
e_sun = "C5:1 F5:.375 E5:.125 | E5:.5 D5 Bb5:.375 A5:.125 | A5:.25 G5 F5 E5 D5 C5 | Bb4:.5 A4 A4:.125 G4 A4 Bb4 | C5:1 D5:.25 D#5 | E5:.75 E5:.25 F5 A4 | C5:1 D5:.375 B4:.125"
e_end = "E5:.125 F5 E5 D#5 E5 B4 E5 D#5 E5 B4 E5 D#5 | E5:.75 B4:.25 E5 D#5 | E5:.75 B4:.25 E5 D#5 | E5 D#5 E5 D#5 E5 D#5"
e_dark = "C#5:1.5 | D5:1 E5:.25 F5 | F5:1 F5:.5 | E5:1.5 | D5:1 C5:.25 B4 | A4:1 A4:.5 | A4 C5 B4 | A4:1.5 | C#5:1.5 | D5:1 E5:.25 F5 | F5:1 F5:.5 | F5:1.5 | Eb5:1 D5:.25 C5 | Bb4:1 A4:.5 | G#4:1 G#4:.5 | A4:1 R:.5 | B4:.5 R:1"
e_climb = f"R:1.5 | A4:{1 / 6!r} C5 E5 A5 C6 E6 D6 C6 B5 | A5:.5 R:1 | R:1.5 | C#6:{1 / 6!r} C6 B5 Bb5 A5 G#5 G5 F#5 F5"
to_b2 = e1 + "A4:.5 R:.25 B4 C5 D5"
hb2 = "C | G | Am | E | E | E"
add(
    id="fur-elise",
    title="Für Elise, whole",
    composer="Ludwig van Beethoven",
    collection="Great melodies",
    bpm=66,
    meter=(3, 8),
    beat=0.5,
    key="a",
    style="elise",
    rubato=0,
    ritard=3,
    subtitle="Bagatelle WoO 59",
    about="Everybody knows its first page. It has two more: one in the sun, with runs, and a dark one where the same low note beats like a heart. The left hand is Beethoven’s, and the climb of the end is shared between the flute and the piano.",
    rights="Public domain. Copied from public domain transcriptions of the whole work in the PDMX collection, three of them compared. Our own arrangement, GPL-3.0.",
    melody=J(
        [
            "R:1 " + pk,
            e1 + "A4:.5 R:.5 " + pk,
            to_b2,
            eb2,
            to_b2,
            eb2,
            e1 + "A4:.5 R:.25 C5 C5 C5",
            e_sun,
            e_run,
            e_run,
            e_end,
        ]
        + [to_b2, eb2, e1 + "A4:.5 R:1", e_dark, e_climb, to_b2, eb2, e1 + "A4:1.5"]
    ),
    chords=J(
        [
            "Am",
            h,
            h,
            hb2,
            h,
            hb2,
            h,
            "F | Bb | C7 | F | F | Am Dm | C G7",
            "C G7 | C G7 | C G7 | C G7",
            "E | E | E | E",
            h,
            hb2,
            h,
        ]
        + [
            "Edim | Dm | G#dim | Am | Dm | D#dim | Am E | Am | Edim | Dm | Bb | Bb | Eb | Bb | G#dim | Am | E7"
        ]
        + ["Am | Am | Am | E | E", h, hb2, h]
    ),
    sections=[
        S(1, 0),
        S(16, 1),
        S(6, 2),
        S(8, 2),
        S(6, 3),
        S(8, 2),
        S(15, 3),
        S(8, 2),
        S(6, 3),
        S(8, 2),
        S(17, 4),
        S(5, 4),
        S(8, 2),
        S(6, 3),
        S(8, 1),
    ],
    palette=LILAC,
    ambience="petals",
    fire=(100, 125),
)


# ───────────────────────────────── Calentar
def X(*n):
    return J([f"{x}:3 R:1" for x in n])


add(
    id="notas-largas",
    title="Breathe",
    composer="Tutti Academy",
    collection="Warm-ups",
    bpm=72,
    meter=(4, 4),
    key="G",
    style="ballad",
    rubato=0,
    ritard=2,
    subtitle="Long notes with piano and strings",
    about="The exercise that improves your sound the most, without the boredom of doing it in silence. Listen to how your note fits into each chord.",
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
    palette=SEA,
    ambience="bubbles",
    fire=(9,),
    rights="Original Tutti Academy exercise, GPL-3.0.",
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
    title="The swing staircase",
    composer="Tutti Academy",
    collection="Warm-ups",
    bpm=132,
    meter=(4, 4),
    key="G",
    style="swing",
    swing=True,
    rubato=0,
    ritard=1,
    subtitle="Five-note scales",
    about="The G scale in little pieces, one step higher each time, with double bass and piano. Once it is clean, raise the speed.",
    melody=J([rest(16), E, E, "G4:1 R:3"]),
    chords=J(["G | Em | Am | D7", h, h, "G"]),
    sections=[S(4, 0), S(14, 1), S(14, 3), S(1, 3)],
    palette=SEA,
    ambience="sparks",
    fire=(32,),
    rights="Original Tutti Academy exercise, GPL-3.0.",
)
