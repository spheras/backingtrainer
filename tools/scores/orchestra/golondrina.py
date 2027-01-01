"""Swallowtail Jig: a swallow never goes in a straight line, and neither does this tune, which always comes back to the same note as if the nest were there. Early in the morning, in the porch of a barn.

Who plays, and why. Harp: the light between the boards. Plucked strings: the swallows on the wire. Oboe: one of them, that says something and goes. Frame drum: somebody is at work inside.
Piano, violins, violas and cellos: all of them in the air at once. Horn: the hill behind. Bassoon: an ox."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a jig, and comes back to its first note by itself. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "e3 | e3 | d3 | d3 | e3 | b2 | d3 | e3"
    low_b = "b2 e3 | e3 | b2 e3 | e3 d3 | b2 e3 | e3 | d3 | e3"
    mid_a = "b3 | b3 | a3 | d4 | b3 | b3 | d4 | b3"
    mid_b = "d4 b3 | b3 | d4 b3 | b3 a3 | d4 b3 | b3 | a3 | b3"
    top_a = "e4 | e4 | d4 | f#4 | e4 | e4 | f#4 | e4"
    top_b = "f#4 g4 | g4 | f#4 g4 | g4 f#4 | f#4 g4 | g4 | f#4 | e4"

    # 0-3: light between the boards
    p(
        "harp",
        "p e3:.5 g3 b3 e4 b3 g3 | a2 e3 a3 c4 a3 e3 | e3 g3 b3 e4 b3 g3 | > [b2 f#3 a3 d#4]!:1.5 r",
        0,
        level=0.44,
    )

    # 4-19: on the wire
    feet("harp", 4, 20, 0.44)
    off("harp", 4, 20, 0.38)
    feet("cellos_pizz", 12, 20, 0.4)
    off("violas_pizz", 12, 20, 0.34)
    s.beat("frame_drum", "o..o.o", 12, 7, level=0.16)

    # 20-35: one of them says something
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.4)
    p("oboe", "r:3 | r:3 | r:3 | r:1.5 p (a4:.5 f#4 > d4:.4) r:.1", 20, level=0.28)
    hold("bassoon", 28, low_b, level=0.34)
    s.beat("frame_drum", "o..o.o", 20, 15, level=0.18)

    # 36-51: the ox
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.4)
    hold("bassoon", 36, low_a, level=0.34)
    hold("violas", 36, mid_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("tambourine", "..o..o", 36, 15, level=0.12)

    # 52-67: all in the air
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "b3 | b3 | b3 | b3 a3 | b3 | b3 | a3 | b3", "pp", "p")
    p("piano", "mp [e3 g3 b3 e4]!:2.5 r:.5", 67, level=0.46)
    s.beat("frame_drum", "x..o.o", 52, 15, level=0.2)
    s.beat("tambourine", "..o..o", 52, 15, level=0.13)

    # 68-71: the nest
    p(
        "harp",
        "p a2:.5 e3 a3 c4 a3 e3 | e3 g3 b3 e4 b3 g3 | > [b2 f#3 a3 d#4]!:1.5 r | pp [e3 g3 b3 e4]!:2.6 r:.4",
        68,
        level=0.42,
    )
    p("oboe", "r:3 | r:1.5 p (b4:.5 g4 > e4:.4) r:.1 | r:3 | r:3", 68, level=0.26)
    s.beat("frame_drum", "o..o..", 68, 2, level=0.13)

    s.trim |= {"harp": -4, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 0.88), (19, 0.88), (20, 1.1), (35, 1.05), (36, 0.84), (51, 0.76), (52, 0.64), (67, 0.64), (68, 1.1), (71, 1.1)])  # fmt: skip
