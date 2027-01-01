"""Haste to the Wedding: everybody is late. One is looking for a shoe, another for the ring, and the bells have begun. They all arrive at the same time, out of breath, and that is the wedding.

Who plays, and why. Glockenspiel and bells: the church, which does not wait. Plucked strings: those who run. Short bassoon: the grandfather, who does not. Clarinet: the one with the ring. Harp: the bride.
Piano, violins, violas and cellos: the party. Horns: the father’s speech, luckily short. Tambourine and triangle: the children."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a jig for a wedding, and those last until the next day. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "c3 | f2 | c3 | d3 g2 | c3 | f2 | c3 g2 | c3"
    low_b = "c3 a2 | d3 g2 | c3 a2 | f2 g2 | c3 a2 | f2 | c3 g2 | c3"
    mid_a = "c4 | c4 | c4 | a3 b3 | c4 | c4 | c4 b3 | c4"
    mid_b = "e4 c#4 | d4 b3 | e4 c#4 | c4 b3 | e4 c4 | c4 | c4 b3 | c4"
    top_a = "e4 | f4 | e4 | d4 | e4 | f4 | e4 f4 | e4"
    top_b = "g4 | f4 | g4 | f4 | g4 e4 | f4 | e4 f4 | e4"

    # 0-3: the bells have begun
    p(
        "glockenspiel",
        "p g6:.5 e6 c6 g6 e6 c6 | a6 f6 c6 a6 f6 c6 | g6 e6 c6 g6 e6 c6 | > [b5 d6]:1.5 r",
        0,
        level=0.16,
    )
    p(
        "cellos_pizz",
        "p c3:1. r:.5 g2:1. r:.5 | f2:1. r:.5 c3:1. r:.5 | c3:1. r:.5 g2:1. r:.5 | > g2:1. r:2",
        0,
        level=0.42,
    )

    # 4-19: where is the other shoe?
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.38)
    s.beat("triangle", "..o..o", 12, 7, level=0.11)

    # 20-35: the bride
    feet("harp", 20, 36, 0.44)
    off("harp", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    hold("violas", 20, mid_b)
    hold("cellos", 28, low_b)
    hold("violas", 28, mid_b)
    s.beat("triangle", "..o..o", 20, 15, level=0.11)

    # 36-51: the ring has turned up
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    p("clarinet", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 p (g4:.5 c5 > e5:.4) r:.6", 36, level=0.24)
    s.beat("tambourine", "..o..o", 36, 15, level=0.12)

    # 52-67: the wedding
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "c4 c#4 | d4 b3 | c4 c#4 | c4 b3 | c4 | c4 | c4 b3 | c4", "pp", "p")
    p("bells", "p c4:1.5 g4:1.5 | r:3 | c4:1.5 g4:1.5 | r:3", 52, level=0.13)
    p("piano", "mp [c3 g3 c4 e4]!:2.5 r:.5", 67, level=0.46)
    s.beat("tambourine", "..o..o", 52, 15, level=0.14)
    s.beat("triangle", "...o..", 52, 15, level=0.12)

    # 68-71: the last one arrives
    p(
        "harp",
        "p f2:.5 c3 a3 c4 a3 c3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:1.5 r | pp [c3 g3 c4 e4]!:2.6 r:.4",
        68,
        level=0.42,
    )
    p("glockenspiel", "r:3 | r:3 | r:3 | p g6:.5 e6 c6:1.5 r:.5", 68, level=0.14)
    p("bassoon_short", "r:3 | r:3 | r:1.5 p g2:1. r:.5 | pp c3:1. r:2", 68, level=0.34)

    s.trim |= {"harp": -4, "glockenspiel": -8, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 0.9), (19, 0.9), (20, 0.95), (35, 0.88), (36, 0.84), (51, 0.76), (52, 0.64), (67, 0.64), (68, 1.05), (71, 1.05)])  # fmt: skip
