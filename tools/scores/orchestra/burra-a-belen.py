"""A donkey on the way to Bethlehem: it carries chocolate, and its rider mends his clothes on the road, sings nonsense and is not at all in a hurry. The donkey is the only one that looks where they are going.

Who plays, and why. Claves: the hoofs on the stones. Bassoon: the donkey, with its opinion. Guitar: the one who rides. Tambourine, clap and frame drum: what is played with this carol in any Spanish kitchen.
Glockenspiel and sleigh bells: the “rin, rin” that the verse speaks of. Violins, violas and cellos: the road, all downhill. Piano: the village where they stop to eat."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (72, 4)
WHY = "It is a carol, and the road to Bethlehem is long. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | g2 | b2 | d3 | a2 | d3 | a2 | d3"
    low_b = "d3 | g2 | d3 | g2 | g2"
    low_c = "d3 | g2 | d3 | g2 | a2 | b2 | d3 | g2"
    mid_a = "b3 | b3 | b3 | a3 | a3 | a3 | a3 | a3"
    mid_b = "a3 | b3 | a3 | b3 | g3"
    mid_c = "a3 | b3 | a3 | b3 | c4 | b3 | f#3 | g3"
    top_a = "d4 | d4 | d4 | c4 | c4 | c4 | c4 | c4"
    top_b = "c4 | d4 | c4 | d4 | b3"
    top_c = "c4 | d4 | c4 | d4 | e4 | d4 | c4 | b3"
    rin = " | ".join(["r:1 p d6:.5 d6 a5:1", "r:1 p b5:.5 b5 g5:1"] * 2 + ["r:3"] * 4)

    # 0-3: hoofs
    s.beat("claves", "o.oo..", 0, 4, level=0.12)
    p(
        "bassoon_short",
        "p g2:1. r:.5 d3:.5. d3:1. | c3:1. r:2 | g2:1. r:.5 d3:.5. d3:1. | > d3:1. a2:1. r",
        0,
        level=0.4,
    )

    # 4-16: the one who rides
    feet("guitar", 4, 30, 0.44)
    off("guitar", 4, 30, 0.38)
    s.beat("claves", "o.oo..", 4, 12, level=0.1)
    feet("bassoon_short", 12, 17, 0.34)

    # 17-37: rin, rin
    feet("basses_pizz", 17, 38, 0.4)
    s.beat("tambourine", "..o.o.", 17, 21, level=0.12)
    hold("violas", 17, mid_a)
    hold("violas", 25, mid_b)
    feet("guitar", 30, 38, 0.44)
    off("guitar", 30, 38, 0.38)
    p("glockenspiel", rin, 30, level=0.13)
    s.beat("sleigh_bells", "o.o.o.", 30, 8, level=0.09)
    hold("violas", 30, mid_c)
    hold("cellos", 30, low_c)

    # 38-50: the village where they eat
    feet("piano", 38, 51, 0.42)
    off("piano", 38, 51, 0.32)
    feet("basses_pizz", 38, 51, 0.4)
    hold("violas", 38, mid_a)
    hold("cellos", 38, low_a)
    hold("violins", 46, top_b)
    hold("violas", 46, mid_b)
    hold("cellos", 46, low_b)
    s.beat("frame_drum", "o...o.", 38, 13, level=0.16)

    # 51-71: all downhill
    feet("piano", 51, 71, 0.46, "mp")
    off("piano", 51, 71, 0.36, "mp")
    off("guitar", 51, 71, 0.34, "mp")
    feet("basses_pizz", 51, 71, 0.44, "mp")
    hold("violins", 51, top_a, "pp", "mp")
    hold("violas", 51, mid_a, "pp", "mp")
    hold("cellos", 51, low_a, "pp", "mp")
    hold("violins", 59, top_b, "pp", "mp")
    hold("violas", 59, mid_b, "pp", "mp")
    hold("cellos", 59, low_b, "pp", "mp")
    hold("violins", 64, top_c, "pp", "mp")
    hold("violas", 64, mid_c, "pp", "mp")
    hold("cellos", 64, low_c, "pp", "mp")
    p("glockenspiel", rin, 64, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 71, level=0.46)
    s.beat("tambourine", "..o.o.", 51, 20, level=0.13)
    s.beat("frame_drum", "x...o.", 51, 20, level=0.18)
    s.beat("sleigh_bells", "o.o.o.", 64, 7, level=0.1)

    # 72-75: and what the donkey thinks
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:3 | [g2 d3 g3 b3]!:3 | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        72,
        level=0.42,
    )
    p("bassoon_short", "r:3 | r:3 | r:1 p d3:1. a2. | pp g2:1. r:2", 72, level=0.38)
    s.beat("claves", "o.oo..", 72, 2, level=0.1)

    s.trim |= {"guitar": -11, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "bassoon_short": -7, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (16, 1.1), (17, 1), (29, 0.95), (30, 0.95), (37, 0.92), (38, 0.84), (50, 0.78), (51, 0.66), (71, 0.66), (72, 1.1), (75, 1.1)])  # fmt: skip
