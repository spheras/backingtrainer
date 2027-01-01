"""I Saw Three Ships: on Christmas morning somebody looks out to sea and counts: one, two and three. Here one comes in with each verse, and the last one is the big one.

Who plays, and why. Harp: the sea, and the first ship, which hardly weighs anything. Plucked strings and guitar: the second, with people singing on board. Piano, violins, violas and cellos: the third.
Horns: the ships, when they greet the harbour. Clarinet: who counts them. Bells: the morning. Frame drum: the oars."""

from bt.band import legato
from bt.patterns import patterns

HALL = 2
LOUDNESS = -19.5
ROUND = (29, 4)
WHY = "It is a carol of many verses, all with the same tune, and is over in no time. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | b2 d3 | g2 | d3 | g2 | b2 d3 | g2 | d3 g2"
    mid_a = "b3 | b3 a3 | b3 | a3 | b3 | b3 a3 | b3 | f#3 g3"
    top_a = "d4 | d4 c4 | d4 | c4 | d4 | g4 f#4 | d4 | c4 b3"

    # 0-3: the sea
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2 r:1",
        0,
        level=0.46,
    )
    p("horn", legato("r:3 | r:3 | ppp < g3:1.5 p d4:1.5 | > c4:2") + " r:1", 0, level=0.3)

    # 4-11: one
    feet("harp", 4, 12, 0.44)
    off("harp", 4, 12, 0.38)
    p("clarinet", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:2 p d5:.4 r:.6", 4, level=0.24)

    # 12-19: two
    feet("guitar", 12, 20, 0.44)
    off("guitar", 12, 20, 0.38)
    feet("cellos_pizz", 12, 20, 0.4)
    off("violas_pizz", 12, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.38)
    hold("violas", 12, mid_a)
    s.beat("frame_drum", "o..o..", 12, 8, level=0.17)
    p("clarinet", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:2 p d5:.4. r:.1 d5:.4. r:.1", 12, level=0.24)

    # 20-28: and three
    feet("piano", 20, 27, 0.5, "mp")
    off("piano", 20, 27, 0.4, "mp")
    off("guitar", 20, 27, 0.34, "mp")
    feet("basses_pizz", 20, 27, 0.46, "mp")
    hold("violins", 20, top_a, "pp", "mp")
    hold("violas", 20, mid_a, "pp", "mp")
    hold("cellos", 20, low_a, "pp", "mp")
    hold("horn", 20, "b3 | b3 a3 | b3 | a3 | b3 | b3 a3 | b3 | a3 b3", "pp", "p")
    p("bells", "p g4:3 | r:3 | r:3 | r:3 | g4:3 | r:3 | r:3 | r:3", 20, level=0.12)
    p("piano", "mp [d3 a3 c4 f#4]!:1.5 [g2 d3 g3 b3]!:1.5 | r:3", 27, level=0.46)
    s.beat("frame_drum", "x..o.o", 20, 7, level=0.2)

    # 29-32: in the harbour
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3 d4]!:3",
        29,
        level=0.44,
    )
    p(
        "horn",
        legato("ppp < g3:1.5 p e4:1.5 | > d4:2.4 r:.6 | r:3 | ppp < g3:1.5 > d4:1.1") + " r:.4",
        29,
        level=0.28,
    )
    p("bells", "r:3 | r:3 | r:3 | pp g4:3", 29, level=0.11)

    s.trim |= {"harp": -4, "guitar": -11, "clarinet": -5, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.15), (11, 1.1), (12, 1), (19, 0.95), (20, 0.62), (28, 0.62), (29, 1.05), (32, 1.05)])  # fmt: skip
