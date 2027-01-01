"""Im Märzen der Bauer: in March the farmer harnesses the horses. First the field is empty and there is only the plough; then everybody comes out, the women with the seed and
the children behind; and at the end one can see it green already.

Who plays, and why. Bassoon and plucked cellos: the horses, at their pace. Harp: the drops of a morning that is still cold. Plucked violins and violas: the seed, a handful at a
time. Oboe: a bird on the furrow. Horns: the hills. Violins, violas and cellos: the field when it is green. Sleigh bells, hardly touched: the harness."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.5
ROUND = (52, 4)
WHY = "It is a song of work, and the field comes back every year. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}
A = "G Am D7 G G Am D7 G".split()
B = "D7 G D7 G G Am D7 G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def low(inst, at, what, level, dyn="p"):
        d = {"d3": "d2"} if "basses" in inst else {}
        p(inst, f"{dyn} " + bars(f"{d.get(V[c][0], V[c][0])}:1. r:2" for c in what), at, level=level)

    def up(inst, at, what, level, dyn="p"):
        p(inst, f"{dyn} " + bars(f"r:1 {V[c][2]}:.5. r {V[c][2]}. r" for c in what), at, level=level)

    def seed(inst, at, what, level, dyn="p"):
        out = []
        for c in what:
            x, y, z = V[c][2][1:-1].split()
            out.append(f"{z}:.5. {y}. {z}. {y}. {z}. {y}.")
        p(inst, f"{dyn} " + bars(out), at, level=level)

    # 0-3: the field is empty
    p("bassoon", "p g2:1. d3. d3. | c3. g2. g2. | g2. d3. d3. | > d3. a2. r", 0, level=0.44)
    p("harp", "r:3 | r:3 | r:1 p d4:.5 g4 b4 d5 | > [f#3 a3 c4 f#4]!:2 r:1", 0, level=0.4)

    # 4-11: the plough
    low("bassoon", 4, A, 0.42)
    low("cellos_pizz", 4, A, 0.42)
    up("harp", 4, A, 0.42)
    s.beat("sleigh_bells", "..o.o.", 4, 7, level=0.12)

    # 12-19: a bird on the furrow
    low("cellos_pizz", 12, B, 0.44)
    up("violas_pizz", 12, B, 0.4)
    p("oboe", "p < (f#4:1 a4 > f#4:.9) r:.1 | r:3 | p < (f#4:1 a4 > f#4:.9) r:.1 | r:3", 12, level=0.34)
    p("harp", "r:3 | r:3 | r:3 | r:1 p d4:.5 g4 b4 d5 | p g3:.5 b3 d4 g4 d4 b3 | a3 c4 e4 a4 e4 c4 | f#3 a3 c4 f#4 c4 a3 | [g3 b3 d4]!:2 r:1", 12, level=0.38)  # fmt: skip

    # 20-27: the seed
    low("cellos_pizz", 20, A, 0.44)
    low("basses_pizz", 20, A, 0.4)
    seed("violas_pizz", 20, A, 0.38)
    p("violins_pizz", "p " + bars(f"{'[b3 d4]' if c == 'G' else '[c4 e4]' if c == 'Am' else '[a3 c4]'}:.5. r:2.5" for c in A), 20, level=0.34)  # fmt: skip
    s.beat("sleigh_bells", "..o.o.", 20, 8, level=0.12)

    # 28-35: the hills
    low("basses_pizz", 28, B, 0.4)
    p("harp", "p " + bars({"G": "g2:.5 d3 g3 b3 d4 b3", "Am": "a2:.5 e3 a3 c4 e4 c4", "D7": "d3:.5 a3 c4 f#4 c4 a3"}[c] for c in B), 28, level=0.4)  # fmt: skip
    p(
        "horn",
        legato("ppp < d4:3~ | d4 | pp d4~ | > d4:2.6 r:.4 | ppp < b3:3 | c4 | pp > a3 | b3:2.6 r:.4"),
        28,
    )
    p(
        "cellos",
        legato("ppp < f#3:3 | g3 | pp a3 | > g3:2.6 r:.4 | ppp < g3:3 | e3 | pp > d3 | g3:2.6 r:.4"),
        28,
    )
    p("violas", legato("ppp < a3:3 | b3 | pp c4 | > b3:2.6 r:.4 | ppp < d4:3 | c4~ | pp > c4 | b3:2.6 r:.4"), 28)  # fmt: skip

    # 36-51: it is green already
    for at, what in ((36, A), (44, B[:-1])):
        low("piano", at, what, 0.5, "mp")
        up("piano", at, what, 0.4, "mp")
        low("basses_pizz", at, what, 0.46, "mp")
        seed("violas_pizz", at, what, 0.32)
    p("violins", legato("p < d4:3 | e4 | mp > c4 | b3:2.6 r:.4 | p < d4:3 | e4 | mp > c4 | b3:2.6 r:.4 | p < f#4:3 | g4 | mp a4 | > g4:2.6 r:.4 | p < d4:3 | e4 | mp > c4 | b3:2.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("p < g3:3 | e3 | mp > d3 | g3:2.6 r:.4 | p < g3:3 | e3 | mp > d3 | g3:2.6 r:.4 | p < d3:3 | g3 | mp f#3 | > g3:2.6 r:.4 | p < g3:3 | e3 | mp > d3 | g2:2.6 r:.4"), 36)  # fmt: skip
    p("horn", legato("pp < d4:3~ | d4 | p d4~ | > d4:2.6 r:.4 | pp < b3:3 | c4 | p > a3 | b3:2.6 r:.4"), 44)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.48)
    s.beat("sleigh_bells", "x.o.o.", 36, 15, level=0.12)

    # 52-55: the horses go home
    p("bassoon", "p c3:1. g2. g2. | g2. d3. d3. | > d3. a2. a2. | g2. r:2", 52, level=0.4)
    p(
        "harp",
        "r:1 p e4:.5 g4 c5 e5 | r:1 d4:.5 g4 b4 d5 | > [f#3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        52,
        level=0.38,
    )

    s.trim |= {"harp": -3, "bassoon_short": -7, "oboe": -7, "violins": -3, "violins_pizz": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "sleigh_bells": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.1), (19, 1.1), (20, 1.15), (27, 1.1), (28, 1.2), (35, 1.15), (36, 0.66), (51, 0.64), (52, 1), (55, 1)])  # fmt: skip
