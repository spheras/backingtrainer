"""Canon, easy version: the first one says something, the second one repeats it when the first has gone on to another thing, and the third one repeats it after him; and that which in a family would be a headache is the most peaceful music in the world.

Who plays, and why. Cellos, plucked: the eight notes of the bass, which are always the same. Violas: the second voice; it plays exactly what the flute has just played, four bars later. Cellos: the third, four bars after that one.
Harp: the chords of the keyboard. Violins: in the second round they come in first with the answer. Horn, piano and double basses: the floor, when the three are together. Oboe: one more who knew it by heart."""

from bt.band import legato
from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -20
ROUND = (28, 2)
WHY = "A canon could go on for ever; that is its nature. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    one = "e4 d4 | c4 b3 | a3 g3 | a3 b3"
    two = "c4 b3 | a3 g3 | f3 e3 | f3 d3"
    high = "e4 d4 | c4 b3 | a3 c4 | a3 b3"  # the same, and where it goes below a violin, the chord

    # 0-1: the keyboard
    p("harp", "p c3:.5 g3 c4 e4 g4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:1.5", 0, level=0.44)

    # 2-5: the eight notes
    feet("cellos_pizz", 2, 6, 0.44)
    off("harp", 2, 6, 0.38)

    # 6-9: the second voice
    hold("violas", 6, one, "pp", "p")
    feet("cellos_pizz", 6, 10, 0.44)
    off("harp", 6, 10, 0.36)

    # 10-14: and the third
    hold("violas", 10, two, "pp", "p")
    hold("violins", 10, high, "pp", "p")
    feet("cellos_pizz", 10, 14, 0.42)
    off("harp", 10, 14, 0.34)
    feet("basses_pizz", 10, 14, 0.36)
    p("harp", "p [c3 g3 c4 e4]!:3.5 r:.5", 14, level=0.42)

    # 15-18: by heart
    wave("harp", 15, 19, 0.4)
    feet("cellos_pizz", 15, 19, 0.42)
    hold("oboe", 15, "g4 | e4 | c4 | c4 d4", level=0.18)
    hold("violas", 15, two, "ppp", "pp")

    # 19-27: the three together
    feet("piano", 19, 27, 0.44, "mp")
    off("piano", 19, 27, 0.34, "mp")
    wave("harp", 19, 27, 0.3)
    feet("basses_pizz", 19, 27, 0.44, "mp")
    hold("violins", 19, high + " | " + high, "pp", "mp")
    hold("violas", 23, two, "pp", "mp")
    hold("cellos", 19, "c3 g2 | a2 e3 | f2 c3 | f2 g2 | c3 g2 | a2 e3 | f2 c3 | f2 g2", "pp", "mp")
    hold("horn", 23, "g3 | g3 | a3 g3 | a3 g3", "ppp", "p")
    p("piano", "mp [c3 g3 c4 e4]!:3.5 r:.5", 27, level=0.44)

    # 28-31: each one goes home after the other
    p("violas", legato("p f3:2 a3:2 | > g3:3.5 r:.5"), 28)
    p("cellos", legato("r:4 | p c3:2 e3:2 | > d3:3.5 r:.5 | pp c3:3.5 r:.5"), 28)
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 a3 f3 c3 | c3 g3 c4 e4 g4 e4 c4 g3 | > [g2 d3 f3 b3]!:3 r:1 | pp [c3 g3 c4 e4]!:3.5 r:.5",
        28,
        level=0.42,
    )

    s.trim |= {"harp": -4, "oboe": -7, "violins": -2, "violas": 1, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.05), (5, 1.05), (6, 0.98), (9, 0.96), (10, 0.88), (14, 0.86), (15, 0.98), (18, 0.96), (19, 0.72), (27, 0.68), (28, 1), (31, 1)])  # fmt: skip
