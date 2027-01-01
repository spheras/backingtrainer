"""Der Mai ist gekommen: May has come, the trees are in leaf, and whoever wants to stay at home with their worries may do so. The one who sings has already shut the door. Morning,
midday with company on the road, and the whole valley from the last bend.

Who plays, and why. Guitar: everybody who walked those roads in those years had one on their back. Clarinet: a cuckoo, more or less. Plucked strings: boots that are not tired yet.
Bassoon: a friend. Piano, violins, violas and cellos: the valley. Horns: the hunting horn, and the post coach that overtakes them. Triangle: a cowbell far away."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -20.0
ROUND = (52, 4)
WHY = "It is a song for walking, and the road does not end. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
}
ONE = "D G/D A7 D D G/D A7 D A E7 E/A A/A7 D G/D A7 D".split()
MIX = {
    "G/D": ("g2", "[f#3 a3 d4]", "[f#3 a3 d4]"),
    "E/A": ("e3", "[e3 a3 c#4]", "[g#3 b3 d4]"),
    "A/A7": ("a2", "[e3 a3 c#4]", "[g3 a3 c#4]"),
}


def write(s, _):
    p = s.play
    bars = " | ".join

    def three(c):
        return MIX.get(c) or (V[c][0], V[c][2], V[c][2])

    def low(inst, at, what, level, dyn="p"):
        d = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        p(inst, f"{dyn} " + bars(f"{d.get(three(c)[0], three(c)[0])}:1. r:2" for c in what), at, level=level)

    def up(inst, at, what, level, dyn="p", quick=False):
        one = "r:1 {1}:.5. {1}. {2}. r" if quick else "r:1 {1}:.5. r {2}. r"
        p(inst, f"{dyn} " + bars(one.format(*three(c)) for c in what), at, level=level)

    # 0-3: the door shuts
    low("guitar", 0, ["D", "G", "D"], 0.48)
    up("guitar", 0, ["D", "G", "D"], 0.38)
    p("guitar", "p [a2 e3 g3 c#4]!:2 r:1", 3, level=0.46)
    p("horn", legato("ppp < a3:1 d4:2 | > d4:3~ | d4:2.6 r:.4"), 0)

    # 4-19: morning
    low("guitar", 4, ONE, 0.46)
    up("guitar", 4, ONE, 0.36)
    low("basses_pizz", 12, ONE[8:], 0.4)
    p(
        "clarinet",
        "r:3 | r:3 | r:3 | r:1 p (a4:.5 > f#4:.9) r:.6 | r:3 | r:3 | r:3 | r:1 p (a4:.5 > f#4:.9) r:.6",
        4,
        level=0.3,
    )
    p("cellos", legato("ppp < e3:3 | pp d3 | > e3:1 a3:2 | a3:2 g3:.6 r:.4 | ppp < f#3:3 | pp > g3:1 f#3:2 | e3:3 | d3:2.6 r:.4"), 12)  # fmt: skip

    # 20-35: company on the road
    low("cellos_pizz", 20, ONE, 0.44)
    up("violas_pizz", 20, ONE, 0.4, quick=True)
    low("basses_pizz", 20, ONE, 0.38)
    p("bassoon", "r:3 | r:3 | p < (c#3:1 e3 > g3:.9) r:.1 | p f#3:.5. d3. a2. r d3. r | r:3 | r:3 | p < (c#3:1 e3 > g3:.9) r:.1 | p f#3:.5. d3. a2. r d3. r", 20, level=0.34)  # fmt: skip
    p("horn", legato("ppp < c#4:3 | pp b3 | > d4:1 c#4:2 | c#4:2.6 r:.4 | ppp < d4:3~ | pp d4 | > c#4 | d4:2.6 r:.4"), 28)  # fmt: skip
    s.beat("triangle", "x.....", 28, 7, level=0.12)

    # 36-51: the whole valley
    low("piano", 36, ONE[:-1], 0.5, "mp")
    up("piano", 36, ONE[:-1], 0.38, "mp")
    low("basses_pizz", 36, ONE[:-1], 0.46, "mp")
    up("violas_pizz", 36, ONE[:8], 0.32)
    p("violins", legato("p < d4:3 | g4:1 f#4:2 | mp > e4:3 | d4:2.6 r:.4 | p < d4:3 | g4:1 f#4:2 | mp > e4:3 | d4:2.6 r:.4 | p < c#4:3 | e4 | mp g#4:1 a4:2 | > c#5:2 a4:.6 r:.4 | p < d4:3 | g4:1 f#4:2 | mp > e4:3 | d4:2.6 r:.4"), 36)  # fmt: skip
    p(
        "violas",
        legato(
            "p < a3:3 | d4 | mp > e4:1 c#4:2 | c#4:2.6 r:.4 | p < a3:3 | b3:1 a3:2 | mp > c#4:3 | a3:2.6 r:.4"
        ),
        44,
    )
    p("cellos", legato("p < f#3:3 | d3 | mp > g3 | f#3:2.6 r:.4 | p < f#3:3 | d3 | mp > g3 | f#3:2.6 r:.4 | p < a3:3 | g#3 | mp > b3:1 a3:2 | e3:2 g3:.6 r:.4 | p < f#3:3 | d3 | mp > g3 | d3:2.6 r:.4"), 36)  # fmt: skip
    p(
        "horn",
        legato("pp < e3:3 | p g#3 | > b3:1 a3:2 | a3:2.6 r:.4 | pp < d4:3~ | p d4 | > c#4 | a3:2.6 r:.4"),
        44,
    )
    p("piano", "mp [d3 a3 d4 f#4]!:2.5 r:.5", 51, level=0.48)
    s.beat("triangle", "x..o..", 36, 15, level=0.12)

    # 52-55: the last bend
    p("guitar", "p g2:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r | d3:1 [f#3 a3 d4]:.5. r [f#3 a3 d4]. r | > a2:1 [g3 a3 c#4]:.5. r [g3 a3 c#4]. r | pp [d3 a3 d4 f#4]!:2.5 r:.5", 52, level=0.46)  # fmt: skip
    p("clarinet", "r:3 | r:1 p (a4:.5 > f#4:.9) r:.6 | r:3 | r:3", 52, level=0.28)
    p("horn", legato("ppp < d4:3~ | d4 | > c#4 | d4:2.6 r:.4"), 52)

    s.trim |= {"guitar": -11, "clarinet": -5, "bassoon": -5, "bassoon_short": -7, "violins": -3, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (19, 0.95), (20, 1.15), (35, 1.1), (36, 0.66), (51, 0.64), (52, 1), (55, 1)])
