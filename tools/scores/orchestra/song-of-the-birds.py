"""Song of the Birds: the eagle comes first, and the sparrow, and the linnet, and each one says to the child what a bird of his kind would say. A cellist who could not go back to his country played it at the end of every concert, and said that in his country the birds sing: peace, peace, peace.

Who plays, and why. Cellos: him; he never takes the tune away from the flute, he goes below it and answers while it holds its long notes. Harp: the branches. Oboe and glockenspiel: two birds, and no more, very far away.
Violas and violins: the air of the morning. Double basses, plucked: the earth one cannot go back to. Horn: the mountain that is seen from the other side of the border."""

from bt.band import legato
from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -20.5
ROUND = (29, 1)
WHY = "It is a carol in which one bird after another sings. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "G7": ("g2", "d3", "[g3 b3 f4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    # 0-1: before dawn
    p("harp", "p a2:.5 e3 a3 c4 e4 c4 a3 e3 | > [e3 b3 d4 g#4]!:2.5 r:1.5", 0, level=0.44)

    # 2-9: branches, and he
    wave("harp", 2, 10, 0.42)
    p(
        "cellos",
        legato(
            "pp < a2:4 | > c3:1 < e3 a3 > b3 | c4:2 a3 | pp < g#3:2 > f3 | pp < e3:3 > d3:.8 r:.2 | pp < b2:2 > c3 | pp < e3:2 b3:1 > d4 | c4 b3 g#3 > e3:.7 r:.3"
        ),
        2,
    )
    p("glockenspiel", "r:4 | r:2 p e6:.25 g6 e6:.5 r:1 | r:4", 8, level=0.08)

    # 10-19: the air of the morning
    wave("harp", 10, 20, 0.38)
    hold("violas", 10, "g3 | g3 | f3 | a3 | f3 | g3 | g#3 | a3 | a3 | a3")
    hold("violins", 10, "c#4 | c#4 | d4 | d4 | b3 | c4 | d4 | c4 | c4 | c4")
    p(
        "cellos",
        legato(
            "pp < a2:3 > c#3:1 | pp < e3:2 > g3 | pp < f3:1 a3 d4 > c4 | a3:2 > f3:1.7 r:.3 | pp < g2:3 > b2:1 | pp < c3:3 > e3:1 | pp < e3:3 > d3:1 | c3:2 > a2:1.7 r:.3 | pp < a2:1 c3 e3 > a3 | c4:2 > a3:1.6 r:.4"
        ),
        10,
    )
    feet("basses_pizz", 10, 20, 0.34)
    p("oboe", "r:4 | r:2 p (e5:.25 f5 e5 > c5:.6) r:.65", 18, level=0.18)

    # 20-28: seen from the other side
    wave("harp", 20, 28, 0.38)
    hold("violas", 20, "g3 | g3 | f3 | a3 | f3 | g3 | g#3 | g#3 | a3", "pp", "p")
    hold("violins", 20, "c#4 | c#4 | d4 | d4 | b3 | c4 | d4 | d4 | c4", "pp", "p")
    hold("horn", 24, "b3 | g3 | g#3 | b3 | a3", "ppp", "pp", 0.34)
    p(
        "cellos",
        legato(
            "pp < a2:3 > c#3:1 | pp < e3:2 > g3 | pp < f3:1 a3 d4 > c4 | a3:2 > f3:1.7 r:.3 | pp < g2:3 > b2:1 | pp < c3:3 > e3:1 | pp < e3:3 > d3:1 | b2:2 > e2:1.7 r:.3 | pp a2:3.5 r:.5"
        ),
        20,
    )
    feet("basses_pizz", 20, 28, 0.38)
    p("harp", "p [a2 e3 a3 c4]!:3.5 r:.5", 28, level=0.4)

    # 29-32: peace
    p(
        "harp",
        "p d3:.5 a3 d4 f4 a4 f4 d4 a3 | a2 e3 a3 c4 e4 c4 a3 e3 | > [e3 b3 d4 g#4]!:3 r:1 | pp [a2 e3 a3 c4]!:3.5 r:.5",
        29,
        level=0.42,
    )
    p(
        "cellos",
        legato("pp < d3:1 f3 a3 > d4 | c4:2 > a3:1.6 r:.4 | pp < b2:2 > g#2:1.6 r:.4 | pp > a2:3.5 r:.5"),
        29,
    )
    p("glockenspiel", "r:4 | r:2 p e6:.25 g6 e6:.5 r:1 | r:4 | r:4", 29, level=0.08)

    s.trim |= {"harp": -4, "oboe": -7, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 3, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (2, 1), (9, 1), (10, 0.9), (19, 0.88), (20, 0.62), (23, 0.64), (24, 0.76), (28, 0.78), (29, 1), (32, 1)])  # fmt: skip
