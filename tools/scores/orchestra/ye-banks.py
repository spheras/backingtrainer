"""Ye Banks and Braes: she picked a rose on the banks of the Doon, and her false lover stole the rose and left her the thorn. Now the birds sing as if nothing had happened, and that is
what hurts. The river goes by all the time; only what one hears in it changes.

Who plays, and why. Harp: the Doon. Violas and cellos: she, who says nothing. Oboe: the bird that should be quiet. Solo violin: the false lover, who was a fiddler. Violins, high and
held: the morning. Horn: the far bank. Bassoon: the bottom of the river. Double basses, plucked: stones in the water."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -22.0
ROUND = (36, 4)
WHY = "It is a song of several verses by a river that does not stop. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": "g2:.5 d3 g3 b3 d4 b3",
    "D/A": "a2:.5 d3 f#3 c4 d4 c4",
    "G/B": "b2:.5 d3 g3 b3 d4 b3",
    "C": "c3:.5 g3 c4 e4 c4 g3",
    "Am": "a2:.5 e3 a3 c4 e4 c4",
    "D7": "d3:.5 a3 c4 f#4 c4 a3",
    "GC": "g2:.5 d3 g3 b3 c4 e4",
}
ONE = "G D/A G/B D/A G C Am D7".split()
TWO = "G D/A G/B D/A G C D7 G".split()
MID = "GC G GC G G G Am D7".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: the river
    p("harp", "p " + bars(V[c] for c in ("G", "C", "G")) + " | > [d3 a3 c4 f#4]!:2.5 r:.5", 0, level=0.46)
    p("oboe", "r:3 | r:3 | r:1 p (b4:.5 d5 > g5:.8) r:.2 | r:3", 0, level=0.26)

    # 4-11: she says nothing
    p("harp", "p " + bars(V[c] for c in ONE), 4, level=0.44)
    p(
        "cellos",
        legato("ppp < g3:3 | f#3 | pp g3 | > f#3:2.6 r:.4 | ppp < g3:3 | pp e3 | > a3 | f#3:2.6 r:.4"),
        4,
    )

    # 12-19: the false lover
    p("harp", "p " + bars(V[c] for c in TWO), 12, level=0.42)
    p("violin", legato("ppp < d4:3~ | d4 | pp g4 | > f#4:2.6 r:.4 | ppp < d4:3 | pp c4:2 e4:1 | > a4:3 | d4:2.6 r:.4"), 12, level=0.34)  # fmt: skip
    p(
        "violas",
        legato("ppp < b3:3 | c4 | pp d4 | > c4:2.6 r:.4 | ppp < b3:3 | pp c4~ | > c4 | b3:2.6 r:.4"),
        12,
    )
    p(
        "cellos",
        legato("ppp < g3:3 | a3 | pp b3 | > a3:2.6 r:.4 | ppp < g3:3~ | pp g3 | > d3 | g3:2.6 r:.4"),
        12,
    )
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 a2 b2 a2 g2 c3 d2 g2".split()), 12, level=0.34)

    # 20-27: the birds sing as if nothing had happened
    p("harp", "p " + bars(V[c] for c in MID), 20, level=0.42)
    p(
        "violins",
        legato("ppp < g4:3~ | g4 | pp g4~ | > g4:2.6 r:.4 | ppp < b4:3 | pp g4 | > a4 | f#4:2.6 r:.4"),
        20,
    )
    p("violas", legato("ppp < d4:2 c4:1 | d4:3 | pp d4:2 c4:1 | > d4:2.6 r:.4 | ppp < d4:3~ | pp d4 | > c4~ | c4:2.6 r:.4"), 20)  # fmt: skip
    p("cellos", legato("ppp < b3:2 g3:1 | b3:3 | pp b3:2 g3:1 | > b3:2.6 r:.4 | ppp < g3:3~ | pp g3 | > e3 | a3:2.6 r:.4"), 20)  # fmt: skip
    p("horn", legato("ppp < b3:3~ | b3 | pp a3 | > a3:2.6 r:.4"), 24)
    p("oboe", "r:3 | r:1.5 p (d5:.5 g5 > b5:.4) r:.1 | r:3 | r:1.5 p (d5:.5 g5 > b5:.4) r:.1", 20, level=0.24)
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 g2 g2 g2 b2 g2 a2 d2".split()), 20, level=0.34)

    # 28-35: what hurts
    p("harp", "mp " + bars(V[c] for c in TWO[:-1]) + " | > [g2 d3 g3 b3]!:2.5 r:.5", 28, level=0.46)
    p(
        "violins",
        legato("pp < d4:3 | f#4 | p g4 | > f#4:2.6 r:.4 | pp < g4:3 | p e4 | > a4 | d4:2.6 r:.4"),
        28,
    )
    p("violas", legato("pp < b3:3 | d4 | p d4~ | > d4:2.6 r:.4 | pp < d4:3 | p c4~ | > c4 | b3:2.6 r:.4"), 28)
    p("cellos", legato("pp < g3:3 | a3 | p b3 | > a3:2.6 r:.4 | pp < g3:3~ | p g3 | > d3 | g2:2.6 r:.4"), 28)
    p(
        "bassoon",
        legato("pp < g2:3 | a2 | p b2 | > a2:2.6 r:.4 | pp < g2:3 | p c3 | > d3 | g2:2.6 r:.4"),
        28,
        level=0.38,
    )
    p("horn", legato("ppp < g3:3 | c4 | pp b3 | > c4:2.6 r:.4 | ppp < b3:3 | pp g3 | > a3 | b3:2.6 r:.4"), 28)
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 a2 b2 a2 g2 c3 d2 g2".split()), 28, level=0.38)

    # 36-39: the river
    p("harp", "p c3:.5 g3 c4 e4 g4 e4 | g2 d3 g3 b3 d4 g4 | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3", 36, level=0.42)  # fmt: skip
    p("oboe", "r:3 | r:1.5 p (d5:.5 g5 > b5:.4) r:.1 | r:3 | r:3", 36, level=0.22)
    p("cellos", legato("ppp < e3:3 | d3~ | > d3 | g2:2.6 r:.4"), 36)

    s.trim |= {"harp": -4, "oboe": -8, "violin": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -4, "bassoon": -5, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 0.9), (19, 0.85), (20, 0.85), (27, 0.82), (28, 0.66), (35, 0.68), (36, 1), (39, 1)])  # fmt: skip
