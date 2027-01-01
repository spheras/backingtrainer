"""Ding Dong Merrily on High: a dance of 1589 that a bell ringer put words to three centuries later. So there are two things at once: people dancing in the square, and up above, those who pull the ropes.

Who plays, and why. Bells and glockenspiel: the tower. Harpsichord and frame drum: the dance of 1589. Plucked strings: the dancers, on their toes. Trombones: the old wind players, who went with the choir.
Violins, violas and cellos: the long “gloria”. Piano: the square, full. Horns: the sky, which in the carol is opened."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a dance and a carol of several verses, and bells do not ring once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 c3 | d3 | c3 d3 | g2"
    low_b = "g2 | c3 d3 | g2 e3 | a2 d3 | e3 a2 | d3 | c3 d3 | g2"
    mid_a = "b3 g3 | f#3 | g3 a3 | g3"
    mid_b = "b3 | c4 a3 | b3 | c4 a3 | b3 g3 | a3 | g3 a3 | g3"
    top_a = "d4 c4 | a3 | c4 | b3"
    top_b = "g4 | g4 f#4 | d4 e4 | e4 d4 | e4 c#4 | c4 | c4 | b3"

    # 0-3: the tower
    p("bells", "p g4:2 d4 | c5:2 g4 | g4:2 d4 | > d4:2 r", 0, level=0.15)
    p("glockenspiel", "p b6:1 g6 d6 b5 | c7 g6 e6 c6 | b6 g6 d6 b5 | r:4", 0, level=0.14)
    p("harpsichord", "r:4 | r:4 | r:4 | p > [d3 a3 c4 f#4]!:2 r", 0, level=0.4)

    # 4-19: the dance of 1589
    feet("harpsichord", 4, 20, 0.42)
    off("harpsichord", 4, 20, 0.36)
    s.beat("frame_drum", "o...o.o.", 4, 15, level=0.18)
    feet("cellos_pizz", 12, 20, 0.4)
    off("violas_pizz", 12, 20, 0.34)

    # 20-35: the gloria
    feet("cellos_pizz", 20, 36, 0.42)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    hold("trombone", 20, mid_b, level=0.32)
    hold("trombone", 28, mid_a, level=0.32)
    hold("trombone", 32, mid_a, level=0.32)
    hold("violins", 28, top_a)
    hold("violins", 32, top_a)
    hold("cellos", 28, low_a)
    hold("cellos", 32, low_a)
    s.beat("triangle", "..o...o.", 20, 15, level=0.11)

    # 36-43: the square
    feet("piano", 36, 44, 0.44)
    off("piano", 36, 44, 0.34)
    feet("basses_pizz", 36, 44, 0.42)
    hold("violins", 36, top_b)
    hold("violas", 36, mid_b)
    hold("cellos", 36, low_b)
    s.beat("frame_drum", "o...o.o.", 36, 8, level=0.18)

    # 44-51: the sky is opened
    feet("piano", 44, 51, 0.5, "mp")
    off("piano", 44, 51, 0.4, "mp")
    feet("basses_pizz", 44, 51, 0.48, "mp")
    hold("violins", 44, top_b, "pp", "mf")
    hold("violas", 44, mid_b, "pp", "mf")
    hold("cellos", 44, low_b, "pp", "mf")
    hold("horn", 44, "b3 | c4 a3 | b3 | c4 a3 | b3 g3 | a3 | g3 a3 | g3", "pp", "p")
    p(
        "glockenspiel",
        "p d6:1 b5 g5 r | c6 a5 r:2 | b5:1 g5 r:2 | r:4 | r:4 | r:4 | r:4 | g5:1 b5 d6 r",
        44,
        level=0.12,
    )
    p("bells", "p g4:4 | r:4 | r:4 | r:4 | r:4 | d4:4 | r:4 | g4:4", 44, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 51, level=0.46)
    s.beat("frame_drum", "x...o.o.", 44, 7, level=0.2)
    s.beat("tambourine", "..o...o.", 44, 7, level=0.13)

    # 52-55: they let go of the ropes
    p("glockenspiel", "p c7:1 g6 e6 c6 | b6 g6 d6 b5 | r:4 | r:1 pp g5:1 b5 d6", 52, level=0.13)
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:2 r | pp [g2 d3 g3 b3]!:3 r:1",
        52,
        level=0.38,
    )
    p("bells", "r:4 | r:4 | r:4 | pp g4:3 r:1", 52, level=0.12)

    s.trim |= {"harpsichord": -8, "glockenspiel": -8, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (19, 1.05), (20, 1), (35, 0.95), (36, 0.76), (43, 0.72), (44, 0.62), (51, 0.62), (52, 1.05), (55, 1.05)])  # fmt: skip
