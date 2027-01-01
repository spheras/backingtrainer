"""Aloha ʻOe: who leaves looks at the island from the boat. In the verses there is a guitar on the beach; in the refrain, that was written for a choir, the sea comes
in. The second refrain is an octave higher, as the one who wrote it put it on the piano: the island is already far, and is seen whole.

Who plays, and why. Guitar: with the same figure as the left hand of the first edition; it is the sound of the islands, and the ukulele has no free sound that is good
enough. Violins: they open with the prelude that the piano had. Piano: waves, only when there is sea. Cellos and bassoon: the other voice of the farewell, that in the
refrain answers below. A cymbal with soft sticks, hardly heard: a wave that reaches the sand, before each refrain. Horn and double basses: the last time."""

from bt.band import legato

HALL = 2.2
LOUDNESS = -21
ROUND = (41, 4)
WHY = "It is a farewell that nobody wants to finish: a verse, and everybody again in the refrain. The two bars after the last note are for the last time only."
CODA = "ours"

# Each half bar, as in the left hand of the first edition
H = {
    "G": "g2:.5 d3 [g3 b3] d3",
    "C": "c3:.5 g3 [c4 e4] g3",
    "A": "a2:.5 e3 [g3 c4] e3",
    "D": "d3:.5 a3 [c4 f#4] a3",
    "g": "d3:.5 g3 [b3 d4] g3",
}
W = {
    "G": "g2:.5 d3 g3 b3 d4 b3 g3 d3",
    "C": "c3:.5 g3 c4 e4 g4 e4 c4 g3",
    "D": "d3:.5 a3 c4 f#4 a4 f#4 c4 a3",
}
PRELUDE = "GG AA gD GG".split()
VERSE = "GC GG DD DD GC GG CD GG".split()
REFRAIN = "C G D G C G D G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def guitar(at, what, level, dyn="p"):
        p("guitar", f"{dyn} " + bars(" ".join(H[x] for x in b) for b in what), at, level=level)

    def sea(at, level, dyn="p"):
        p("piano", f"{dyn} " + bars(W[x] for x in REFRAIN), at, level=level)
        s.beat("cymbal_swell", "..x.", at - 1, 1, level=0.3)

    # 0-4: the prelude
    p("guitar", "r:2 p d3:.5 a3 [c4 f#4] a3", 0, level=0.42)
    guitar(1, PRELUDE, 0.46)
    p("violins", "r:3 ppp < (d5:1 | pp g5:1.5 > d5:.5 b4 g4 a4 b4 | < d5:1 > c5:1 g4:.5 f#4 g4 a4 | < b4:1.5 > d5:.5 b4 g4 a4 f#4 | g4:1.8) r:2.2", 0)  # fmt: skip
    p("cellos", legato("r:4 | ppp < b2:4 | pp a2 | > d3 | g2:2.4 r:1.6"), 0)

    # 5-12: the beach
    guitar(5, VERSE, 0.5)
    p("cellos", legato("ppp < g2:2 c3 | > b2:3.6 r:.4 | ppp < a2:4 | > d3:3.6 r:.4 | ppp < g2:2 c3 | > b2:3.6 r:.4 | ppp < c3:2 d3 | > g2:3.2 r:.8"), 5)  # fmt: skip

    # 13-20: the sea comes in
    guitar(13, [x * 2 for x in REFRAIN], 0.4)
    sea(13, 0.44)
    p(
        "violas",
        legato("ppp < g3:4 | pp b3 | > c4 | b3:3.6 r:.4 | ppp < g3:4 | pp b3 | > c4 | b3:3.4 r:.6"),
        13,
    )
    p(
        "cellos",
        legato("ppp < e3:4 | pp d3 | > a2 | g2:3.6 r:.4 | ppp < e3:4 | pp d3 | > a2 | g2:3.4 r:.6"),
        13,
    )
    p("bassoon", legato("r:2 ppp < e3:1 f#3 | pp > g3:3.6 r:.4 | r:2 ppp < a2:1 c3 | pp > d3:3.6 r:.4 | r:2 ppp < e3:1 f#3 | pp > g3:3.6 r:.4 | ppp < f#3:2 > d3:2~ | d3:3.4 r:.6"), 13)  # fmt: skip

    # 21-24: the prelude, lower: the boat has turned
    guitar(21, PRELUDE, 0.46)
    p("cellos", "r:3 ppp < (d3:1 | pp g3:1.5 > d3:.5 b2 g2 a2 b2 | < d3:1 > c3:1 g2:.5 f#2 g2 a2 | < b2:1.5 > d3:.5 b2 g2 a2 f#2 | g2:1.8) r:2.2", 20, level=0.66)  # fmt: skip

    # 25-32: the second verse
    guitar(25, VERSE, 0.46)
    p("basses_pizz", "p " + bars(["g2:2 c3", "g2:2 r", "d2:2 r", "d2:2 r", "g2:2 c3", "g2:2 r", "c3:2 d3", "g2:2 r"]), 25, level=0.34)  # fmt: skip
    p("violas", legato("ppp < b3:2 c4 | > b3:3.6 r:.4 | ppp < c4:4 | > a3:3.6 r:.4 | ppp < b3:2 c4 | > b3:3.6 r:.4 | ppp < c4:4 | > b3:3.2 r:.8"), 25)  # fmt: skip
    p("bassoon", legato("ppp < d3:2 e3 | > g3:2 d3:1.6 r:.4 | ppp < f#3:2 d3 | > a3:2 f#3:1.6 r:.4 | ppp < d3:2 e3 | > g3:2 d3:1.6 r:.4 | ppp < e3:2 f#3 | > g3:3.2 r:.8"), 25)  # fmt: skip

    # 33-40: the whole island
    guitar(33, [x * 2 for x in REFRAIN], 0.42)
    sea(33, 0.5, "mp")
    p("violins", legato("pp < g4:4 | p b4 | > a4 | b4:3.6 r:.4 | pp < g4:4 | p b4 | > a4 | g4:3.6 r:.4"), 33)
    p("violas", legato("pp < e4:4 | p d4 | > c4 | d4:3.6 r:.4 | pp < e4:4 | p d4 | > c4 | b3:3.6 r:.4"), 33)
    p("cellos", legato("pp < c3:2 e3:1 f#3 | p > g3:4 | < a3:2 f#3 | > d3:3.6 r:.4 | pp < c3:2 e3:1 f#3 | p > g3:4 | < f#3:2 d3 | > g2:3.6 r:.4"), 33)  # fmt: skip
    p(
        "basses",
        legato("ppp < c3:4 | pp g2 | > d2 | g2:3.6 r:.4 | ppp < c3:4 | pp g2 | > d2 | g2:3.6 r:.4"),
        33,
    )
    p("horn", legato("ppp < c4:4 | pp b3 | > a3 | b3:3.6 r:.4 | ppp < c4:4 | pp d4 | > c4 | b3:3.6 r:.4"), 33)

    # 41-42: one wave more
    p("piano", "p > c3:.5 g3 c4 e4 eb4:2 | pp [g2 d3 g3 b3 d4]!:4", 41, level=0.42)
    p("guitar", "p r:4 | [g3 b3 d4]!:4", 41, level=0.34)
    p("violins", "ppp < g4:4 | > g4:3.4 r:.6", 41)

    s.trim |= {"violins": -5, "violas": -3, "cellos": -2, "basses": -3, "basses_pizz": -4, "bassoon": -5, "horn": -5, "guitar": -7}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.9), (5, 0.95), (12, 0.95), (13, 0.7), (20, 0.72), (21, 1), (24, 1), (25, 0.85), (32, 0.8), (33, 0.58), (40, 0.6), (41, 0.95), (42, 0.95)])  # fmt: skip
