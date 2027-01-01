"""The Flowers of Edinburgh: some say that they were the ladies of the town, and others that it was the smell of its streets. This band takes no side: it begins in a drawing room with the windows shut and ends down in the street.

Who plays, and why. Harpsichord: the drawing room. Oboe: who looks out of the window. Plucked strings: the heels on the stairs. Violins, violas and cellos: the dresses. Guitar and frame drum: the street.
Bassoon: the coachman. Horns: the castle, above everybody."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a reel, and nobody dances it once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "G/D": ("d3", "g2", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/A": ("a2", "d3", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 a2 | b2 c3 | g2 | c3 d3 | e3 | g2 c3 | d3 | g2"
    low_b = "e3 b2 | e3 b2 | e3 b2 | e3 d3 | b2 | c3 | d3 | g2"
    mid_a = "b3 a3 | b3 c4 | b3 | g3 a3 | b3 | b3 c4 | b3 a3 | g3"
    mid_b = "b3 | b3 | b3 | b3 a3 | b3 | c4 | b3 a3 | g3"
    top_a = "d4 | d4 e4 | d4 | e4 d4 | e4 | d4 e4 | d4 c4 | b3"
    top_b = "g4 f#4 | g4 f#4 | g4 f#4 | g4 f#4 | g4 | g4 | d4 c4 | b3"

    # 0-3: the drawing room
    p(
        "harpsichord",
        "p g2:.5 d3 g3 b3 d4 b3 g3 d3 | c3 g3 c4 e4 g3 e4 c4 g3 | g2 d3 g3 b3 d4 b3 g3 d3 | > [d3 a3 c4 f#4]!:2 r",
        0,
        level=0.42,
    )

    # 4-19: with the windows shut
    feet("harpsichord", 4, 20, 0.42)
    off("harpsichord", 4, 20, 0.36)
    hold("cellos", 12, low_a)
    off("violas_pizz", 12, 20, 0.34)

    # 20-35: down the stairs
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.4)
    p("oboe", "r:4 | r:4 | r:4 | r:2 p (e4:.5 f#4 > a4:.7) r:.3", 20, level=0.26)
    hold("violas", 28, mid_b)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.11)

    # 36-51: the street
    feet("guitar", 36, 52, 0.44)
    off("guitar", 36, 52, 0.38)
    feet("basses_pizz", 36, 52, 0.4)
    feet("bassoon", 36, 44, 0.34)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("frame_drum", "o..oo.o.", 36, 15, level=0.2)

    # 52-67: and the castle above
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
    hold("horn", 60, "b3 | b3 | b3 | b3 a3 | b3 | c4 | b3 a3 | g3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("frame_drum", "x..oo.o.", 52, 15, level=0.22)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.13)

    # 68-71: somebody shuts the window again
    p(
        "harpsichord",
        "p c3:.5 g3 c4 e4 g3 e4 c4 g3 | g2 d3 g3 b3 d4 b3 g3 d3 | > [d3 a3 c4 f#4]!:2 r | pp [g2 d3 g3 b3]!:3 r:1",
        68,
        level=0.4,
    )
    p("oboe", "r:4 | r:1 p (d5:.5 b4 > g4:1.4) r:.6 | r:4 | r:4", 68, level=0.24)

    s.trim |= {"harpsichord": -8, "guitar": -11, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (19, 1.05), (20, 1.1), (35, 1), (36, 1), (51, 0.86), (52, 0.62), (67, 0.62), (68, 1), (71, 1)])  # fmt: skip
