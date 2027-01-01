"""Over the Waves: a bandstand by a river, on a Sunday, and couples that turn slowly. The water is always there, under everything. What the band says of its own is
the wave: three notes that go up and three that come down, that the piano leaves where the tune holds its note.

Who plays, and why. Piano and violins: it is a waltz for the salon, by a violinist who earned his bread at dances, and those two were enough for a dance. Guitar: in
Mexico there is no serenade without one, and it is the one that begins. Clarinet: the soloist of every bandstand. Cellos and violas: they come when the river
grows wide. Horn, triangle, timpani and one cymbal: the last time round, for the great orchestras that made it famous on the other side of the sea."""

from bt.band import legato

HALL = 2.1
LOUDNESS = -20
ROUND = (68, 4)
WHY = "It is a waltz, and whoever dances asks for it again. The tune ends on its own note, and the four bars after it are for the last time only."
CODA = "ours"

C, CG, CE = ("c3", "[g3 c4 e4]"), ("g2", "[g3 c4 e4]"), ("e2", "[g3 c4 e4]")
G, GB, GD, GF = ("g2", "[f3 b3 d4]"), ("b2", "[f3 b3 d4]"), ("d3", "[f3 b3 d4]"), ("f2", "[g3 b3 d4]")
F, FA, D, DA, C7 = ("f2", "[a3 c4 f4]"), ("a2", "[a3 c4 f4]"), ("d3", "[f3 a3 d4]"), ("a2", "[f3 a3 d4]"), ("c3", "[g3 bb3 e4]")  # fmt: skip
ONE = [C, CG, C, CE, C, CG, G, GD, G, GB, GD, G, GF, G, C, CG]
TWO = [C, CG, C, CE, C, C7, F, FA, D, DA, CG, CE, GD, G, C, CG]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f3") else chord

    def waltz(line, at, low, high, level, dyn="p", after=0.72):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{x[0]}:1 r:2" for x in line), at, level=level)
        for inst in high:
            f = above if "violins" in inst else str
            p(
                inst,
                f"{dyn} " + bars(f"r:1 {f(x[1])}:.5 r {f(x[1])} r" for x in line),
                at,
                level=level * after,
            )

    def piano(line, at, level, dyn="p"):
        p("piano", f"{dyn} " + bars(f"{b}:1 {c}:.6 r:.4 {c}:.6 r:.4" for b, c in line), at, level=level)

    def wave(at, up, down, level=0.4, dyn="pp"):
        """Three that go up and three that come down"""
        p("piano", f"{dyn} < {' '.join(n + ':.5' if k == 0 else n for k, n in enumerate(up))} | > {' '.join(down)}", at, level=level)  # fmt: skip

    # 0-3: a guitar, and the river
    waltz([C, F, C], 0, ("guitar",), ("guitar",), 0.5)
    p("guitar", "p g2:.5 b2 d3 f3 g3 b3", 3, level=0.5)
    wave(1, "f4 a4 c5 f5 c5 a4".split(), "g4 c5 e5 g5 e5 c5".split(), 0.4)

    # 4-19: two or three couples
    waltz(ONE, 4, ("guitar",), ("guitar",), 0.52)
    p("basses_pizz", "p " + bars(f"{x[0]}:1 r:2" for x in ONE), 4, level=0.4)
    wave(18, "g4 c5 e5 g5 e5 c5".split(), "e5 c5 g4 e4 c4:1".split(), 0.42)
    p(
        "violins",
        legato("pp < d5:3 | > f5:2.8 r:.2 | r:3 | r | pp < f5:3 | > d5 | < e5:2 f5:1 | > d5:2.8 r:.2"),
        10,
    )

    # 20-35: the piano, and somebody who hums
    piano(TWO, 20, 0.5)
    p("basses_pizz", "p " + bars(f"{x[0]}:1 r:2" for x in TWO), 20, level=0.42)
    p("clarinet", legato("pp < g4:3 | > c5 | < g4 | > e4 | pp < g4 | > e4 | < f4 | > c5:2.8 r:.2 | pp < f4:3 | > a4 | < c5 | > g4 | f4 | > f4 | e4 | c4:1.8 r:1.2"), 20)  # fmt: skip

    # 36-51: the river grows wide
    waltz(ONE, 36, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    p("cellos", legato("ppp < g3:3 | c3 | pp e3 | > g3 | < e3 | > c3 | < d3 | > f3:2.8 r:.2 | pp < b2:3 | > d3 | < f3 | > d3 | < g2 | > d3 | e3 | c3:1.8 r:1.2"), 36)  # fmt: skip
    wave(50, "g4 c5 e5 g5 e5 c5".split(), "e5 c5 g4 e4 c4:1".split(), 0.42)
    p("clarinet", "r:3 | pp < (g4:1 a4 b4 | > d5:2.8) r:.2", 42)
    s.beat("triangle", "x.....", 36, 15, level=0.18)

    # 52-67: everybody turns
    waltz(TWO, 52, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5, "mp")
    piano(TWO, 52, 0.42, "mp")
    p("violins", legato("p < e5:3 | g5 | > e5 | g5 | < e5 | > g5:2 a5:1 | c6:3 | > a5:2.8 r:.2 | p < f5:3 | > d5 | < e5 | c5 | > f5 | > g5 | e5 | c5:2.8 r:.2"), 52)  # fmt: skip
    p("cellos", legato("p < c3:3 | g3 | > e3 | g3 | < g3 | > e3 | < f3 | > a3:2.8 r:.2 | p < d3:3 | > f3 | < g3 | > e3 | d3 | > f3 | e3 | c3:2.8 r:.2"), 52)  # fmt: skip
    p("horn", legato("ppp < e4:3 | > c4 | < e4 | > c4 | < d4 | > c4 | < c4 | > f4:2.8 r:.2 | pp < d4:3 | > d4 | < e4 | > c4 | b3 | > d4 | c4 | c4:2.8 r:.2"), 52)  # fmt: skip
    s.beat("triangle", "x...o.", 52, 15, level=0.24)
    s.beat("bass_drum", "x.....", 52, 15, level=0.14)
    s.beat("crash", "x.....", 60, 1, level=0.09)
    p("timpani", "mp c3:1 r:2", 52, level=0.36)
    p("timpani", "p g2:1 r:2 | g2:1 r g2 | mp c3:1 r:2 | r:3", 64, level=0.38)

    # 68-71: the last wave reaches the bank
    p(
        "piano",
        "p c3:.5 g3 c4 e4 g4 c5 | > e5 c5 g4 e4 c4 g3 | pp c3 g3 c4 e4 g4 c5 | [c3 g3 e4 c5]!:3",
        68,
        level=0.46,
    )
    p("clarinet", "pp < (e4:2 g4:1 | > a4:2 g4:.9) r:.1 | r:3 | r", 68)
    p("basses_pizz", "p c3:1 r:2 | g2:1 r:2 | c3:1 r:2 | p c3:1 r:2", 68, level=0.46)
    p("violins", "r:3 | r | ppp < g4:3~ | > g4:2.8 r:.2", 68)
    p("cellos", "r:3 | r | ppp < e3:3~ | > e3:2.8 r:.2", 68)
    p("guitar", "r:3 | r | r | p r:1 [c4 e4 g4]!:2", 68, level=0.42)

    s.trim |= {
        "violins": -6,
        "clarinet": -5,
        "cellos": -1,
        "horn": -5,
        "basses_pizz": -4,
        "timpani": -3,
        "guitar": -9,
    }
    s.dynamics([(0, 0.95), (35, 0.95), (36, 1.0), (51, 1.0), (52, 0.74), (60, 0.7), (67, 0.74), (68, 0.92)])
