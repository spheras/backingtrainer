"""Wenn ich ein Vöglein wär: if I were a little bird, and had two little wings, I would fly to you; but it cannot be, and I stay here. Three verses: the cage, the sky, and the
window again, with the night behind it.

Who plays, and why. Harp: the wings. Plucked strings: a bird that hops and does not take off. Piano: the room of who sings. Violins: the sky, in the middle verse. Violas and
cellos: the earth. Oboe: another bird, that is free. Horn: the distance. Double basses, plucked: the heart."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21.5
ROUND = (40, 4)
WHY = "It is a song of several verses, and it goes back to the window. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "[g3 b3 d4]", "g2:.5 d3 g3 b3 d4 b3"),
    "D7": ("d3", "[f#3 a3 c4]", "d3:.5 a3 c4 f#4 c4 a3"),
    "C": ("c3", "[g3 c4 e4]", "c3:.5 g3 c4 e4 c4 g3"),
    "GD": ("g2", "", "g2:.5 d3 g3 b3 f#3 c4"),
}
ONE = "G G G G G D7 D7 G C G GD G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: the cage
    p("violas_pizz", "p [b3 d4]:.5. r [b3 d4]. r r:1 | [c4 e4]:.5. r [c4 e4]. r r:1 | [b3 d4]:.5. r [b3 d4]. r r:1 | > [a3 c4]:.5. r r:2", 0, level=0.42)  # fmt: skip
    p("harp", "p g2:3 | c3:3 | r:1 d4:.5 g4 b4 d5 | > [f#3 a3 c4 f#4]!:2 r:1", 0, level=0.42)

    # 4-15: it hops and does not take off
    up = {"G": "[b3 d4]", "D7": "[a3 c4]", "C": "[c4 e4]"}
    p("cellos_pizz", "p " + bars(f"{V[c][0]}:1. r:2" for c in ONE), 4, level=0.42)
    p("violas_pizz", "p " + bars(f"r:1 {up[c]}:.5. r {up[c]}. r" if c != "GD" else "r:1 [b3 d4]:.5. r [a3 c4]. r" for c in ONE), 4, level=0.4)  # fmt: skip
    p("harp", "r:3 | r:3 | r:3 | r:3 | r:3 | r:1 p a4:.5 c5 f#5 a5 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 p d4:.5 g4 b4 d5", 4, level=0.34)  # fmt: skip

    # 16-27: the sky
    p("harp", "p " + bars(V[c][2] for c in ONE), 16, level=0.44)
    p("violins", legato("ppp < d4:3 | g4 | pp d4 | > g4:2.6 r:.4 | ppp < g4:3 | pp f#4~ | f#4:2 > a4:1 | g4:2.6 r:.4 | ppp < e4:3 | pp d4:2 g4:1 | > g4:2 f#4:1 | d4:2.6 r:.4"), 16)  # fmt: skip
    p("violas", legato("ppp < b3:3 | d4 | pp b3 | > d4:2.6 r:.4 | ppp < d4:3 | pp c4~ | > c4 | b3:2.6 r:.4 | ppp < c4:3 | pp b3 | > b3:2 c4:1 | b3:2.6 r:.4"), 16)  # fmt: skip
    p("cellos", legato("ppp < g3:3~ | g3~ | pp g3~ | > g3:2.6 r:.4 | ppp < g3:3 | pp a3 | > d3 | g3:2.6 r:.4 | ppp < g3:3~ | pp g3 | > g3:2 d3:1 | g3:2.6 r:.4"), 16)  # fmt: skip
    p("oboe", "r:3 | r:3 | r:3 | r:3 | r:3 | r:2 p (d5:.5 > a4:.4) r:.1 | r:3 | r:3 | r:3 | r:3 | r:3 | r:2 p (b4:.5 > d5:.4) r:.1", 16, level=0.28)  # fmt: skip
    p(
        "basses_pizz",
        "p " + bars(f"{x}:1 r:2" for x in "g2 g2 g2 g2 g2 d2 d2 g2 c3 g2 g2 g2".split()),
        16,
        level=0.34,
    )

    # 28-39: the window, and the night
    p("piano", "mp " + bars(V[c][2] for c in ONE[:-1]) + " | > [g2 d3 g3 b3]!:2.5 r:.5", 28, level=0.48)
    p("violins", legato("pp < b3:3 | d4 | p g4 | > g4:2.6 r:.4 | pp < b4:3 | p a4~ | > a4:2 c5:1 | b4:2.6 r:.4 | pp < e4:3 | p g4:2 b4:1 | > g4:2 f#4:1 | d4:2.6 r:.4"), 28)  # fmt: skip
    p("violas", legato("pp < g3:3 | b3 | p d4~ | > d4:2.6 r:.4 | pp < d4:3~ | p d4 | > c4 | d4:2.6 r:.4 | pp < c4:3 | p d4 | > b3:2 c4:1 | b3:2.6 r:.4"), 28)  # fmt: skip
    p("cellos", legato("pp < g3:3~ | g3 | p b3 | > g3:2.6 r:.4 | pp < g3:3 | p f#3 | > d3 | g3:2.6 r:.4 | pp < g3:3~ | p g3 | > g3:2 d3:1 | g2:2.6 r:.4"), 28)  # fmt: skip
    p("horn", legato("ppp < d4:3~ | pp d4~ | > d4~ | d4:2.6 r:.4 | ppp < c4:3 | pp b3 | > d4 | b3:2.6 r:.4"), 32)  # fmt: skip
    p(
        "basses_pizz",
        "p " + bars(f"{x}:1 r:2" for x in "g2 g2 g2 g2 g2 d2 d2 g2 c3 g2 g2 g2".split()),
        28,
        level=0.38,
    )

    # 40-43: it has gone
    p(
        "harp",
        "p c3:.5 g3 c4 e4 g4 c5 | g2 d3 g3 b3 d4 g4 | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        40,
        level=0.4,
    )
    p("oboe", "r:3 | r:2 p (b4:.5 > d5:.4) r:.1 | r:3 | r:3", 40, level=0.26)
    p("cellos", legato("ppp < e3:3 | d3~ | > d3 | g2:2.6 r:.4"), 40)

    s.trim |= {"harp": -3, "oboe": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics(
        [(0, 1.1), (4, 1.2), (15, 1.2), (16, 0.9), (27, 0.85), (28, 0.66), (39, 0.64), (40, 1), (43, 1)]
    )
