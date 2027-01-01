"""A la nanita nana: a carol that is a lullaby. It is sung almost without a voice, by somebody who rocks a cradle with one foot; in the middle a lamp comes near, one sees the face of the child, and it goes away again.

Who plays, and why. Guitar: who sings. Cellos: the cradle. Oboe: the mother’s breath, when the tune takes its own. Violas: the blanket. Harp and violins: the lamp, only in the middle and at the end.
Glockenspiel: what hangs above the cradle. Horn: the night outside. Double basses, plucked: the foot that rocks."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -21.5
ROUND = (36, 4)
WHY = "It is a lullaby, and is sung until the child sleeps. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 | d3 | f3 | d3 | g2 | d3 | a2 | d3"
    low_b = "d3 | a2 | g2 | d3 | d3 | a2 | g2 | d3"
    low_c = "g2 | d3 | c3 | f2 | g2 | d3 | a2 | d3"
    mid_a = "a3 | a3 | a3 | a3 | bb3 | a3 | g3 | f3"
    mid_b = "a3 | c#4 | b3 | a3 | a3 | c#4 | b3 | a3"
    mid_c = "bb3 | a3 | bb3 | a3 | bb3 | a3 | g3 | f3"
    top_b = "f#4 | e4 | d4 | d4 | f#4 | e4 | d4 | d4"
    top_c = "d4 | f4 | e4 | c4 | d4 | d4 | c#4 | a3"

    # 0-3: the cradle
    p(
        "guitar",
        "p d3:.5 a3 d4 f4 d4 a3 | g2 d3 g3 bb3 g3 d3 | d3 a3 d4 f4 d4 a3 | > [a2 e3 g3 c#4]!:2.5 r:.5",
        0,
        level=0.44,
    )
    p("glockenspiel", "r:3 | r:3 | r:1 p a5:.5 d6 f6:1 | r:3", 0, level=0.12)

    # 4-19: almost without a voice
    wave("guitar", 4, 20, 0.42)
    hold("cellos", 12, low_a)
    hold("violas", 12, mid_a)
    p("oboe", "r:3 | r:3 | r:3 | r:1 p (d5:.5 c5 > a4:.8) r:.2", 12, level=0.2)
    feet("basses_pizz", 12, 20, 0.32)

    # 20-27: the lamp
    wave("harp", 20, 28, 0.42)
    hold("violins", 20, top_b)
    hold("violas", 20, mid_b)
    hold("cellos", 20, low_b)
    feet("basses_pizz", 20, 28, 0.34)
    p("glockenspiel", "r:3 | r:3 | r:3 | r:1 p f#5:.5 a5 d6:1", 20, level=0.11)

    # 28-35: it goes away
    wave("guitar", 28, 35, 0.42)
    hold("violins", 28, top_c)
    hold("violas", 28, mid_c)
    hold("cellos", 28, low_c)
    hold("horn", 28, "bb3 | a3 | g3 | a3 | bb3 | a3 | a3 | a3", level=0.32)
    feet("basses_pizz", 28, 35, 0.34)
    p("guitar", "p [d3 a3 d4 f4]!:2.6 r:.4", 35, level=0.42)

    # 36-39: and the child sleeps, in the light
    p(
        "guitar",
        "p g2:.5 d3 g3 bb3 g3 d3 | d3 a3 d4 f4 d4 a3 | > [a2 e3 g3 c#4]!:2.5 r:.5 | pp [d3 a3 d4 f#4]!:3",
        36,
        level=0.42,
    )
    p("glockenspiel", "r:3 | r:3 | r:3 | r:1 pp f#5:.5 a5 d6:1", 36, level=0.11)
    hold("cellos", 36, "g2 | d3 | a2 | d3")

    s.trim |= {"guitar": -10, "harp": -4, "glockenspiel": -8, "oboe": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.9), (19, 0.88), (20, 0.8), (27, 0.78), (28, 0.76), (35, 0.76), (36, 1), (39, 1)])  # fmt: skip
