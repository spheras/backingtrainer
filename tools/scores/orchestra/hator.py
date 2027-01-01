"""Hator, hator: come home, lad. There is a fire, there are chestnuts in the pan with holes in it, and father and mother have kept a place for him. One hears the house from far away, and he walks a little faster.

Who plays, and why. Frame drum: the small drum that in the Basque country goes with the pipe; the pipe is the tune itself. Guitar: the kitchen. Claves: the chestnuts that burst. Oboe: the mother at the door.
Violins, violas and cellos: the fire. Horns: the valley he is coming through. Piano: the table, with everybody round it."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a carol that calls somebody, and one calls more than once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "c3 | e3 | g2 | g2 | g2 | f2 | f2:2 c3:1 | c3"
    low_b = "c3 | c3 | d3 | g2 | c3 | e3 | g2 | g2"
    low_c = "g2 | c3 | g2 | c3 | g2 | c3 | g2 | c3"
    mid_a = "g3 | g3 | f3 | f3 | f3 | a3 | a3:2 g3:1 | g3"
    mid_b = "g3 | g3 | f3 | f3 | g3 | g3 | f3 | f3"
    mid_c = "b3 | g3 | b3 | g3 | b3 | g3 | b3 | g3"
    top_b = "e4 | c4 | a3 | b3 | c4 | c4 | b3 | b3"
    top_c = "f4 | e4 | d4 | c4 | f4 | e4 | d4 | c4"

    # 0-3: the valley
    s.beat("frame_drum", "o..oo.", 0, 12, level=0.18)
    p(
        "horn",
        legato("pp < c4:3 | p > a3:2.6") + " r:.4 | " + legato("pp < g3:3 | p > b3:2.6") + " r:.4",
        0,
        level=0.34,
    )

    # 4-19: the kitchen
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    hold("cellos", 12, low_b)
    s.beat("claves", "..o...", 12, 8, level=0.1)

    # 20-27: the mother at the door
    feet("guitar", 20, 28, 0.44)
    off("guitar", 20, 28, 0.38)
    hold("violas", 20, mid_c)
    hold("cellos", 20, low_c)
    p("oboe", "r:3 | r:2 p (e5:.5 > c5:.4) r:.1", 20, level=0.24)
    p("oboe", "r:3 | r:2 p (e5:.5 > c5:.4) r:.1", 24, level=0.24)
    feet("basses_pizz", 20, 28, 0.36)

    # 28-43: the fire
    feet("piano", 28, 44, 0.42)
    off("piano", 28, 44, 0.32)
    feet("basses_pizz", 28, 44, 0.4)
    for inst, x, y in (("violas", mid_a, mid_b), ("cellos", low_a, low_b)):
        hold(inst, 28, x)
        hold(inst, 36, y)
    hold("violins", 36, top_b)
    s.beat("frame_drum", "o..oo.", 28, 16, level=0.16)

    # 44-51: round the table
    feet("piano", 44, 51, 0.48, "mp")
    off("piano", 44, 51, 0.38, "mp")
    off("guitar", 44, 51, 0.34, "mp")
    feet("basses_pizz", 44, 51, 0.46, "mp")
    hold("violins", 44, top_c, "pp", "mp")
    hold("violas", 44, mid_c, "pp", "mp")
    hold("cellos", 44, low_c, "pp", "mp")
    hold("horn", 44, "b3 | c4 | b3 | c4 | b3 | c4 | b3 | c4", "pp", "p")
    p("piano", "mp [c3 g3 c4 e4]!:2.5 r:.5", 51, level=0.46)
    s.beat("frame_drum", "x..oo.", 44, 7, level=0.19)
    s.beat("claves", "..o..o", 44, 7, level=0.1)

    # 52-55: he has come
    p(
        "guitar",
        "p [f2 c3 f3 a3]!:3 | [c3 g3 c4 e4]!:3 | > [g2 d3 f3 b3]!:2.5 r:.5 | pp [c3 g3 c4 e4]!:3",
        52,
        level=0.42,
    )
    p("oboe", "r:3 | r:1 p (g4:.5 c5 > e5:.8) r:.2 | r:3 | r:3", 52, level=0.22)
    s.beat("frame_drum", "o..oo.", 52, 2, level=0.12)
    s.beat("claves", "o.....", 55, 1, level=0.1)

    s.trim |= {"guitar": -11, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.92), (19, 0.92), (20, 0.9), (27, 0.9), (28, 0.84), (35, 0.82), (36, 0.76), (43, 0.74), (44, 0.62), (51, 0.62), (52, 1.05), (55, 1.05)])  # fmt: skip
