"""O Christmas Tree: the song does not say a word about lights or presents: only that it is green in summer and also in winter, when it snows. First at home, then from the tower of the town, then everywhere.

Who plays, and why. Piano and cellos: the room where the tree is. Horns, trombones and tuba: the players on the tower, who in many German towns blow carols from up there. Harp: the snow, that goes on falling.
Violins, violas and double basses: the wood it was brought from. Glockenspiel, a few notes: a light, one only."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -21
ROUND = (41, 4)
WHY = "It is a carol of several verses. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_p = "g2 | g2 | d3 | d3:1 g2:2"
    low_r = "b2:1 c3:2 | a2 | d3 | g2"
    mid_p = "b3 | b3 | a3 | f#3:1 g3:2"
    mid_r = "b3:1 c4:2 | c4 | c4 | d4"
    top_p = "d4 | d4 | c4 | c4:1 b3:2"
    top_r = "d4:1 e4:2 | f#4 | f#4 | g4"

    # 0-3: the snow
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2.5 r:.5",
        0,
        level=0.44,
    )
    p("glockenspiel", "r:3 | r:3 | r:1 p g5:.5 b5 d6:1 | r:3", 0, level=0.13)

    # 4-15: at home
    feet("piano", 4, 16, 0.42)
    off("piano", 4, 16, 0.3)
    hold("cellos", 4, low_p)
    hold("cellos", 8, low_r)
    hold("cellos", 12, low_p)

    # 16-27: from the tower
    for a, r in ((16, 0), (20, 1), (24, 0)):
        hold("trombone", a, "b3:1 c4:2 | c4 | a3 | b3" if r else "g3 | g3 | a3 | a3:1 g3:2", "ppp", "p", 0.38)
        hold("horn", a, "d4:1 e4:2 | d4 | c4 | d4" if r else "b3 | b3 | c4 | c4:1 b3:2", "ppp", "p", 0.42)
        hold("tuba", a, "g2:1 c3:2 | a2 | d3 | g2" if r else "g2 | g2 | d3 | d3:1 g2:2", "ppp", "p", 0.34)
    wave("harp", 20, 28, 0.32)

    # 28-40: the wood
    wave("harp", 28, 39, 0.4, "mp")
    for a, x in ((28, (top_p, mid_p, low_p)), (32, (top_r, mid_r, low_r)), (36, (top_p, mid_p, low_p))):
        for inst, notes in zip(("violins", "violas", "cellos"), x, strict=True):
            hold(inst, a, notes, "pp", "mp")
    feet("basses_pizz", 28, 39, 0.42, "mp")
    hold("horn", 32, "b3:1 c4:2 | c4 | c4 | b3", "pp", "p")
    hold("horn", 36, "b3 | b3 | a3 | a3:1 b3:2", "pp", "p")
    p("harp", "mp [d3 a3 c4 f#4]!:1 [g2 d3 g3 b3]!:2 | r:3", 39, level=0.42)

    # 41-44: a light
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2.5 r:.5 | pp [g2 d3 g3 b3 d4]!:3",
        41,
        level=0.42,
    )
    p("glockenspiel", "r:3 | r:3 | r:3 | p g5:.5 b5 d6:1.6 r:.4", 41, level=0.13)
    hold("cellos", 41, "c3 | b2 | a2 | g2")

    s.trim |= {"harp": -4, "glockenspiel": -8, "violins": -3, "violas": 0, "cellos": 2, "horn": -3, "trombone": -3, "tuba": -4, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.8), (15, 0.78), (16, 1.6), (19, 1.6), (20, 1.1), (27, 1.15), (28, 0.68), (40, 0.66), (41, 1), (44, 1)])  # fmt: skip
