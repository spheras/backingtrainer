"""No Land More Lovely: the heat has gone down, and under the lime trees of the square those of every evening sit down at the table of every evening. They sing with their elbows on it. None of them has travelled much, and they are quite sure.

Who plays, and why. Guitar: somebody brings it. Cellos and violas: the trees, and the wind that is only heard when nobody speaks. Clarinet: a friend who sings a second voice and never agrees beforehand. Violins: the light that goes.
Piano, horns and plucked basses: everybody, with the last verse."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -20
ROUND = (32, 2)
WHY = "It is a song of several verses, and the evening is long. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | d3 | g2 | d3 | g3 | d3 | g2 | g3 | d3 | g2",
        "violas": "b3 | a3 | b3 | a3 | b3 | c4 | b3 | b3 | c4 | b3",
        "violins": "d4 | f#4 | d4 | f#4 | g4 | f#4 | d4 | g4 | f#4 | d4",
    }

    # 0-1: somebody brings a guitar
    p("guitar", "p g2:.5 d3 g3 b3 d4:1 | > [d3 a3 c4 f#4]!:2.5 r:.5", 0, level=0.46)

    # 2-11: elbows on the table
    wave("guitar", 2, 12, 0.42)
    hold("cellos", 6, "g3 | d3 | g2 | g3 | d3 | g2")

    # 12-21: a second voice
    feet("cellos_pizz", 12, 22, 0.42)
    off("guitar", 12, 22, 0.36)
    hold("violas", 12, lines["violas"])
    p("clarinet", "r:3 | r:3 | r:3 | r:3 | pp < (g4:1.5 b4:.5 a4 g4 | p f#4:1 a4:1 > f#4:.6) r:.4 | pp < (g4:1 d4:1 > b3:.6) r:.4 | pp < (g4:1.5 b4:.5 a4 g4 | p f#4:1 a4 > c4 | b3:2.4) r:.6", 12, level=0.26)  # fmt: skip

    # 22-31: everybody
    feet("piano", 22, 31, 0.46, "mp")
    off("piano", 22, 31, 0.34, "mp")
    feet("basses_pizz", 22, 31, 0.44, "mp")
    for inst in lines:
        hold(inst, 22, lines[inst], "pp", "mp")
    hold("horn", 26, "b3 | a3 | b3 | b3 | a3 | b3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 31, level=0.44)

    # 32-35: the lamps
    p("guitar", "p c3:.5 g3 c4 e4:1.5 | g2:.5 d3 g3 b3:1.5 | > d3:.5 a3 c4 f#4:1.5 | pp [g2 d3 g3 b3]!:2.7 r:.3", 32, level=0.42)  # fmt: skip
    p("clarinet", "r:3 | pp < (b3:1 d4 g4 | p > f#4:2 a4:1 | g4:2) r:1", 32, level=0.22)

    s.trim |= {"guitar": -10, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (2, 1.15), (5, 1.1), (6, 1), (11, 1), (12, 0.95), (21, 0.92), (22, 0.66), (31, 0.64), (32, 1.1), (35, 1.1)])  # fmt: skip
