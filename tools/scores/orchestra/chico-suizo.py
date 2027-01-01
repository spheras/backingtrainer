"""The Swiss Boy: he is up in the meadow with the cows, and down in the valley they are dancing. He does not go down: he dances up there, and the valley comes to him by itself, with its echo.

Who plays, and why. Horns: the long horn of the shepherds, that is heard from one mountain to the next. Sleigh bells: the cows. Plucked strings: the boy’s boots on the grass. Harp: the stream.
Clarinet: the echo, which always answers the last thing. Piano, violins, violas and cellos: the dance in the valley. Glockenspiel: the clock on the church."""

from bt.band import legato
from bt.patterns import patterns

HALL = 2
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a polka, and the cows do not go home until the evening. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "c3 | e3 | g2 | c3 | c3 | e3 | g2 | c3"
    low_b = "g2 | c3 | g2 | c3 | c3 | e3 | g2 | c3"
    mid_a = "c4 | c4 | b3 | c4 | c4 | c4 | b3 | c4"
    mid_b = "b3 | c4 | b3 | c4 | c4 | c4 | b3 | c4"
    top_a = "e4 | e4 | d4 | e4 | e4 | e4 | d4 | e4"
    top_b = "d4 | e4 | d4 | e4 | e4 | e4 | d4 | e4"

    # 0-3: from one mountain to the next
    p(
        "horn",
        legato("pp < c4:2 g3:2 | p a3:2 > c4:1.6 r:.4 | pp < c4:2 e4:2 | p > d4:3") + " r:1",
        0,
        level=0.36,
    )
    s.beat("sleigh_bells", "o.......", 1, 3, level=0.1)

    # 4-19: boots on the grass
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    off("harp", 12, 20, 0.34)
    s.beat("sleigh_bells", "o...o...", 12, 7, level=0.09)

    # 20-35: the echo
    feet("harp", 20, 36, 0.42)
    off("harp", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.38)
    hold("violas", 20, mid_b)
    hold("cellos", 28, low_b)
    hold("violas", 28, mid_b)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:1 p (g4:.5 e4 > c4:.9) r:1.1", 20, level=0.28)

    # 36-51: the valley
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("triangle", "..o...o.", 36, 15, level=0.12)

    # 52-67: the boy and the valley
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 52, "g3 | g3 | g3 | g3 | c4 | c4 | b3 | c4", "pp", "p")
    hold("horn", 60, "g3 | g3 | g3 | g3 | c4 | c4 | b3 | c4", "pp", "p")
    p("piano", "mp [c3 g3 c4 e4]!:3 r:1", 67, level=0.46)
    s.beat("triangle", "..o...o.", 52, 15, level=0.13)
    s.beat("snare_tap", "x.ooo.o.", 52, 15, level=0.13)

    # 68-71: the clock, and the cows
    p(
        "horn",
        legato("pp < c4:2 a3:2 | p g3:2 > e4:1.6 r:.4 | pp > d4:3 r:1 | ppp < c4:2 > c4:1.6") + " r:.4",
        68,
        level=0.32,
    )
    p("harp", "r:4 | r:4 | p > [g2 d3 f3 b3]!:3 r:1 | pp [c3 g3 c4 e4]!:3.6 r:.4", 68, level=0.42)
    p("glockenspiel", "r:4 | r:4 | r:4 | p g6:1 e6 c6:1.6 r:.4", 68, level=0.14)
    s.beat("sleigh_bells", "o...o...", 68, 2, level=0.08)

    s.trim |= {"harp": -4, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.15), (11, 1.1), (12, 0.92), (19, 0.92), (20, 0.95), (35, 0.88), (36, 0.84), (51, 0.76), (52, 0.64), (67, 0.64), (68, 1), (71, 1)])  # fmt: skip
