"""O du fröhliche: born in Sicily as a hymn of sailors, it ended up as the last carol of the German churches, when everybody gets up to sing and the candles are lit one from another. First the boat, then the church.

Who plays, and why. Guitar: the boat in Sicily. Cellos and violas: the sea, calm. Oboe: a light on the coast. Then trombones and horns: the church choir. Violins: the candles. Piano: the floor of the church, with all those feet.
Timpani, very soft, and bells: the end of the service."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -20.5
ROUND = (34, 2)
WHY = "It is a carol of three verses, and nobody wants to go out into the cold. The four bars after the last note are for the last time only."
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

    deep = "d3 g2 | d3 | d3 g2 | d3 | d3 | g2 a2 | a2 e3 | a2 | a2 | a2 | d3 | d3 | d3 a2 g2 d3 | g2:2 d3:1 g2:1 | a2 | d3"
    mid = "a3 b3 | a3 | a3 b3 | a3 | a3 | b3 c#4 | c#4 b3 | a3 | g3 | g3 | a3 | a3 | a3 a3 b3 a3 | b3:2 a3:1 b3:1 | a3 g3 | f#3"
    top = "d4 | d4 | d4 | d4 | f#4 | g4 e4 | e4 d4 | c#4 | c#4 | c#4 | d4 | f#4 | f#4 e4 d4 f#4 | d4 | d4 c#4 | a3"

    # 0-1: the boat
    p("guitar", "p d3:.5 a3 d4 f#4 d3 a3 d4 f#4 | > [a2 e3 g3 c#4]!:3 r:1", 0, level=0.44)

    # 2-17: a light on the coast
    wave("guitar", 2, 17, 0.42)
    p("guitar", "p [d3 a3 d4 f#4]!:3 r:1", 17, level=0.42)
    hold("cellos", 6, deep.split(" | ", 4)[4])
    hold("violas", 10, mid.split(" | ", 8)[8])
    p("oboe", "r:2 p (a4:.5 c#5 > e5:.7) r:.3", 9, level=0.24)
    feet("basses_pizz", 10, 18, 0.34)

    # 18-33: the candles, one from another
    feet("piano", 18, 33, 0.46, "mp")
    off("piano", 18, 33, 0.34, "mp")
    feet("basses_pizz", 18, 33, 0.44, "mp")
    hold("cellos", 18, deep, "pp", "mp")
    hold("violas", 18, mid, "pp", "mp")
    hold("violins", 22, top.split(" | ", 4)[4], "pp", "mp")
    hold("horn", 18, "a3 b3 | a3 | a3 b3 | a3 | a3 | b3 a3 | a3 b3 | a3", "ppp", "p")
    hold("trombone", 26, "a2 | a2 | d3 | d3 | d3 a2 g2 d3 | g2:2 d3:1 g2:1 | a2 | d3", "ppp", "p", 0.34)
    hold("horn", 26, "a3 | a3 | a3 | a3 | a3 a3 b3 a3 | b3:2 a3:1 b3:1 | a3 | a3", "ppp", "p")
    p("timpani", "p d3:1 r:3 | r:4 | d3:1 r a2 r | g2:1 r:3 | a2:1 r:3 | d3:1 r:3", 28, level=0.22)
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 33, level=0.44)
    p("bells", "p d5:4", 18, level=0.12)

    # 34-37: out into the snow
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 g2 d3 g3 b3 | d3 a3 d4 f#4 d3 a3 d4 f#4 | > [a2 e3 g3 c#4]!:3 r:1 | pp [d3 a3 d4 f#4]!:3.6 r:.4",
        34,
        level=0.42,
    )
    p("bells", "r:4 | r:4 | r:4 | pp d5:4", 34, level=0.11)
    hold("cellos", 34, "b2 | a2 | a2 | d3")

    s.trim |= {"guitar": -10, "oboe": -7, "bells": -8, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "trombone": -3, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.05), (9, 1), (10, 0.9), (17, 0.88), (18, 0.72), (25, 0.68), (26, 0.62), (33, 0.62), (34, 1), (37, 1)])  # fmt: skip
