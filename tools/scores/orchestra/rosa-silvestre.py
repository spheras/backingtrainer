"""Heidenröslein: a boy finds a rose on the heath and is going to pick it; the rose says that it will prick him, and both are right. The first verse is the morning and the boy; in
the second it is the rose who answers, and then nothing can be done any more.

Who plays, and why. Piano: the song, as it was sung in the houses of Goethe's Germany. Clarinet: the boy, who stops. Violas and cellos: the heath, wide and low. Harp: the dew.
Violins, in the second verse: the rose. Horn: the forest at the end of the field. Double basses, plucked: it is already too late."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21.5
ROUND = (33, 4)
WHY = "It is a song with the same tune for every verse. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": "d3:.5 a3 d4 f#4 d4 a3",
    "A7": "a2:.5 e3 g3 c#4 g3 e3",
    "G": "g2:.5 d3 g3 b3 g3 d3",
    "GD": "g2:.5 d3 b3 d3 a3 f#4",
    "A7D": "a2:.5 g3 c#4 d3 a3 d4",
    "EmA7": "e3:.5 g3 b3 a2 e3 c#4",
    "DA7": "d3:.5 f#3 a3 a2 g3 c#4",
    "DG": "d3:.5 f#3 a3 g2 d3 b3",
}
ONE = "D A7 D GD A7D A7D D EmA7".split()
TWO = "D DA7 DG A7D GD A7D".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: the heath, in the morning
    p("piano", "p " + bars(V[c] for c in ("D", "G", "D")) + " | > [a2 e3 g3 c#4]!:2.5 r:.5", 0, level=0.48)
    p("clarinet", "r:3 | r:1.5 p < (d4:.5 g4 b4 | > a4:2.5) r:.5", 0, level=0.34)

    # 4-17: the boy
    p("piano", "p " + bars(V[c] for c in ONE + TWO), 4, level=0.46)
    p("cellos", legato("ppp < d3:3 | e3 | pp f#3 | > g3:1.5 f#3:1.1 r:.4 | ppp < e3:1.5 f#3 | e3 f#3 | pp d3:3 | > e3:2.5 r:.5 | ppp < d3:3 | f#3:1.5 g3 | pp f#3 g3 | > g3 f#3 | ppp g3 > a3 | g3 f#3:1.1 r:.4"), 4)  # fmt: skip
    p("violas", legato("ppp < a3:3 | c#4:1.5 a3 | pp a3 b3 | > g3 a3 | ppp < a3:3 | > g3:1.5 f#3:1.1 r:.4"), 12)  # fmt: skip

    # 18-25: the rose
    p("piano", "p " + bars(V[c] for c in ONE), 18, level=0.44)
    p("harp", "r:1.5 p a4:.5 d5 f#5 | r:3 | r:1.5 a4:.5 d5 f#5 | r:3 | r:1.5 f#4:.5 a4 d5 | r:3 | r:1.5 a4:.5 d5 f#5 | r:3", 18, level=0.32)  # fmt: skip
    p("violins", legato("ppp < d4:3 | c#4 | pp d4 | > g4:1.5 f#4:1.1 r:.4 | ppp < c#4:1.5 d4 | c#4 > a3:1.1 r:.4 | ppp < a3:3 | pp > b3:1.5 c#4:1.1 r:.4"), 18)  # fmt: skip
    p("violas", legato("ppp < a3:3 | g3 | pp a3 | > b3:1.5 a3:1.1 r:.4 | ppp < g3:1.5 a3 | a3 > f#3:1.1 r:.4 | ppp < f#3:3 | pp > g3:2.6 r:.4"), 18)  # fmt: skip
    p("cellos", legato("ppp < d3:3 | e3 | pp f#3 | > d3:2.6 r:.4 | ppp < e3:1.5 f#3 | e3 > d3:1.1 r:.4 | ppp < d3:3 | pp > e3:1.5 a2:1.1 r:.4"), 18)  # fmt: skip
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "d2 a2 d2 g2 a2 a2 d2 e2".split()), 18, level=0.36)

    # 26-32: it is already too late
    p(
        "piano",
        "mp " + bars(V[c] for c in TWO[:-1]) + " | > a2:.5 g3 c#4 d3 a3 d4 | [d3 f#3 a3 d4]!:2.5 r:.5",
        26,
        level=0.5,
    )
    p(
        "violins",
        legato("p < d4:3 | d4:1.5 g4 | mp f#4 g4 | > e4 f#4 | p g4 > f#4 | c#4 d4~ | d4:2.5 r:.5"),
        26,
    )
    p(
        "violas",
        legato("p < a3:3 | a3:1.5 c#4 | mp d4:3 | > c#4:1.5 d4 | p d4:3 | > g3:1.5 f#3~ | f#3:2.5 r:.5"),
        26,
    )
    p("cellos", legato("p < f#3:3 | d3:1.5 e3 | mp d3 g3 | > a3 f#3 | p b3 > a3 | e3 d3~ | d3:2.5 r:.5"), 26)
    p("horn", legato("pp < d4:3~ | d4:1.5 a3 | p a3 b3 | > a3:3 | pp b3:1.5 > d4 | a3:3~ | a3:2.5 r:.5"), 26)
    p("basses_pizz", "mp d2:1 r:2 | d2:1 r:.5 a2:1 r:.5 | d2:1 r:.5 g2:1 r:.5 | a2:1 r:.5 d2:1 r:.5 | g2:1 r:.5 d2:1 r:.5 | a2:1 r:.5 d2:1 r:.5 | r:3", 26, level=0.38)  # fmt: skip

    # 33-36: the heath, and nobody
    p(
        "piano",
        "p " + bars([V["G"], V["D"]]) + " | > [a2 e3 g3 c#4]!:3 | pp [d3 a3 d4 f#4]!:3",
        33,
        level=0.44,
    )
    p(
        "clarinet",
        "r:1.5 p < (d4:.5 g4 b4 | > a4:2.5) r:.5 | r:1.5 pp < (g4:.5 e4 > c#4 | d4:2.5) r:.5",
        33,
        level=0.34,
    )
    p("cellos", legato("ppp < b2:3 | a2 | > e3 | d3:2.6 r:.4"), 33)

    s.trim |= {
        "clarinet": -4,
        "harp": -6,
        "violins": -5,
        "violas": -1,
        "cellos": 1,
        "horn": -3,
        "basses_pizz": -4,
    }
    s.dynamics(
        [(0, 1), (4, 0.95), (17, 0.9), (18, 0.72), (25, 0.7), (26, 0.55), (32, 0.55), (33, 1), (36, 1)]
    )
