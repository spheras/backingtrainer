"""Guter Mond, du gehst so stille: somebody who cannot sleep tells the moon what they would tell nobody else. The moon does not answer; it goes by, slowly, from one side of the
window to the other, and that is enough.

Who plays, and why. Piano, high and sparse: the moon. Cellos: who is awake. Clarinet, low: the street. Violins and violas, at the second time: the clouds, that cover it and leave
it again. Horn: a clock in another quarter. Harp: the light on the floor. Double basses, plucked: steps that go and come in the room."""

from bt.band import legato

HALL = 2.2
LOUDNESS = -22.0
ROUND = (34, 2)
WHY = "It is a song with several verses, and the night is long. The four bars after the last note are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play
    bars = " | ".join
    F, C, B = "f2:.5 c3 a3 c4 f3 c4 a3 c4", "c3:.5 g3 bb3 e4 g3 e4 bb3 g3", "bb2:.5 f3 bb3 d4 f3 d4 bb3 f3"
    FC = "f2:.5 c3 a3 c4 c3 g3 bb3 e4"
    line = [F, C, FC, F] * 2 + [C, F, B, FC] + [F, C, FC, F]

    # 0-1: it comes out
    p("piano", "pp [f4 a4 c5]!:2 r | > [e4 g4 bb4]!:2 r", 0, level=0.4)
    p("piano", "pp f2:4 | c3:4", 0, level=0.4)

    # 2-17: who is awake
    p("piano", "p " + bars(line), 2, level=0.44)
    p("cellos", legato("r:4 | r:4 | r:4 | r:4 | ppp < f3:4 | > e3 | f3:2 e3 | c3:3.6 r:.4 | ppp < e3:4 | pp f3 | d3 | > f3:2 e3:1.6 r:.4 | ppp < f3:4 | > e3 | f3:2 e3 | f3:3.6 r:.4"), 2)  # fmt: skip
    p("clarinet", legato("r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | ppp < bb3:4 | a3 | pp bb3 | > c4:2 bb3:1.6 r:.4"), 2, level=0.34)  # fmt: skip

    # 18-25: the clouds
    p("harp", "p " + bars(line[:8]), 18, level=0.42)
    p("violas", legato("ppp < c4:4 | bb3 | pp c4:2 bb3 | > a3:3.6 r:.4 | ppp < c4:4 | bb3 | pp c4:2 bb3 | > a3:3.6 r:.4"), 18)  # fmt: skip
    p("cellos", legato("ppp < f3:4 | e3 | pp f3:2 e3 | > f3:3.6 r:.4 | ppp < f3:4 | g3 | pp a3:2 g3 | > f3:3.6 r:.4"), 18)  # fmt: skip
    p("violins", legato("ppp < f4:4 | > e4 | f4:2 e4 | c4:3.6 r:.4"), 22)
    p("basses_pizz", "p f2:1 r c2 r | c2:1 r c2 r | f2:1 r c2 r | f2:1 r c2 r | f2:1 r c2 r | c2:1 r c2 r | f2:1 r c2 r | f2:1 r c2 r", 18, level=0.34)  # fmt: skip

    # 26-33: and it comes out again, whole
    p(
        "piano",
        "mp " + bars(line[8:12]) + " | p " + bars(line[:3]) + " | > f2:.5 c3 a3 c4 f4:1.6 r:.4",
        26,
        level=0.48,
    )
    p("violins", legato("pp < e4:4 | f4~ | mp f4 | > f4:2 e4:1.6 r:.4 | pp < f4:4 | e4 | p > f4:2 e4 | c4:3.6 r:.4"), 26)  # fmt: skip
    p("violas", legato("pp < bb3:4 | c4 | mp d4 | > c4:2 bb3:1.6 r:.4 | pp < c4:4 | bb3 | p > c4:2 bb3 | a3:3.6 r:.4"), 26)  # fmt: skip
    p("cellos", legato("pp < g3:4 | a3 | mp bb3 | > a3:2 g3:1.6 r:.4 | pp < a3:4 | g3 | p > a3:2 c3 | f3:3.6 r:.4"), 26)  # fmt: skip
    p("horn", legato("ppp < c4:4~ | c4 | pp bb3 | > c4:3.6 r:.4"), 26)
    p("basses_pizz", "p c2:1 r c2 r | f2:1 r c2 r | bb1:1 r bb1 r | f2:1 r c2 r | f2:1 r c2 r | c2:1 r c2 r | f2:1 r c2 r | f2:1 r:3", 26, level=0.36)  # fmt: skip

    # 34-37: to the other side of the window
    p("piano", "pp bb2:.5 f3 bb3 d4 f4 d4 bb3 f3 | f2 c3 a3 c4 f4 c4 a3 c3 | > [c3 g3 bb3 e4]!:4 | pp [f2 c3 a3 f4]!:4", 34, level=0.42)  # fmt: skip
    p("cellos", legato("ppp < d3:4 | c3 | > e3 | f3:3.6 r:.4"), 34)
    p("harp", "r:4 | r:2 pp c5:.5 f5 a5:1 | r:4 | r:2 pp c5:.5 f5 a5:1", 34, level=0.3)

    s.trim |= {
        "harp": -3,
        "clarinet": -5,
        "violins": -2,
        "violas": 0,
        "cellos": 2,
        "horn": -4,
        "basses_pizz": -4,
    }
    s.dynamics([(0, 1), (2, 1), (17, 0.95), (18, 0.95), (25, 0.9), (26, 0.64), (33, 0.66), (34, 1), (37, 1)])
