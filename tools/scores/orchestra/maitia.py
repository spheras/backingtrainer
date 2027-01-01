"""Maitia, nun zira? My love, where are you, that I neither see you nor hear from you? It is a conversation between two people who are not in the same place: he asks from the
mountain, she answers from a convent where her father has shut her up. In the second verse they are heard together, but it is only we who hear both.

Who plays, and why. Harp: the night. Solo cello line, in the cellos: he. Oboe: she, from behind a wall. Violas, divided in two notes: the wall. Violins: the distance, that is high
and hardly moves. Horn: the valley that gives back the voice. Double basses, plucked: the hoofs of a horse that waits."""

from bt.band import legato

HALL = 2.3
LOUDNESS = -21.5
ROUND = (56, 4)
WHY = "It is a conversation in verses, and neither of them gets an answer. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": "g2:.5 d3 g3 b3 g3 d3",
    "C": "c3:.5 g3 c4 e4 c4 g3",
    "D7": "d3:.5 a3 c4 f#4 c4 a3",
    "GD": "g2:.5 d3 b3 d3 a3 c4",
    "DG": "d3:.5 a3 c4 g2 d3 b3",
    "GC": "g2:.5 d3 b3 c3 g3 e4",
}
ONE = "GD G G G D7 DG GD G GC GD G G".split()
TWO = "G C GC G G G D7 DG GD G GC GD G G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: the night
    p("harp", "p " + bars(V[c] for c in ("G", "C", "G")) + " | > [d3 a3 c4 f#4]!:2.5 r:.5", 0, level=0.46)
    p("horn", legato("r:3 | ppp < g3:3 | b3 | > a3:2.5 r:.5"), 0)

    # 4-15: he asks
    p("harp", "p " + bars(V[c] for c in ONE), 4, level=0.44)
    p("cellos", legato("ppp < g3:1.5 f#3 | g3:2.6 r:.4 | ppp < g3:3 | pp b3:2.6 r:.4 | ppp < a3:3 | > f#3:1.5 g3:1.1 r:.4 | ppp < g3:1.5 d3 | g3:2.6 r:.4 | ppp < b3:1.5 c4 | pp b3 > a3 | g3:3~ | g3:2.5 r:.5"), 4)  # fmt: skip

    # 16-29: she answers
    p("harp", "p " + bars(V[c] for c in TWO), 16, level=0.42)
    p("violas", legato("ppp < [b3 d4]:3 | pp [c4 e4] | [b3 d4]:1.5 [c4 e4] | > [b3 d4]:2.6 r:.4 | ppp < [g3 d4]:3~ | [g3 d4] | pp [a3 c4]~ | > [a3 c4]:1.5 [g3 d4]:1.1 r:.4 | ppp < [g3 d4]:1.5 [a3 c4] | > [g3 b3]:2.6 r:.4 | ppp < [g3 d4]:1.5 [g3 e4] | pp [g3 d4] > [f#3 c4] | [g3 b3]:3~ | [g3 b3]:2.5 r:.5"), 16)  # fmt: skip
    p("oboe", "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1.5 p (b4:.5 a4 g4 | > b4:1.4) r:1.6 | r:3 | r:.5 p < (d4:.5 g4 > b4:1.4) r:.1 | r:3", 16, level=0.3)  # fmt: skip
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 c3 g2 g2 g2 g2 d2 d2 g2 g2 g2 g2 g2 g2".split()), 16, level=0.34)  # fmt: skip

    # 30-41: the distance
    p("harp", "p " + bars(V[c] for c in ONE), 30, level=0.42)
    p("violins", legato("ppp < d4:3~ | d4 | pp g4~ | > g4:2.6 r:.4 | ppp < f#4:3 | > a4:1.5 g4:1.1 r:.4 | ppp < d4:3~ | d4:2.6 r:.4 | ppp < g4:3~ | pp g4:1.5 > f#4 | g4:3~ | g4:2.5 r:.5"), 30)  # fmt: skip
    p("violas", legato("ppp < b3:1.5 a3 | b3:3 | pp d4~ | > d4:2.6 r:.4 | ppp < c4:3~ | > c4:1.5 b3:1.1 r:.4 | ppp < b3:1.5 a3 | b3:2.6 r:.4 | ppp < d4:1.5 e4 | pp d4 > c4 | b3:3~ | b3:2.5 r:.5"), 30)  # fmt: skip
    p("cellos", legato("ppp < g3:3~ | g3 | pp b3 | > g3:2.6 r:.4 | ppp < a3:3 | > f#3:1.5 g3:1.1 r:.4 | ppp < g3:1.5 d3 | g3:2.6 r:.4 | ppp < b3:1.5 c4 | pp b3 > a3 | g3:3~ | g3:2.5 r:.5"), 30)  # fmt: skip
    p(
        "basses_pizz",
        "p " + bars(f"{x}:1 r:2" for x in "g2 g2 g2 g2 d2 d2 g2 g2 g2 g2 g2 g2".split()),
        30,
        level=0.34,
    )

    # 42-55: both
    p("harp", "mp " + bars(V[c] for c in TWO[:-2]) + " | p g2:.5 d3 g3 b3 d4 b3 | > [g2 d3 g3 b3]!:2.5 r:.5", 42, level=0.46)  # fmt: skip
    p("violins", legato("p < d4:3 | mp e4 | d4:1.5 g4 | > b4:2.6 r:.4 | p < g4:3~ | mp g4 | f#4 | > a4:1.5 g4:1.1 r:.4 | p < g4:1.5 f#4 | > g4:2.6 r:.4 | pp < b4:1.5 g4 | p g4 > f#4 | d4:3~ | d4:2.5 r:.5"), 42)  # fmt: skip
    p("violas", legato("p < b3:3 | mp c4 | b3:1.5 c4 | > d4:2.6 r:.4 | p < d4:3~ | mp d4 | c4~ | > c4:1.5 d4:1.1 r:.4 | p < d4:1.5 c4 | > b3:2.6 r:.4 | pp < d4:1.5 e4 | p d4 > c4 | b3:3~ | b3:2.5 r:.5"), 42)  # fmt: skip
    p("cellos", legato("p < g3:3~ | mp g3 | b3:1.5 g3 | > g3:2.6 r:.4 | p < b3:3 | mp g3 | a3 | > f#3:1.5 g3:1.1 r:.4 | p < g3:1.5 d3 | > g3:2.6 r:.4 | pp < g3:1.5 c3 | p g3 > d3 | g2:3~ | g2:2.5 r:.5"), 42)  # fmt: skip
    p(
        "horn",
        legato("pp < g3:3 | p c4 | b3:1.5 c4 | > d4:2.6 r:.4 | pp < b3:3 | p d4~ | d4~ | > d4:2.6 r:.4"),
        42,
    )
    p("basses_pizz", "mp " + bars(f"{x}:1 r:2" for x in "g2 c3 g2 g2 g2 g2 d2 d2 g2 g2 g2 g2 g2".split()), 42, level=0.36)  # fmt: skip

    # 56-59: the valley gives it back
    p(
        "harp",
        "p " + bars([V["C"], V["G"]]) + " | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        56,
        level=0.42,
    )
    p("oboe", "p < (g4:1 c5:.5 > e4:1.5 | d4:2.5) r:.5 | r:3 | r:3", 56, level=0.28)
    p("horn", legato("r:3 | r:3 | ppp < a3:3 | > b3:2.5 r:.5"), 56)
    p("cellos", legato("ppp < e3:3 | d3~ | > d3 | g2:2.6 r:.4"), 56)

    s.trim |= {"harp": -4, "oboe": -7, "violins": -3, "violas": 0, "cellos": 3, "horn": -4, "basses_pizz": -4}
    s.dynamics([(0, 1), (4, 1), (15, 0.95), (16, 0.95), (29, 0.9), (30, 0.85), (41, 0.8), (42, 0.54), (51, 0.58), (55, 0.68), (56, 1), (59, 1)])  # fmt: skip
