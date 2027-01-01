"""Staten Island: the ferry. On one side the people who go to work, on the other those who come back, and in the middle fifteen minutes with nothing to do but look. Somebody has brought a guitar.

Who plays, and why. Upright piano: the quay, where there is always a hurry. Guitar and strumstick: the crossing. Clarinet: a gull that wants bread. Plucked cellos: the engine. Horns and trombone: the two ferries, that greet when they pass.
Piano, violins, violas and cellos: the city, which gets bigger. Triangle: the bell to cast off."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a hornpipe, and the ferry comes back. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 | d3 | g2 d3 | e3 a2 | d3 | d3 | g2 a2 | d3"
    low_b = "d3 a2 | d3 a2 | c3 | c3 | d3 a2 | d3 a2 | d3 a2 | d3"
    mid_a = "a3 | d4 | b3 a3 | b3 c#4 | a3 | d4 | b3 c#4 | a3"
    mid_b = "d4 c#4 | d4 c#4 | c4 | e4 | d4 c#4 | d4 c#4 | d4 c#4 | d4"
    top_a = "d4 | f#4 | g4 f#4 | e4 | d4 | f#4 | g4 | f#4"
    top_b = "f#4 e4 | f#4 e4 | e4 | g4 | f#4 e4 | f#4 e4 | f#4 g4 | f#4"

    # 0-3: they cast off
    p("piano_upright", "p d3:1. [f#3 a3 d4]:.5. r a2:1. [f#3 a3 d4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | d3:1. [f#3 a3 d4]:.5. r a2:1. [f#3 a3 d4]:.5. r | > [a2 g3 c#4]!:2 r", 0, level=0.42)  # fmt: skip
    s.beat("triangle", "o.o.....", 3, 1, level=0.13)

    # 4-19: the quay
    feet("piano_upright", 4, 20, 0.42)
    off("piano_upright", 4, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.4)
    s.beat("snare_tap", "..o...o.", 12, 7, level=0.1)

    # 20-35: the crossing
    feet("guitar", 20, 36, 0.44)
    off("guitar", 20, 36, 0.38)
    off("strumstick", 20, 36, 0.26)
    feet("cellos_pizz", 20, 36, 0.38)
    p("clarinet", "r:4 | r:4 | r:4 | r:2 p (c5:.5 g4 > e4:.7) r:.3", 20, level=0.26)
    hold("violas", 28, mid_b)
    s.beat("tambourine", "..o...o.", 20, 15, level=0.12)

    # 36-51: the city gets bigger
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("snare_tap", "..o...o.", 36, 15, level=0.11)

    # 52-67: the two ferries
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    off("guitar", 52, 67, 0.34, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "a3 | a3 | g3 | c4 | a3 | a3 | a3 | a3", "pp", "p")
    hold("trombone", 60, "d3 a2 | d3 a2 | c3 | c3 | d3 a2 | d3 a2 | d3 a2 | d3", level=0.3)
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 67, level=0.46)
    s.beat("snare_tap", "x.ooo.oo", 52, 15, level=0.14)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.12)

    # 68-71: fifteen minutes, and that was all
    p(
        "guitar",
        "p [g2 d3 g3 b3]!:4 | [d3 a3 d4 f#4]!:4 | > [a2 e3 g3 c#4]!:2 r | pp [d3 a3 d4 f#4]!:3 r:1",
        68,
        level=0.42,
    )
    p("horn", "r:4 | pp < a3:2 p > a3:1.6 r:.4 | r:4 | r:4", 68, level=0.28)
    p("clarinet", "r:4 | r:4 | r:4 | r:1 pp (f#4:.5 a4 > d5:1) r:1", 68, level=0.24)

    s.trim |= {"piano_upright": -5, "guitar": -11, "strumstick": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "clarinet": -5, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (19, 1.05), (20, 1), (35, 0.95), (36, 0.84), (51, 0.76), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
