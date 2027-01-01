"""Le roi a fait battre tambour: the king has the drum beaten to see all the ladies, and likes the one who is another man's wife; the queen sends her a bunch of flowers, and its
scent kills her. The drum is there from the first bar. In the first verse it is a feast, in the second a corridor, and in the third a funeral, and the drum has not changed.

Who plays, and why. Drum with the snares off: the order of the king. Harpsichord: the court. Violas and cellos: what is not said aloud. Oboe: the queen. Harp, a few notes: the
flowers. Bassoon and horns: the men at the door. Violins: the cold. Low bells, once: the end."""

from bt.band import legato

HALL = 2.2
LOUDNESS = -21.0
ROUND = (37, 4)
WHY = "It is a story told in many verses over the same drum. The four bars after the last note are for the last time only."
CODA = "ours"

ONE = "Dm/C Dm Dm/C F F/A7 Gm/Dm Dm/C Dm C/F A7/Dm Dm".split()
V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]", "d3:.5 f3 a3"),
    "C": ("c3", "g2", "[g3 c4 e4]", "c3:.5 e3 g3"),
    "F": ("f3", "c3", "[a3 c4 f4]", "f3:.5 a3 c4"),
    "A7": ("a2", "e3", "[g3 a3 c#4]", "a2:.5 e3 g3"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]", "g2:.5 d3 g3"),
}


def write(s, _):
    p = s.play
    bars = " | ".join

    def pair(c):
        x = c.split("/")
        return x[0], x[-1]

    def lute(inst, at, what, level, dyn="p"):
        out = []
        for c in what:
            x, y = pair(c)
            out.append(V[x][3] + " " + (V[y][3] if x != y else f"{V[x][2][1:-1].split()[2]}:.5 {V[x][3].split()[2]} {V[x][3].split()[1]}"))  # fmt: skip
        p(inst, f"{dyn} " + bars(out), at, level=level)

    def deep(inst, at, what, level, dyn="p"):
        d = {"d3": "d2", "f3": "f2"} if "basses" in inst else {}
        out = []
        for c in what:
            x, y = pair(c)
            a, b = V[x][0], V[y][0] if x != y else V[x][1]
            out.append(f"{d.get(a, a)}:1. r:.5 {d.get(b, b)}:1. r:.5")
        p(inst, f"{dyn} " + bars(out), at, level=level)

    # 0-36: the order of the king
    s.beat("tom_low", "x..x.x", 0, 36, level=0.17)
    p("harpsichord", "r:3 | r:3 | p [d3 a3 d4 f4]!:3 | > [a2 e3 a3 c#4]!:1.5 r", 0, level=0.44)
    p("cellos", legato("ppp < [d3 a3]:3~ | pp [d3 a3]~ | > [d3 a3]:2.6 r:.4"), 0)

    # 4-14: a feast
    lute("harpsichord", 4, ONE, 0.42)
    deep("cellos_pizz", 4, ONE, 0.42)
    p("violas", legato("ppp < f3:1.5 e3 | f3:2.6 r:.4 | ppp < f3:1.5 e3 | f3:2.6 r:.4 | ppp < a3:1.5 g3 | > bb3 a3:1.1 r:.4 | ppp < a3:1.5 g3 | f3:2.6 r:.4 | ppp < g3:1.5 a3 | > g3 f3~ | f3:2.5 r:.5"), 4)  # fmt: skip

    # 15-25: a corridor
    deep("basses_pizz", 15, ONE, 0.38)
    p("harp", "p " + bars(["r:3", "r:1.5 a4:.5 d5 f5", "r:3", "r:1.5 c5:.5 f5 a5", "r:3", "r:3", "r:3", "r:1.5 a4:.5 d5 f5", "r:3", "r:3", "r:1.5 d5:.5 a4 f4"]), 15, level=0.32)  # fmt: skip
    p("violas", legato("ppp < d4:1.5 c4 | a3:2.6 r:.4 | ppp < d4:1.5 c4 | a3:2.6 r:.4 | ppp < c4:1.5 c#4 | > d4:2.6 r:.4 | ppp < d4:1.5 c4 | a3:2.6 r:.4 | ppp < c4:3 | > c#4:1.5 a3~ | a3:2.5 r:.5"), 15)  # fmt: skip
    p("cellos", legato("ppp < f3:1.5 g3 | d3:2.6 r:.4 | ppp < f3:1.5 g3 | f3:2.6 r:.4 | ppp < a3:1.5 e3 | > g3 f3:1.1 r:.4 | ppp < f3:1.5 g3 | d3:2.6 r:.4 | ppp < e3:1.5 f3 | > e3 d3~ | d3:2.5 r:.5"), 15)  # fmt: skip
    p(
        "oboe",
        "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1.5 p (a4:.5 g4 f4 | > e4:1.4) r:1.6 | r:3 | r:3",
        15,
        level=0.28,
    )

    # 26-36: a funeral
    lute("harpsichord", 26, ONE[:-1], 0.4, "mp")
    deep("basses_pizz", 26, ONE, 0.44, "mp")
    p("violins", legato("pp < f4:1.5 e4 | d4:2.6 r:.4 | pp < f4:1.5 e4 | f4:2.6 r:.4 | p < a4:1.5 g4 | > g4 f4:1.1 r:.4 | pp < f4:1.5 e4 | > d4:2.6 r:.4 | pp < e4:1.5 f4 | > c#4 d4~ | d4:2.5 r:.5"), 26)  # fmt: skip
    p("violas", legato("pp < a3:1.5 c4 | a3:2.6 r:.4 | pp < a3:1.5 c4 | c4:2.6 r:.4 | p < c4:1.5 c#4 | > d4:2.6 r:.4 | pp < d4:1.5 c4 | > a3:2.6 r:.4 | pp < c4:3 | > g3:1.5 f3~ | f3:2.5 r:.5"), 26)  # fmt: skip
    p("cellos", legato("pp < d3:1.5 g3 | f3:2.6 r:.4 | pp < d3:1.5 g3 | a3:2.6 r:.4 | p < f3:1.5 e3 | > d3:2.6 r:.4 | pp < d3:1.5 c3 | > f3:2.6 r:.4 | pp < g3:1.5 f3 | > e3 d3~ | d3:2.5 r:.5"), 26)  # fmt: skip
    p("bassoon", legato("pp < d3:1.5 c3 | d3:2.6 r:.4 | pp < d3:1.5 c3 | f2:2.6 r:.4 | p < f2:1.5 a2 | > g2 d3:1.1 r:.4 | pp < d3:1.5 c3 | > d3:2.6 r:.4 | pp < c3:1.5 f2 | > a2 d3~ | d3:2.5 r:.5"), 26, level=0.4)  # fmt: skip
    p(
        "horn",
        legato(
            "ppp < a3:1.5 g3 | a3:2.6 r:.4 | pp < c4:1.5 a3 | > bb3 a3:1.1 r:.4 | ppp < a3:1.5 g3 | > a3:2.6 r:.4"
        ),
        28,
    )
    p("harpsichord", "mp [d3 a3 d4 f4]!:2.5 r:.5", 36, level=0.42)

    # 37-40: the bunch of flowers
    s.beat("tom_low", "x..x.x", 37, 3, level=0.15)
    p("harp", "p r:1.5 a4:.5 d5 f5 | r:3 | r:1.5 a4:.5 c#5 e5 | pp [d4 a4 d5]!:3", 37, level=0.34)
    p("cellos", legato("ppp < [d3 a3]:3~ | [d3 a3] | > e3 | d3:2.6 r:.4"), 37)
    p("violas", legato("ppp < f3:3 | g3~ | > g3 | f3:2.6 r:.4"), 37)
    p("bells", "pp d4:3", 37, level=0.16)

    s.trim |= {"harpsichord": -8, "harp": -5, "oboe": -7, "bassoon": -5, "violins": -3, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "bells": -8}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (14, 1), (15, 1.1), (25, 1.1), (26, 0.78), (36, 0.76), (37, 1.1), (40, 1.1)])
