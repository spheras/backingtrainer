"""Kelvingrove: an invitation to walk, along a river with trees, where there is a park today. Nobody runs in it: the harp is the water, and the others are met on the way.

Who plays, and why. Harp: the river, that is beside them from the beginning to the end. Cellos and violas: the two who walk. Oboe: a bird, when the tune takes breath.
Violins: the leaves. Bassoon and horn: the shade under the big trees. Piano: the bridge, where one stops to look. Double basses, plucked: the steps."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -21
ROUND = (68, 4)
WHY = "It is a song of several verses, and the path of the river goes round the park. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[d3 g3 b3]"),
    "G/B": ("b2", "d3", "[d3 g3 d4]"),
    "C": ("c3", "g2", "[e3 g3 c4]"),
    "Cm": ("c3", "g2", "[eb3 g3 c4]"),
    "D/A": ("a2", "d3", "[d3 f#3 a3]"),
    "D/F#": ("f#2", "d3", "[d3 a3 d4]"),
    "D7/F#": ("f#2", "d3", "[d3 a3 c4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7/C#": ("c#3", "a2", "[e3 g3 a3]"),
    "Am": ("a2", "e3", "[e3 a3 c4]"),
    "Am7/G": ("g2", "e3", "[e3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | a2 | b2 | g2 | c3 | c#3 | d3 | d3"
    low_b = "g2 | a2 | b2 | g2 | c3 | c3 | g2 | g2"
    low_c = "a2 | g2 | f#2 | d3 | g2 | c#3 | d3 | d3"
    low_d = "g2 | f#2 | e3 | e3 | c3 | c3 | g2 | g2"
    mid_a = "b3 | a3 | g3 | g3 | g3 | g3 | f#3 | f#3"
    mid_b = "b3 | a3 | g3 | g3 | g3 | g3 | g3 | g3"
    mid_c = "c4 | c4 | c4 | c4 | b3 | c#4 | c4 | c4"
    mid_d = "b3 | a3 | g3 | g3 | g3 | c4 | b3 | b3"
    top_b = "d4 | d4 | d4 | b3 | c4 | eb4 | d4 | d4"
    top_c = "e4 | e4 | f#4 | f#4 | d4 | e4 | d4 | d4"
    top_d = "d4 | d4 | b3 | b3 | c4 | eb4 | d4 | d4"

    # 0-3: the water
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 e3 g3 c4 g3 e3 | g2 d3 g3 b3 g3 d3 | > [d3 f#3 a3 c4]!:2.5 r:.5",
        0,
        level=0.46,
    )
    p("oboe", "r:3 | r:3 | r:1 p (d5:.5 b4 > g4:.8) r:.2 | r:3", 0, level=0.26)

    # 4-19: two go out walking
    wave("harp", 4, 20, 0.44)
    hold("cellos", 12, low_b)
    hold("violas", 12, mid_b)

    # 20-35: under the trees
    wave("harp", 20, 36, 0.42)
    hold("cellos", 20, low_c)
    hold("horn", 20, mid_c)
    p("oboe", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 p (d5:.5 c5 > a4:.8) r:.2 | r:3", 20, level=0.26)
    hold("bassoon", 28, low_d, level=0.36)
    hold("violas", 28, mid_d)
    hold("violins", 28, top_d)
    feet("basses_pizz", 20, 36, 0.34)

    # 36-51: the bridge
    off("piano", 36, 52, 0.34)
    feet("piano", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violas", 44, mid_b)
    hold("cellos", 44, low_b)
    hold("violins", 44, top_b)
    p("oboe", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 p (d5:.5 c5 > a4:.8) r:.2 | r:3", 36, level=0.26)

    # 52-67: the whole park
    wave("harp", 52, 66, 0.44, "mp")
    feet("basses_pizz", 52, 67, 0.4)
    hold("violins", 52, top_c, "pp", "p")
    hold("violas", 52, mid_c, "pp", "p")
    hold("cellos", 52, low_c, "pp", "p")
    hold("bassoon", 52, low_c, level=0.36)
    hold("violins", 60, top_d, "pp", "p")
    hold("violas", 60, mid_d, "pp", "p")
    hold("cellos", 60, low_d, "pp", "p")
    hold("horn", 60, "b3 | a3 | g3 | g3 | g3 | g3 | g3 | g3")
    p("harp", "p [g2 d3 g3 b3]!:3 | r:3", 66, level=0.42)

    # 68-71: the water goes on alone
    p(
        "harp",
        "p c3:.5 e3 g3 c4 g3 e3 | g2 d3 g3 b3 g3 d3 | > c3 eb3 g3 c4 g3 eb3 | pp [g2 d3 g3 b3 d4]!:3",
        68,
        level=0.42,
    )
    p("oboe", "r:3 | r:1 p (d5:.5 b4 > g4:.8) r:.2 | r:3 | r:3", 68, level=0.24)
    hold("cellos", 68, "c3 | g2 | c3 | g2")

    s.trim |= {"harp": -4, "oboe": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "bassoon": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 0.92), (19, 0.9), (20, 0.84), (35, 0.76), (36, 0.82), (51, 0.74), (52, 0.66), (67, 0.68), (68, 0.95), (71, 1)])  # fmt: skip
