"""Ännchen von Tharau: somebody promises to love somebody else in health and in sickness, and the promise lasts for a whole life. So it is a life: they are young, and there is a
ball; there are hard years; and at the end they are two old people who dance in the kitchen.

Who plays, and why. Piano: the parlour where it was sung. Plucked strings: the ball. Oboe: Ännchen. Cellos: who promises. Violins and violas: the years, that carry them.
Bassoon and horn: the hard ones, that sound below. Harp: the last dance. Double basses, plucked: the turn of the waltz."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21.0
ROUND = (52, 4)
WHY = "It is a song of many verses, for a whole life. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Bb": ("bb2", "[f3 bb3 d4]", "bb2:.5 f3 bb3 d4 bb3 f3"),
    "F": ("f2", "[f3 a3 c4]", "f2:.5 c3 f3 a3 f3 c3"),
    "F7": ("f2", "[eb3 a3 c4]", "f2:.5 c3 eb3 a3 eb3 c3"),
    "C7": ("c3", "[e3 bb3 c4]", "c3:.5 g3 bb3 e4 bb3 g3"),
    "Eb": ("eb3", "[g3 bb3 eb4]", "eb3:.5 g3 bb3 eb4 bb3 g3"),
}
A = "Bb Bb F7 Bb F F C7 F".split()
B = "F F F F7 Bb Eb * Bb".split()
TURN = "bb2:1 [eb3 a3 c4]:.5. r [eb3 a3 c4]. r"


def write(s, _):
    p = s.play
    bars = " | ".join

    def waltz(inst, at, what, level, dyn="p", first=True):
        out = []
        for c in what:
            t = TURN if c == "*" else f"{V[c][0]}:1 {V[c][1]}:.5. r {V[c][1]}. r"
            out.append(t if first else "r:1 " + t.split(" ", 1)[1])
        p(inst, f"{dyn} " + bars(out), at, level=level)

    def feet(inst, at, what, level, dyn="p"):
        low = {"c3": "c2", "eb3": "eb2"} if "basses" in inst else {}
        p(inst, f"{dyn} " + bars(f"{low.get(n, n)}:1. r:2" for n in ("bb2" if c == "*" else V[c][0] for c in what)), at, level=level)  # fmt: skip

    def flow(inst, at, what, level, dyn="p"):
        p(
            inst,
            f"{dyn} " + bars("bb2:.5 f3 a3 c4 eb4 c4" if c == "*" else V[c][2] for c in what),
            at,
            level=level,
        )

    # 0-3: the parlour
    p("piano", "p bb2:.5 f3 bb3 d4 f4 d4 | eb3 g3 bb3 eb4 g4 eb4 | bb2 f3 bb3 d4 bb3 f3 | > [f2 c3 eb3 a3]!:2.5 r:.5", 0, level=0.46)  # fmt: skip

    # 4-19: they are young
    waltz("piano", 4, A + A, 0.44)
    feet("basses_pizz", 12, A, 0.38)
    p(
        "cellos",
        legato("ppp < d3:3 | f3 | pp > eb3 | d3:2.6 r:.4 | ppp < c3:3 | f3 | pp > e3 | f3:2.6 r:.4"),
        12,
    )
    p(
        "violas",
        legato("ppp < bb3:3~ | bb3 | pp > a3 | bb3:2.6 r:.4 | ppp < a3:3 | c4 | pp > bb3 | a3:2.6 r:.4"),
        12,
    )

    # 20-27: the ball
    feet("cellos_pizz", 20, B, 0.42)
    waltz("violas_pizz", 20, B, 0.4, first=False)
    feet("basses_pizz", 20, B, 0.38)
    p("oboe", "r:3 | r:3 | r:3 | p (a4:.5 g4 f4 g4 > a4:.9) r:.1 | r:3 | r:3 | r:3 | r:2 p (d5:.5 > f4:.4) r:.1", 20, level=0.32)  # fmt: skip

    # 28-43: the hard years
    flow("piano", 28, A + A, 0.44)
    p("bassoon", legato("pp < bb2:3 | d3 | p > f2 | bb2:2.6 r:.4 | pp < f2:3 | a2 | p > c3 | f2:2.6 r:.4"), 28, level=0.38)  # fmt: skip
    p("cellos", legato("ppp < f3:3 | d3 | pp > eb3 | d3:2.6 r:.4 | ppp < f3:3~ | f3 | pp > e3 | f3:2.6 r:.4 | ppp < d3:3 | f3 | pp > eb3 | d3:2.6 r:.4 | ppp < c3:3 | f3 | pp > e3 | f3:2.6 r:.4"), 28)  # fmt: skip
    p("violas", legato("ppp < d4:3~ | d4 | pp > c4 | bb3:2.6 r:.4 | ppp < c4:3~ | c4 | pp > bb3 | a3:2.6 r:.4 | ppp < d4:3~ | d4 | pp > c4 | bb3:2.6 r:.4 | ppp < c4:3~ | c4 | pp > bb3 | a3:2.6 r:.4"), 28)  # fmt: skip
    p(
        "violins",
        legato("ppp < f4:3~ | f4 | pp > eb4 | d4:2.6 r:.4 | ppp < f4:3~ | f4 | pp > e4 | c4:2.6 r:.4"),
        36,
    )
    p(
        "horn",
        legato("ppp < bb3:3~ | bb3 | pp > a3 | bb3:2.6 r:.4 | ppp < a3:3 | c4 | pp > bb3 | a3:2.6 r:.4"),
        36,
    )

    # 44-51: a whole life
    waltz("piano", 44, B[:-1], 0.48, "mp")
    feet("basses_pizz", 44, B[:-1], 0.44, "mp")
    p("violins", legato("p < c4:3 | f4~ | mp f4 | > eb4:2.6 r:.4 | p < f4:3 | mp g4 | > f4:1 eb4:2 | d4:2.6 r:.4"), 44)  # fmt: skip
    p("violas", legato("p < a3:3 | c4~ | mp c4~ | > c4:2.6 r:.4 | p < d4:3 | mp eb4 | > d4:1 c4:2 | bb3:2.6 r:.4"), 44)  # fmt: skip
    p("cellos", legato("p < f3:3~ | f3 | mp f3 | > a3:2.6 r:.4 | p < bb3:3~ | mp bb3 | > bb3:1 f3:2 | bb2:2.6 r:.4"), 44)  # fmt: skip
    p("horn", legato("pp < a3:3~ | a3 | p a3 | > a3:2.6 r:.4 | pp < bb3:3~ | p bb3~ | > bb3:1 a3:2 | bb3:2.6 r:.4"), 44)  # fmt: skip
    p("piano", "mp [bb2 f3 bb3 d4]!:2.5 r:.5", 51, level=0.46)

    # 52-55: in the kitchen
    p("harp", "p eb3:.5 g3 bb3 eb4 g4 eb4 | bb2 f3 bb3 d4 f4 d4 | > [f2 c3 eb3 a3]!:3 | pp [bb2 f3 bb3 d4]!:3", 52, level=0.42)  # fmt: skip
    p("oboe", "p < (g4:1 bb4 > eb4 | d4:2.5) r:.5 | r:3 | r:3", 52, level=0.28)
    p("cellos", legato("ppp < g3:3 | f3 | > eb3 | d3:2.6 r:.4"), 52)

    s.trim |= {"harp": -3, "oboe": -7, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.95), (19, 0.85), (20, 1.15), (27, 1.15), (28, 0.78), (43, 0.72), (44, 0.62), (51, 0.6), (52, 1), (55, 1)])  # fmt: skip
