"""Softly falls the snow: a lake, a wood, and not a sound. The snow does not accompany: it falls, always at the same speed, and the tune walks through it leaving hardly a mark.

Who plays, and why. Harp: the snow, from beginning to end, without changing. Glockenspiel: one flake or another that shines. Cellos and violas: the lake. Violins: the white. Oboe: a bird that was left behind.
Horn: the wood. Double basses: the ice, under everything."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -21.5
ROUND = (28, 4)
WHY = "It is a carol of several verses, and it goes on snowing. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | g2 | c3 | g2 | d3 | b2 | a2 d3 | g2"
    mid_a = "b3 | g3 | g3 | g3 | f#3 | g3 | a3 | g3"
    top_a = "d4 | b3 | c4 | b3 | c4 | b3 | c4 | b3"

    # 0-27: the snow
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | d3 f#3 a3 c4 a3 f#3",
        0,
        level=0.44,
    )
    wave("harp", 4, 27, 0.42)
    p("harp", "p [g2 d3 g3 b3]!:3", 27, level=0.42)
    p("glockenspiel", "p d6:1.5 r | r:1.5 p e6:1.5 | r:3 | p c6:1.5 r", 0, level=0.12)

    # 12-19: the lake
    hold("cellos", 12, low_a)
    hold("violas", 12, mid_a)
    p(
        "oboe",
        "r:3 | r:1.5 p (d5:.5 b4 > g4:.4) r:.1 | r:3 | r:3 | r:3 | r:1.5 p (d5:.5 b4 > g4:.4) r:.1",
        12,
        level=0.24,
    )

    # 20-27: the white
    hold("violins", 20, top_a, "ppp", "p")
    hold("violas", 20, mid_a, "ppp", "p")
    hold("cellos", 20, low_a, "ppp", "p")
    hold("horn", 20, "b3 | b3 | g3 | g3 | a3 | g3 | a3 | b3", level=0.32)
    feet("basses_pizz", 20, 27, 0.36)
    p("glockenspiel", "r:3 | r:1.5 p d6:1.5 | r:3 | r:1.5 p b5:1.5 | r:3 | r:1.5 p d6:1.5", 20, level=0.1)

    # 28-31: and it goes on
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > d3 f#3 a3 c4 a3 f#3 | pp [g2 d3 g3 b3 d4]!:3",
        28,
        level=0.42,
    )
    p("glockenspiel", "r:1.5 p e6:1.5 | p d6:1.5 r | r:1.5 p c6:1.5 | r:1.5 pp b5:1.5", 28, level=0.11)
    hold("cellos", 28, "c3 | b2 | a2 | g2")

    s.trim |= {"harp": -4, "glockenspiel": -8, "oboe": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.1), (11, 1.1), (12, 0.9), (19, 0.88), (20, 0.76), (27, 0.76), (28, 1), (31, 1)])  # fmt: skip
