"""The Irish Washerwoman: a jig that everybody has danced without knowing what it is called. Water, soap and wood: first one pair of hands, then the whole washing place; and in the end
nobody is washing anything, and the sheets dance by themselves on the line.

Who plays, and why. Frame drum: the wooden paddle on the clothes. Harp: the water. Plucked strings: drops. Solo violin with open strings: the neighbour who brought something
better than soap. Bassoon: the mayor's trousers. Piano: the washing place, full. Violins, violas and cellos: the sheets in the wind."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -19.0
ROUND = (68, 4)
WHY = "It is a jig, and there is always more washing. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D7/A": ("a2", "d3", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def feet(inst, a, b, level, dyn="p"):
        d = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        out = []
        for x, y in song[a:b]:
            n = V[x][0], V[y][0] if y != x else V[x][1]
            out.append(" ".join(f"{d.get(k, k)}:1. r:.5" for k in n))
        p(inst, f"{dyn} " + bars(out), a, level=level)

    def trot(inst, a, b, level, dyn="p", quick=False):
        one = "r:.5 {0}. {0}." if quick else "r:1 {0}:.5."
        p(inst, f"{dyn} " + bars(" ".join(one.format(V[k][2]) for k in h) for h in song[a:b]), a, level=level)

    # 0-3: one pair of hands
    s.beat("frame_drum", "x..x.x", 0, 3, level=0.18)
    p(
        "harp",
        "p g2:.5 d3 g3 b3:1.5 | c3:.5 g3 c4 e4:1.5 | g2:.5 d3 g3 b3:1.5 | > [d3 a3 c4 f#4]!:1.5 r",
        0,
        level=0.46,
    )

    # 4-19: drops
    feet("harp", 4, 20, 0.42)
    trot("harp", 4, 20, 0.36)
    feet("cellos_pizz", 12, 20, 0.42)
    trot("violas_pizz", 12, 20, 0.36)
    s.beat("frame_drum", "x..x.x", 4, 15, level=0.16)

    # 20-35: something better than soap
    feet("cellos_pizz", 20, 36, 0.42)
    feet("basses_pizz", 20, 36, 0.38)
    trot("violas_pizz", 20, 36, 0.38, quick=True)
    p("violin", "p < ([d4 g4]:3 | [d4 g4]:2.6) r:.4 | p < ([d4 a4]:3 | > [d4 a4]:2.6) r:.4 | p < ([e4 g4]:1.5 [d4 g4] | > [d4 f#4] [d4 g4]:1.1) r:.4 | p < ([e4 g4]:1.5 [d4 f#4] | > [d4 g4]:2.6) r:.4", 28, level=0.34)  # fmt: skip
    s.beat("frame_drum", "x..x.x", 20, 15, level=0.16)

    # 36-51: the mayor's trousers
    feet("bassoon", 36, 52, 0.31)
    trot("violas_pizz", 36, 52, 0.38)
    p("harp", "p " + bars({"G": "g3:.5 b3 d4 g4 d4 b3", "Am": "a3:.5 c4 e4 a4 e4 c4", "D7": "f#3:.5 a3 c4 f#4 c4 a3", "CD7": "g3:.5 c4 e4 f#3 a3 d4"}[x if x == y else x + y] for x, y in song[44:52]), 44, level=0.38)  # fmt: skip
    feet("basses_pizz", 44, 52, 0.38)
    s.beat("tambourine", "x..o..", 44, 7, level=0.14)

    # 52-67: the sheets dance by themselves
    feet("piano", 52, 67, 0.48, "mp")
    trot("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    trot("violas_pizz", 52, 60, 0.32, quick=True)
    p("violins", legato("p < d4:3 | g4 | mp > f#4~ | f#4:2.6 r:.4 | p < e4:1.5 d4 | mp a4 g4 | > e4 f#4 | d4:2.6 r:.4 | p < b4:3~ | b4 | mp > a4~ | a4:2.6 r:.4 | p < c5:1.5 b4 | mp a4 b4 | > e4 f#4 | g4:2 r:1"), 52)  # fmt: skip
    p(
        "violas",
        legato("p < d4:3~ | d4 | mp > c4~ | c4:2.6 r:.4 | p < e4:1.5 d4 | mp c4 d4 | > c4:3 | b3:2 r:1"),
        60,
    )
    p("cellos", legato("p < g3:3~ | g3 | mp > a3~ | a3:2.6 r:.4 | p < g3:1.5 b3 | mp a3 g3 | > g3 d3 | g3:2.6 r:.4 | p < g3:3~ | g3 | mp > a3~ | a3:2.6 r:.4 | p < g3:1.5 b3 | mp a3 g3 | > g3 d3 | g2:2 r:1"), 52)  # fmt: skip
    p("piano", "mp [g2 d3 g3 b3]!:2 r:1", 67, level=0.46)
    s.beat("frame_drum", "x..x.x", 52, 15, level=0.18)
    s.beat("tambourine", "x..o..", 52, 15, level=0.16)

    # 68-71: the water, again
    p(
        "harp",
        "p c3:.5 g3 c4 e4 g4 c5 | g2 d3 g3 b3 d4 g4 | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        68,
        level=0.42,
    )
    s.beat("frame_drum", "x..x.x", 68, 2, level=0.14)

    s.trim |= {"harp": -4, "violin": -5, "violins": -2, "violas": 0, "cellos": 2, "bassoon_short": -8, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (19, 1), (20, 1.1), (35, 1.05), (36, 1.1), (51, 1), (52, 0.66), (67, 0.64), (68, 1), (71, 1)])  # fmt: skip
