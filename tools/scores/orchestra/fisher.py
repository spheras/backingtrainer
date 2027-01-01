"""Fisher’s Hornpipe: nobody is sure who Fisher was. Here he takes his name seriously: he sits on the bank before the sun is up, nothing bites for a long time, and then everything bites at once.

Who plays, and why. Guitar: Fisher, who is not in a hurry. Plucked double basses: the river bed. Harp: the water. Clarinet: a duck that comments on everything. Plucked violas and cellos: the float, that bobs.
Piano, violins, violas and cellos: the fish, by the basketful. Horns: the sun. Tambourine: the scales."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (36, 4)
WHY = "It is a hornpipe, and with one fish nobody goes home. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 g2 | d3 g2 | d3 a2 | d3 a2 | d3 g2 | d3 g2 | d3 a2 | d3"
    low_b = "a2 | d3 | a2 | e3 a2 | g2 | d3 | g2 a2 | d3"
    mid_b = "c#4 | d4 | c#4 | b3 a3 | b3 | a3 | b3 g3 | f#3"
    top_b = "e4 | f#4 | e4 | d4 c#4 | d4 | d4 | d4 c#4 | d4"

    # 0-3: before the sun is up
    p(
        "guitar",
        "p d3:.5 a3 d4 f#4 a3 f#4 d4 a3 | g2 d3 g3 b3 d4 b3 g3 d3 | d3 a3 d4 f#4 a3 f#4 d4 a3 | > [a2 e3 g3 c#4]!:2 r",
        0,
        level=0.42,
    )

    # 4-11: nothing bites
    feet("guitar", 4, 12, 0.44)
    off("guitar", 4, 12, 0.38)
    feet("basses_pizz", 4, 12, 0.38)

    # 12-19: the float
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.38)
    off("harp", 12, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.38)
    hold("bassoon", 12, low_a, level=0.32)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:3 p (a4:.25 f#4 > d4:.4) r:.1", 12, level=0.26)
    s.beat("triangle", "..o...o.", 12, 7, level=0.11)

    # 20-27: the first
    feet("piano", 20, 28, 0.42)
    off("piano", 20, 28, 0.32)
    feet("basses_pizz", 20, 28, 0.42)
    hold("violas", 20, mid_b)
    hold("cellos", 20, low_b)
    s.beat("tambourine", "..o...o.", 20, 8, level=0.12)

    # 28-35: by the basketful
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.38, "mp")
    off("guitar", 28, 35, 0.34, "mp")
    feet("basses_pizz", 28, 35, 0.46, "mp")
    hold("violins", 28, top_b, "pp", "mp")
    hold("violas", 28, mid_b, "pp", "mp")
    hold("cellos", 28, low_b, "pp", "mp")
    hold("horn", 28, "a3 | a3 | a3 | b3 a3 | b3 | a3 | b3 a3 | a3", "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 35, level=0.46)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.14)
    s.beat("snare_tap", "o...o.oo", 28, 7, level=0.11)

    # 36-39: the duck has the last word
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 d4 b3 g3 d3 | d3 a3 d4 f#4 a3 f#4 d4 a3 | > [a2 e3 g3 c#4]!:2 r | pp [d3 a3 d4 f#4]!:3 r:1",
        36,
        level=0.42,
    )
    p("clarinet", "r:4 | r:4 | r:2 p (e5:.5 c#5 > a4:.7) r:.3 | r:1 pp d4:.6. r:2.4", 36, level=0.24)
    p("basses_pizz", "p g2:1. r:3 | d2:1. r:3 | r:4 | pp d2:1. r:3", 36, level=0.36)

    s.trim |= {"guitar": -11, "harp": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 1.1), (19, 1.05), (20, 0.86), (27, 0.8), (28, 0.62), (35, 0.62), (36, 1.05), (39, 1.05)])  # fmt: skip
