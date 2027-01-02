"""The little chicks say: they say what all children say, that they are hungry and that they are cold, and the hen does not ask them who started it. She looks for the corn, gives them a wing each, and that is that. It is a treatise on education, and it has six notes.

Who plays, and why. Plucked strings: the chicks, who cannot walk in a straight line. Short bassoon: the hen, who can. Glockenspiel: grains of corn. Guitar: the patio. Clarinet: the smallest one, who is always left behind.
Violins, violas and cellos: the wing. Horns, piano and double basses: the whole yard, at sunset."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (23, 2)
WHY = "Under her two wings, and until the next day, when they are hungry again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | c3 g2 | d3 g2 | d3 g2",
        "violas": "b3 | g3 b3 | a3 b3 | a3 b3",
        "violins": "d4 | e4 d4 | c4 d4 | c4 d4",
    }

    # 0-1: the patio
    p(
        "guitar",
        "p g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > [d3 a3 c4 f#4]!:2.5 r:1.5",
        0,
        level=0.46,
    )

    # 2-5: they cannot walk in a straight line
    feet("cellos_pizz", 2, 6, 0.44)
    off("violas_pizz", 2, 6, 0.38)

    # 6-9: the hen, who can
    feet("bassoon_short", 6, 10, 0.4)
    off("violas_pizz", 6, 10, 0.38)
    p("glockenspiel", "r:3 p d6:.25 b5 r:.5", 9, level=0.11)

    # 10-13: the corn
    feet("guitar", 10, 14, 0.42)
    off("guitar", 10, 14, 0.38)
    feet("basses_pizz", 10, 14, 0.36)
    hold("violins", 10, lines["violins"])
    p("clarinet", "r:3 p (a4:.25 b4 > d5:.3) r:.2", 13, level=0.22)

    # 14-17: a wing each
    feet("cellos_pizz", 14, 18, 0.42)
    off("violas_pizz", 14, 18, 0.34)
    feet("basses_pizz", 14, 18, 0.36)
    hold("violins", 14, lines["violins"])
    hold("violas", 14, lines["violas"])

    # 18-22: the whole yard
    feet("piano", 18, 21, 0.48, "mp")
    off("piano", 18, 21, 0.4, "mp")
    feet("basses_pizz", 18, 21, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, lines[inst], "pp", "mp")
    hold("horn", 18, lines["violas"], "pp", "p")
    p("piano", "mp [d3 a3 c4 f#4]!:1.5 r:.5 [g2 d3 g3 b3]!:2 | r:4", 21, level=0.46)
    p("glockenspiel", "p d6:.5 b5 g5 r:2.5", 22, level=0.11)

    # 23-26: they sleep
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 b3]!:3.5 r:.5",
        23,
        level=0.42,
    )
    p("bassoon_short", "p c3:1. r g2. r | g2. r d3. r | r:4 | r:4", 23, level=0.34)

    s.trim |= {"guitar": -10, "glockenspiel": -8, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (2, 1.15), (5, 1.15), (6, 1.15), (9, 1.1), (10, 0.96), (13, 0.96), (14, 0.9), (17, 0.88), (18, 0.64), (22, 0.64), (23, 1.05), (26, 1.05)])  # fmt: skip
