"""The Connachtman’s Rambles: he who rambles does not go anywhere: he stops at each door, drinks what there is and says good night, and it is never the last one. Four doors, and somebody more joins him at each.

Who plays, and why. Guitar: himself. Upright piano: the first door, with a party inside. Clarinet: the neighbour, who knows a joke. Violins, violas and cellos: the square, where the doors are all open.
Short bassoon: his stick on the road. Horns: the sea of the west. Frame drum and tambourine: who has been waiting for an excuse."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a jig, and there is always another door. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "F#7": ("f#2", "c#3", "[e3 a#3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 | g2 a2 | d3 a2 | b2 a2 | d3 | g2 d3 | e3 f#2 | b2"
    low_b = "d3 g2 | d3 | d3 g2 | d3 a2 | d3 g2 | d3 | e3 f#2 | b2"
    mid_a = "a3 | b3 c#4 | a3 c#4 | d4 c#4 | a3 | b3 a3 | b3 a#3 | b3"
    mid_b = "d4 | d4 | d4 | d4 c#4 | d4 | d4 | b3 a#3 | b3"
    top_a = "d4 | d4 e4 | d4 e4 | f#4 e4 | d4 | d4 f#4 | g4 e4 | d4"
    top_b = "f#4 g4 | f#4 | f#4 g4 | f#4 e4 | f#4 g4 | f#4 | g4 e4 | d4"

    # 0-3: a stick on the road
    p(
        "bassoon_short",
        "p d3:1. r:.5 a2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | > a2:1. r:2",
        0,
        level=0.4,
    )
    p(
        "guitar",
        "r:3 | r:3 | p [d3 a3 d4 f#4]!:1.5 [d3 a3 d4 f#4]! | > [a2 e3 g3 c#4]!:2.5 r:.5",
        0,
        level=0.42,
    )

    # 4-19: himself
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.38)

    # 20-35: the first door
    feet("piano_upright", 20, 36, 0.42)
    off("piano_upright", 20, 36, 0.34)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.4)
    p("clarinet", "r:3 | r:3 | r:3 | r:2 p (a4:.25 c#5 > e5:.4) r:.1", 20, level=0.26)
    s.beat("tambourine", "..o..o", 20, 15, level=0.13)
    hold("violas", 28, mid_b)

    # 36-51: the neighbour, who comes too
    feet("piano_upright", 36, 52, 0.42)
    off("piano_upright", 36, 52, 0.34)
    off("guitar", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("frame_drum", "o..o.o", 36, 15, level=0.18)

    # 52-67: the square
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
    hold("horn", 60, "a3 b3 | a3 | a3 b3 | a3 | a3 b3 | a3 | b3 a#3 | b3", "pp", "p")
    p("piano", "mp [b2 f#3 b3 d4]!:2.5 r:.5", 67, level=0.46)
    s.beat("frame_drum", "x..o.o", 52, 15, level=0.2)
    s.beat("tambourine", "..o..o", 52, 15, level=0.13)

    # 68-71: good night, and it is not the last
    p(
        "guitar",
        "p [g2 d3 g3 b3]!:3 | [d3 a3 d4 f#4]!:3 | > [a2 e3 g3 c#4]!:1.5 r | pp [d3 a3 d4 f#4]!:2.6 r:.4",
        68,
        level=0.42,
    )
    p(
        "bassoon_short",
        "p g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | a2:1. r:2 | pp d3:1. r:2",
        68,
        level=0.34,
    )
    p("clarinet", "r:3 | r:1.5 p (a4:.5 d5 > f#5:.4) r:.1 | r:3 | r:3", 68, level=0.24)

    s.trim |= {"guitar": -11, "piano_upright": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (19, 1.05), (20, 0.95), (35, 0.88), (36, 0.84), (51, 0.76), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
