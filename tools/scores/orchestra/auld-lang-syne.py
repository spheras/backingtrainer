"""Auld Lang Syne: a few minutes before twelve. Somebody begins it at the piano, without much noise, and thinks of those who are not there; then everybody joins hands in a ring; and
when the bells ring the year has changed and nobody has let go.

Who plays, and why. Piano: who begins. Clarinet and violas: those who are not there. Violins and cellos: the ring, hand in hand. Horns: the old friend who always comes late.
Glockenspiel: glasses. Bells, at the end: twelve o'clock. Double basses, plucked: the steps of the ring. Timpani, very soft: the hour that is coming."""

from bt.band import legato

HALL = 2.1
LOUDNESS = -21.0
ROUND = (36, 4)
WHY = "It is a song to sing in a ring, and there is always another verse. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": "g2:.5 d3 g3 b3",
    "D7": "d3:.5 a3 c4 f#4",
    "C": "c3:.5 g3 c4 e4",
    "CD": "c3:.5 e4 d3 f#4",
}
ONE = "G D7 G C G D7 CD G G D7 G C G D7 CD G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: a few minutes before twelve
    p("piano", "p " + bars(V[c] for c in ("G", "C", "G")) + " | > [d3 a3 c4 f#4]!:1.5 r:.5", 0, level=0.46)
    p("glockenspiel", "r:2 | r:2 | r:1 p d6:.5 b5 | r:2", 0, level=0.18)

    # 4-11: who begins
    p("piano", "p " + bars(V[c] for c in ONE[:8]), 4, level=0.46)
    p("cellos", legato("r:2 | r:2 | r:2 | r:2 | ppp < g3:2 | pp f#3 | > e3:1 d3 | g3:1.6 r:.4"), 4)

    # 12-19: those who are not there
    p("piano", "p " + bars(V[c] for c in ONE[8:]), 12, level=0.44)
    p("clarinet", legato("ppp < g4:1 d4 | pp > f#4:2 | d4:1.6 r:.4 | ppp < c4:1 > e4:.6 r:.4 | ppp < g4:1 d4 | pp > f#4:2 | c4:1 a3 | b3:1.6 r:.4"), 12, level=0.32)  # fmt: skip
    p(
        "violas",
        legato("ppp < b3:2 | pp c4 | > b3 | c4:1.6 r:.4 | ppp < b3:2 | pp c4 | > g3:1 f#3 | g3:1.6 r:.4"),
        12,
    )
    p(
        "cellos",
        legato("ppp < g3:2 | pp a3 | > g3~ | g3:1.6 r:.4 | ppp < g3:2 | pp d3 | > e3:1 d3 | d3:1.6 r:.4"),
        12,
    )

    # 20-27: hand in hand
    p("piano", "mp " + bars(V[c] for c in ONE[:8]), 20, level=0.46)
    p("violins", legato("pp < b3:1 d4 | p f#4:2 | d4:1 g4 | > e4:1.6 r:.4 | pp < g4:1 d4 | p f#4:2 | > e4:1 f#4 | d4:1.6 r:.4"), 20)  # fmt: skip
    p("violas", legato("pp < g3:1 b3 | p c4:2 | b3:1 d4 | > c4:1.6 r:.4 | pp < d4:1 b3 | p c4:2 | > c4:1 a3 | b3:1.6 r:.4"), 20)  # fmt: skip
    p(
        "cellos",
        legato("pp < g3:2 | p d3 | g3 | > g3:1.6 r:.4 | pp < b3:1 g3 | p a3:2 | > e3:1 d3 | g3:1.6 r:.4"),
        20,
    )
    low = "g2:1. d2. | d2:1. a2. | g2:1. d2. | c3:1. g2. | g2:1. d2. | d2:1. a2. | c3:1. d2. | g2:1. r"
    p("basses_pizz", "p " + low, 20, level=0.38)

    # 28-35: the year has changed
    p("piano", "mp " + bars(V[c] for c in ONE[8:-1]) + " | [g2 d3 g3 b3]!:1.5 r:.5", 28, level=0.5)
    p("violins", legato("p < g4:1 b4 | mp a4:2 | g4:1 b4 | > c5:1.6 r:.4 | p < b4:1 g4 | mp > f#4:2 | e4:1 f#4 | d4:1.6 r:.4"), 28)  # fmt: skip
    p(
        "violas",
        legato("p < d4:2~ | mp d4 | d4 | > e4:1.6 r:.4 | p < d4:2 | mp > c4~ | c4:1 a3 | b3:1.6 r:.4"),
        28,
    )
    p(
        "cellos",
        legato("p < g3:2 | mp f#3 | g3 | > g3:1.6 r:.4 | p < g3:2 | mp > d3 | e3:1 d3 | g2:1.6 r:.4"),
        28,
    )
    p("horn", legato("pp < b3:1 d4 | p c4:2 | b3:1 d4 | > e4:1.6 r:.4 | pp < d4:1 b3 | p > a3:2 | g3:1 a3 | b3:1.6 r:.4"), 28)  # fmt: skip
    p("basses_pizz", "mp " + low, 28, level=0.42)
    p("timpani_roll", "ppp < g2:2 | p > d3:1.6 r:.4", 28, level=0.28)
    p("glockenspiel", "r:2 | r:2 | r:2 | r:1 p g5:.5 c6 | r:2 | r:2 | r:2 | r:1 p d6:.5 g6", 28, level=0.18)

    # 36-39: twelve o'clock
    p(
        "piano",
        "p c3:.5 g3 c4 e4 | g2 d3 g3 b3 | > [d3 a3 c4 f#4]!:2 | pp [g2 d3 g3 b3 d4]!:2",
        36,
        level=0.42,
    )
    p("bells", "p g4:2 | g4:2 | d4:2 | pp g4:2", 36, level=0.16)
    p("cellos", legato("ppp < e3:2 | d3~ | > d3 | g2:1.6 r:.4"), 36)
    p("violas", legato("ppp < g3:2~ | g3 | > f#3 | g3:1.6 r:.4"), 36)

    s.trim |= {"clarinet": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4, "glockenspiel": -8, "bells": -8, "timpani_roll": -6}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.9), (19, 0.9), (20, 0.72), (27, 0.7), (28, 0.56), (35, 0.58), (36, 1), (39, 1)])  # fmt: skip
