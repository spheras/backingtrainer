"""Buffalo Gals: a boy goes along the street and asks every girl he meets to dance by the light of the moon. Four times he asks. He begins with a guitar and no shame; a
fiddle takes his side; the third time they are already there, and there is hardly anything but the moon; and the fourth is the dance.

Who plays, and why. Guitar: the boy. Strumstick: the friend who walks beside him. Plucked strings: windows that open. Fiddle: who says yes. Piano, high and sparse, and bells of
glass: the moon. Violins, violas and cellos: the night. Horn: the river. Cajon and hand claps: the dance."""

from bt.band import legato

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a tune to dance, and the moon is still there. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = []
    for x in piece.chords.split("|"):
        x = x.split()
        song.append([x[i * len(x) // 4] for i in range(4)])

    def low(n):
        return {"d3": "d2", "e3": "e2", "eb3": "eb2"}.get(n, n)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    def feet(inst, a, b, level, dyn="p"):
        f = low if "basses" in inst else str
        p(
            inst,
            f"{dyn} " + bars(f"{f(V[h[0]][0])}:1. r {f(second(h))}:1. r" for h in song[a:b]),
            a,
            level=level,
        )

    def off(inst, a, b, level, dyn="p", quick=False):
        def c(k):
            x = V[k][2]
            return "[" + " ".join(x[1:-1].split()[1:]) + "]" if "violins" in inst else x

        beat = "r:.5 {0}:.5. r {1}." if quick else "r:1 {1}:.5. r"
        p(inst, f"{dyn} " + bars(beat.format(c(h[0]), c(h[1])) + " " + beat.format(c(h[2]), c(h[3])) for h in song[a:b]), a, level=level)  # fmt: skip

    # 0-3: along the street
    p("guitar", "p g2:1 [g3 b3 d4]:.5. r d3:1 [g3 b3 d4]:.5. r | c3:1 [g3 c4 e4]:.5. r g2:1 [g3 c4 e4]:.5. r | g2:1 [g3 b3 d4]:.5. r d3:1 [g3 b3 d4]:.5. r | d3:1 [f#3 a3 c4]:.5. r [d3 a3 c4 f#4]!:1. r", 0, level=0.48)  # fmt: skip

    # 4-19: he asks
    feet("guitar", 4, 20, 0.46)
    off("guitar", 4, 20, 0.36)
    p(
        "cellos",
        legato("ppp < g3:4~ | g3 | > d3~ | d3:3.6 r:.4 | ppp < g3:4~ | g3 | > e3:2 f#3 | g3:3.6 r:.4"),
        4,
    )
    off("strumstick", 12, 20, 0.34, "p", True)
    feet("basses_pizz", 12, 20, 0.4)

    # 20-35: a fiddle takes his side
    feet("basses_pizz", 20, 36, 0.44)
    feet("guitar", 20, 36, 0.42)
    off("violas_pizz", 20, 28, 0.38)
    off("violins_pizz", 20, 28, 0.32, "p", True)
    off("strumstick", 28, 36, 0.36, "p", True)
    off("violas_pizz", 28, 36, 0.36)
    p("violin", "p < (e4:2 c5) | > (g4:2 d4:1.4) r:.6 | p < (f#4:2 > c4:1.4) r:.6 | p (g4:1 b4 > a4 f#4:.6) r:.4 | p < (e4:2 c5) | > (g4:2 d4:1.4) r:.6 | p < (a4:2 > f#4:1.4) r:.6 | p (d4:1 b3 > d4:1.4) r:.6", 28, level=0.4)  # fmt: skip
    s.beat("cajon", "x...x...", 20, 15, level=0.18)

    # 36-51: the moon
    moon = {"G": "g3:1 d4 b4 d4", "C": "g3:1 e4 c5 e4", "D7": "f#3:1 c4 a4 c4"}
    both = {
        "CD7": "g3:1 e4 f#4 c4",
        "GD7": "g3:1 d4 f#4 c4",
        "D7D7": moon["D7"],
        "GG": moon["G"],
        "CC": moon["C"],
    }
    p(
        "piano",
        "pp " + bars(both[h[0] + h[2]] for h in song[36:51]) + " | > g3:1 d4 b4:1.6 r:.4",
        36,
        level=0.44,
    )
    p("violins", legato("r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | ppp < c5:4 | b4 | pp a4~ | > a4:2 g4:1.6 r:.4 | ppp < c5:4 | b4 | pp a4 | > g4:3 r:1"), 36)  # fmt: skip
    p("violas", legato("ppp < d4:4~ | d4 | pp c4 | > c4:3.6 r:.4 | ppp < d4:4~ | d4 | pp c4 | > b3:3.6 r:.4 | ppp < e4:4 | d4 | pp c4~ | > c4:2 b3:1.6 r:.4 | ppp < e4:4 | d4 | pp c4 | > b3:3 r:1"), 36)  # fmt: skip
    p("cellos", legato("ppp < g3:4~ | g3 | pp f#3 | > e3:2 d3:1.6 r:.4 | ppp < g3:4~ | g3 | pp e3:2 d3 | > g3:3.6 r:.4 | ppp < c3:4 | g3 | pp f#3 | > e3:2 g3:1.6 r:.4 | ppp < c3:4 | g3 | pp d3 | > g2:3 r:1"), 36)  # fmt: skip
    p("horn", legato("ppp < c4:4 | d4 | pp d4~ | > d4:3.6 r:.4 | ppp < c4:4 | d4 | pp c4 | > b3:3 r:1"), 44)
    p(
        "glockenspiel",
        "r:2 p d6:1 g6 | r:4 | r:4 | r:4 | r:2 p d6:1 b6 | r:4 | r:4 | r:2 p g6:1 d6",
        37,
        level=0.2,
    )
    p("basses_pizz", "p " + bars(f"{x}:1 r:3" for x in "c3 g2 d2 c3 c3 g2 d2 g2".split()), 44, level=0.36)

    # 52-67: the dance
    feet("piano", 52, 68, 0.48, "mp")
    off("piano", 52, 68, 0.38, "mp")
    feet("basses_pizz", 52, 68, 0.48, "mp")
    off("strumstick", 52, 68, 0.36, "p", True)
    p("violins", legato("p < d4:4 | g4 | mp f#4 | > g4:2 f#4:1.6 r:.4 | p < d4:4 | g4 | mp g4:2 f#4 | > g4:3.6 r:.4 | p < c5:4 | b4 | mp a4~ | > a4:2 g4:1.6 r:.4 | p < c5:4 | b4 | mp a4 | > g4:3 r:1"), 52)  # fmt: skip
    p("violas", legato("p < b3:4 | d4 | mp c4 | > e4:2 c4:1.6 r:.4 | p < b3:4 | d4 | mp e4:2 c4 | > b3:3.6 r:.4 | p < e4:4 | d4 | mp c4~ | > c4:2 b3:1.6 r:.4 | p < e4:4 | d4 | mp c4 | > b3:3 r:1"), 52)  # fmt: skip
    p("cellos", legato("p < g3:4~ | g3 | mp f#3 | > e3:2 d3:1.6 r:.4 | p < g3:4~ | g3 | mp e3:2 d3 | > g3:3.6 r:.4 | p < c3:4 | g3 | mp f#3 | > e3:2 g3:1.6 r:.4 | p < c3:4 | g3 | mp d3 | > g2:3 r:1"), 52)  # fmt: skip
    p("horn", legato("pp < c4:4 | d4 | p d4~ | > d4:3.6 r:.4 | pp < c4:4 | d4 | p c4 | > b3:3 r:1"), 60)
    s.beat("cajon", "x...x.x.", 52, 15, level=0.2)
    s.beat("clap", "..x...x.", 60, 7, level=0.18)

    # 68-71: home, along the same street
    p("guitar", "p c3:1 [g3 c4 e4]:.5. r g2:1 [g3 c4 e4]:.5. r | g2:1 [g3 b3 d4]:.5. r d3:1 [g3 b3 d4]:.5. r | > d3:1 [f#3 a3 c4]:.5. r a2:1 [f#3 a3 c4]:.5. r | [g2 d3 g3 b3 d4]!:3.5 r:.5", 68, level=0.46)  # fmt: skip
    p("violin", "p < (e4:1 g4 c5:2 | > b4:1 a4 g4:2 | pp a4:1 g4 f#4 a4 | > g4:3.5) r:.5", 68, level=0.36)

    s.trim |= {"guitar": -11, "strumstick": -6, "violin": -5, "violins": -5, "violins_pizz": -3, "violas": -1, "cellos": 0, "horn": -3, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.9), (19, 0.85), (20, 0.78), (35, 0.74), (36, 1.2), (51, 1.15), (52, 0.62), (67, 0.6), (68, 0.95), (71, 0.95)])  # fmt: skip
