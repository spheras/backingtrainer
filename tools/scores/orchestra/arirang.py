"""Arirang: somebody crosses a mountain pass, and somebody else stays below and looks. The tune has only five notes, and the band keeps to them too: there is hardly an
F sharp in the whole page, and the chord of D is left open. Each line that waits on its last note is answered from the other slope.

Who plays, and why. Harp: in place of the gayageum, the Korean zither of plucked strings, of which there is no free sound good enough. Piano: the second turn, when the
path is wider. Strings with very long notes: the mountains, one behind the other. Clarinet and cellos: the one who stays. A frame drum with its two strokes, open and
dry: the janggu, that goes with this song, as soft as steps."""

from bt.band import legato

HALL = 2.4
LOUDNESS = -21.5
ROUND = (36, 4)
WHY = "It has a refrain, and hundreds of verses that were never written down together. The two bars after the last note are for the last time only."
CODA = "ours"

G = "g2:.5 d3 g3 b3 d4 b3"
D = "d3:.5 a3 d4 e4 d4 a3"
C = "c3:.5 g3 c4 e4 c4 g3"
E = "e3:.5 b3 e4 g4 e4 b3"
GED = "g2:.5 d3 e3 b3 d3 a3"
CGG = "c3:.5 g3 g2 d3 g3 d4"
LINE = [G, G, E, D, G, GED, CGG, G]
HIGH = [G, G, E, D, G, GED, CGG, G]


def write(s, _):
    p = s.play
    bars = " | ".join

    def drum(at, n, level=0.16):
        s.beat("frame_drum", "x..", at, n, level=level)
        s.beat("frame_drum_small", "..o", at, n, level=level * 0.7)

    # 0-3: the mist goes up
    p("harp", "p [g2 d3 g3]!:3 | c3:.5 g3 c4 d4 e4 g4 | > [e3 b3 e4]!:3 | [d3 a3 d4]!:3", 0, level=0.46)
    p("cellos", legato("ppp < g2:3 | c3 | > e3 | d3:2.6 r:.4"), 0)

    # 4-11: one path
    p("harp", "p " + bars(LINE), 4, level=0.46)
    p(
        "cellos",
        legato("ppp < g2:3~ | pp g2 | > e3 | d3 | ppp < g2:3~ | pp g2:1 e3 d3 | > c3:1 g2:2~ | g2:2.6 r:.4"),
        4,
    )
    p("clarinet", "r:1 ppp < (d5:.5 e5 > d5:.9) r:.1", 11)

    # 12-19: the top of the pass
    p("harp", "p " + bars(HIGH), 12, level=0.46)
    p("violins", legato("ppp < g4:3~ | pp g4 | > e4 | d4:2.6 r:.4 | ppp < d4:3~ | pp d4:1 e4 d4 | > e4:1 d4:2~ | d4:2.6 r:.4"), 12)  # fmt: skip
    p("violas", legato("ppp < b3:3 | pp d4 | > b3 | a3:2.6 r:.4 | ppp < b3:3~ | pp b3:2 a3:1 | > g3:1 b3:2~ | b3:2.6 r:.4"), 12)  # fmt: skip
    p("cellos", legato("ppp < g2:3 | pp b2 | > e3 | d3:2.6 r:.4 | ppp < g2:3~ | pp g2:1 e3 d3 | > c3:1 g2:2~ | g2:2.6 r:.4"), 12)  # fmt: skip
    p("harp", "r:1 pp > d5:.5 b4 a4 g4", 12, level=0.36)
    drum(12, 7)

    # 20-27: a wider path
    p("piano", "p " + bars(LINE), 20, level=0.38)
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 g2 e2 d2 g2 g2 c3 g2".split()), 20, level=0.36)
    p("violas", legato("ppp < b3:3 | pp d4 | > b3 | a3:2.6 r:.4 | ppp < b3:3~ | pp b3:2 a3:1 | > g3:1 b3:2~ | b3:2.6 r:.4"), 20)  # fmt: skip
    p("bassoon", legato("ppp < g3:3 | pp d3 | > e3:2 g3:1 | a3:2.6 r:.4 | ppp < g3:3 | pp d3:1 e3 a3 | > g3:3 | d3:2.6 r:.4"), 20)  # fmt: skip
    p("clarinet", "r:1 ppp < (d5:.5 e5 > d5:.9) r:.1", 27)
    drum(20, 8)

    # 28-35: both of them see each other
    p("piano", "p " + bars(HIGH), 28, level=0.5)
    p("harp", "p " + bars(["r:.5 g4 b4 d5 b4 g4", "r:.5 g4 b4 d5 b4 g4", "r:.5 e4 g4 b4 g4 e4", "r:.5 d4 a4 d5 a4 d4", "r:.5 g4 b4 d5 b4 g4", "r:.5 g4 e4 b4 d4 a4", "r:.5 e4 d4 g4 b4 d5", "r:.5 g4 b4 d5 b4 g4"]), 28, level=0.3)  # fmt: skip
    p(
        "basses",
        legato("ppp < g2:3~ | pp g2 | > e2 | d2 | ppp < g2:3~ | pp g2 | > c3:1 g2:2~ | g2:2.6 r:.4"),
        28,
    )
    p("violins", legato("pp < b4:3 | p g4~ | > g4 | a4:2.6 r:.4 | pp < b4:3 | p d5:1 b4 a4 | > g4:3 | b4:2.6 r:.4"), 28)  # fmt: skip
    p("violas", legato("pp < d4:3~ | p d4 | > b3 | d4:2.6 r:.4 | pp < d4:3~ | p d4:1 e4 d4 | > e4:1 d4:2~ | d4:2.6 r:.4"), 28)  # fmt: skip
    p("cellos", legato("pp < g3:3 | p b3 | > e3 | d3:2.6 r:.4 | pp < g3:3~ | p g3:1 e3 d3 | > c3:1 d3:2 | g2:2.6 r:.4"), 28)  # fmt: skip
    p("horn", legato("ppp < d4:3~ | pp d4 | > b3 | a3:2.6 r:.4 | ppp < b3:3~ | pp b3:2 a3:1 | > g3:3~ | g3:2.6 r:.4"), 28)  # fmt: skip
    drum(28, 7, 0.2)

    # 36-37: only the path is left
    p("harp", "p > d3:.5 g3 a3 b3 d4 e4 | pp [g3 d4 g4]!:3", 36, level=0.44)
    p("cellos", "ppp > d3:3~ | d3:2.6 r:.4", 36)

    s.trim |= {"harp": -2, "violins": -5, "violas": -3, "cellos": -2, "basses": -3, "basses_pizz": -4, "bassoon": -5, "clarinet": -6, "horn": -6}  # fmt: skip
    s.dynamics(
        [
            (0, 1.1),
            (11, 1.1),
            (12, 1),
            (19, 1),
            (20, 0.85),
            (27, 0.8),
            (28, 0.72),
            (35, 0.72),
            (36, 1.5),
            (37, 1.5),
        ]
    )
