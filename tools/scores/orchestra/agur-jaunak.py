"""Agur, jaunak: a greeting for those who have just come in. Somebody gets up and sings it alone; the others stand up, one by one; and when the tune rises to its highest note
everybody is on their feet. Nobody claps: one listens.

Who plays, and why. Harp: who opens the door. Solo violin: the first one to stand up. Violins, violas and cellos: the others, each in their turn. Bassoon and horns: the voices of
the old, that go below. Plucked double basses: the steps on a wooden floor. Bells, three strokes: the tower. Timpani, hardly touched: respect."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -21.5
ROUND = (33, 4)
WHY = "It is a greeting, and there is always somebody else to receive. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play

    # 0-3: the door
    p(
        "harp",
        "p g2:.5 d3 g3 b3 d4 g4 | c3 g3 c4 e4 g4 e4 | g2 d3 g3 b3 d4 b3 | > [d3 a3 c4 f#4]!:2.5 r:.5",
        0,
        level=0.48,
    )
    p("bells", "p g4:3 | r:3", 0, level=0.2)

    # 4-9: one alone
    p("harp", "p [g2 d3 g3 b3]!:3 | [b2 g3 d4]!:3 | [e3 b3 e4]!:2 [c3 g3 e4]!:1 | [g2 d3 g3 d4]!:3 | [d3 a3 c4 f#4]!:3 | [g2 d3 g3 b3]!:3", 4, level=0.44)  # fmt: skip
    p("cellos", legato("ppp < g3:3 | pp g3 | > e3:2 c3:1 | d3:2.6 r:.4 | ppp < f#3:3 | > g3:2.6 r:.4"), 4)

    # 10-15: another gets up
    p(
        "violin",
        legato("ppp < b3:3~ | pp b3 | > b3:2 e4:1 | d4:2.6 r:.4 | ppp < c4:3 | > b3:2.6 r:.4"),
        10,
        level=0.34,
    )
    p("violas", legato("ppp < d4:3~ | pp d4 | > d4:2 c4:1 | b3:2.6 r:.4 | ppp < a3:3 | > g3:2.6 r:.4"), 10)
    p("cellos", legato("ppp < g3:3 | pp b2 | > g3:2 e3:1 | g3:2.6 r:.4 | ppp < d3:3 | > g3:2.6 r:.4"), 10)
    p("harp", "p g2:.5 d3 g3 b3 g3 d3 | b2 d3 g3 b3 d4 b3 | e3 g3 b3 g3 c3 g3 | g2 d3 g3 b3 g3 d3 | d3 a3 c4 f#4 c4 a3 | g2 d3 g3 b3:1.5", 10, level=0.4)  # fmt: skip

    # 16-23: and the old
    p("bassoon", legato("pp < g2:2 c3:1 | p d3:3~ | d3 | > g2:2.6 r:.4 | pp < g3:3 | p f#3 | > d3 | g2:2.6 r:.4"), 16, level=0.4)  # fmt: skip
    p(
        "horn",
        legato("ppp < d4:2 e4:1 | pp d4:3 | c4 | > b3:2.6 r:.4 | ppp < d4:3~ | pp d4 | > c4 | b3:2.6 r:.4"),
        16,
    )
    p(
        "violas",
        legato("ppp < g3:3 | pp f#3 | f#3 | > g3:2.6 r:.4 | ppp < b3:3 | pp a3 | > f#3 | g3:2.6 r:.4"),
        16,
    )
    p(
        "cellos",
        legato("ppp < b2:2 g2:1 | pp a2:3 | a2 | > d3:2.6 r:.4 | ppp < g3:3 | pp d3 | > a2 | d3:2.6 r:.4"),
        16,
    )
    p("violins", legato("ppp < g4:3 | pp f#4 | > d4~ | d4:2.6 r:.4"), 20)
    p(
        "basses_pizz",
        "p g2:1 r:2 | d2:1 r:2 | d2:1 r:2 | g2:1 r:2 | g2:1 r:2 | d2:1 r:2 | d2:1 r:2 | g2:1 r:2",
        16,
        level=0.38,
    )

    # 24-32: everybody is on their feet
    p("violins", legato("p < d4:2 g4:1 | mp b4:3 | > g4 | g4:2 e4:1 | p d4:2.6 r:.4 | pp < f#4:3 | > d4:2.6 r:.4 | pp e4:3 | > d4:2.6 r:.4"), 24)  # fmt: skip
    p("violas", legato("p < b3:3 | mp d4 | > c4:1 b3:2 | d4:2 c4:1 | p b3:2.6 r:.4 | pp < c4:3 | > b3:2.6 r:.4 | pp c4:3 | > b3:2.6 r:.4"), 24)  # fmt: skip
    p("cellos", legato("p < g3:3~ | mp g3 | > e3:1 d3:2 | e3:2 c3:1 | p g3:2.6 r:.4 | pp < d3:3 | > g3:2.6 r:.4 | pp c3:3 | > g2:2.6 r:.4"), 24)  # fmt: skip
    p("horn", legato("pp < g3:3 | p g3:1 d4:2 | > g3:1 d4:2 | b3:2 g3:1 | pp d4:2.6 r:.4 | ppp < a3:3 | > g3:2.6 r:.4 | ppp g3:3~ | > g3:2.6 r:.4"), 24)  # fmt: skip
    p("bassoon", legato("pp < g2:3~ | p g2 | > c3:1 g2:2 | e3:2 c3:1 | pp g2:2.6 r:.4 | pp < d3:3 | > g2:2.6 r:.4 | pp c3:3 | > g2:2.6 r:.4"), 24, level=0.4)  # fmt: skip
    p("harp", "mp [g2 d3 g3 b3]!:3 | [g2 d3 g3 b3 d4 g4]!:3 | [c3 g3 c4 e4]!:1 [g2 d3 g3 b3]!:2 | [e3 b3 e4]!:2 [c3 g3 e4]!:1 | p [g2 d3 g3 d4]!:3 | [d3 a3 c4 f#4]!:3 | [g2 d3 g3 b3]!:3 | [c3 g3 c4 e4]!:3 | > [g2 d3 g3 b3]!:3", 24, level=0.44)  # fmt: skip
    p("basses_pizz", "mp g2:1 r:2 | g2:1 r:2 | c3:1 g2 r | e2:1 r c3 | p g2:1 r:2 | d2:1 r:2 | g2:1 r:2 | c3:1 r:2 | g2:1 r:2", 24, level=0.38)  # fmt: skip
    p("timpani_roll", "ppp < g2:3 | p > g2:2.5 r:.5", 24, level=0.3)

    # 33-36: the tower
    p(
        "harp",
        "p c3:.5 g3 c4 e4 g4 e4 | g2 d3 g3 b3 d4 b3 | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        33,
        level=0.42,
    )
    p("bells", "p g4:3 | r:3 | r:3 | pp g4:3", 33, level=0.18)
    p("cellos", legato("ppp < e3:3 | d3 | > d3 | g2:2.6 r:.4"), 33)
    p("violas", legato("ppp < g3:3 | b3 | > f#3 | g3:2.6 r:.4"), 33)

    s.trim |= {"harp": -3, "violin": -5, "violins": -4, "violas": -1, "cellos": 1, "horn": -3, "bassoon": -5, "basses_pizz": -4, "bells": -8, "timpani_roll": -6}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (9, 1), (10, 0.9), (15, 0.9), (16, 0.88), (23, 0.84), (24, 0.52), (29, 0.56), (32, 0.6), (33, 1), (36, 1)])  # fmt: skip
