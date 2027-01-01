"""Lavender's Blue: a promise between two children who play at being king and queen. First there is a small court, with its harpsichord; then a dance on tiptoe, all of
plucked strings; and the third time they have grown up, and the promise is true: a piano, and the bows.

Who plays, and why. Harpsichord: the song is of the seventeenth century, and so is the court. Plucked strings: children who dance without making a noise. Glockenspiel, a
few notes: the crown, that is of paper. Bassoon: the chamberlain. Piano, violins, violas and cellos: the third verse. Horn: the real palace, far away."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -21.5
ROUND = (28, 4)
WHY = "It is a nursery song with as many verses as colours. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "[g3 b3 d4]"),
    "G/B": ("b2", "[g3 b3 d4]"),
    "C": ("c3", "[g3 c4 e4]"),
    "Am": ("a2", "[a3 c4 e4]"),
    "D7": ("d3", "[f#3 a3 c4]"),
    "Em": ("e3", "[g3 b3 e4]"),
}
ONE = "G G/B C Am G G/B D7 G".split()
TWO = "G Em C Am G/B Em D7 G".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def minuet(inst, at, what, level, dyn="p"):
        p(inst, f"{dyn} " + bars(f"{V[c][0]}:1 {V[c][1]}:.5. r {V[c][1]}. r" for c in what), at, level=level)

    # 0-3: a small court
    p("harpsichord", "p g3:.5 b3 d4 g4 b4 d5 | c3:.5 g3 c4 e4 g4 e4 | g2:.5 d3 g3 b3 d4 b3 | [d3 a3 c4 f#4]!:2 r:1", 0, level=0.5)  # fmt: skip
    p("bassoon", "r:3 | r | r | r:1 p d3:.5. c3. b2. a2.", 0, level=0.34)

    # 4-11: the king
    minuet("harpsichord", 4, ONE, 0.5)
    p("cellos", legato("ppp < g2:3 | b2 | > c3 | e3:2.6 r:.4 | ppp < d3:3 | b2 | > a2 | g2:2.4 r:.6"), 4)
    p("glockenspiel", "r:1 p g5:.5 b5 d6:1", 11, level=0.24)

    # 12-19: on tiptoe
    cut = {"[g3 b3 d4]": "[b3 d4]", "[g3 c4 e4]": "[c4 e4]", "[a3 c4 e4]": "[c4 e4]", "[f#3 a3 c4]": "[a3 c4]", "[g3 b3 e4]": "[b3 e4]"}  # fmt: skip
    p("cellos_pizz", "p " + bars(f"{V[c][0]}:1. r:2" for c in TWO), 12, level=0.46)
    p("violas_pizz", "p " + bars(f"r:1 {V[c][1]}:.5. r {V[c][1]}. r" for c in TWO), 12, level=0.4)
    p("violins_pizz", "p " + bars(f"r:2 {cut[V[c][1]]}:.5. r" for c in TWO), 12, level=0.36)
    p("bassoon", "r:3 | r:1 p b2:.5. d3. g3. r | r:3 | r:1 p e3:.5. d3. c3. b2. | r:3 | r:1 p e3:.5. f#3. g3. r | r:3 | r:1 p d3:.5. b2. g2. r", 12, level=0.36)  # fmt: skip
    p("glockenspiel", "r:1 p e6:.5 d6 c6:1", 15, level=0.22)
    s.beat("triangle", "..o", 12, 7, level=0.16)

    # 20-27: they have grown up
    flow = {"G": "g2:.5 d3 g3 b3 d4 b3", "Em": "e3:.5 g3 b3 e4 b3 g3", "C": "c3:.5 g3 c4 e4 c4 g3", "Am": "a2:.5 e3 a3 c4 e4 c4", "G/B": "b2:.5 d3 g3 b3 d4 b3", "D7": "d3:.5 a3 c4 f#4 c4 a3"}  # fmt: skip
    p("piano", "mp " + bars(flow[c] for c in TWO), 20, level=0.48)
    p(
        "violins",
        legato("pp < b4:3 | g4 | p c5~ | > c5:2.6 r:.4 | pp < b4:3 | g4 | p > f#4 | g4:2.6 r:.4"),
        20,
    )
    p("violas", legato("pp < d4:3 | b3 | p e4~ | > e4:2.6 r:.4 | pp < d4:3 | e4 | p > c4 | b3:2.6 r:.4"), 20)
    p("cellos", legato("pp < g3:3 | e3 | p g3 | > a3:2.6 r:.4 | pp < g3:3 | e3 | p > d3 | g2:2.6 r:.4"), 20)
    p(
        "horn",
        legato("ppp < d4:3 | b3 | pp c4 | > a3:2.6 r:.4 | ppp < b3:3~ | b3 | pp > a3 | b3:2.6 r:.4"),
        20,
    )
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 e2 c3 a2 b2 e2 d2 g2".split()), 20, level=0.38)

    # 28-31: a crown of paper
    p("harpsichord", "p c3:.5 g3 c4 e4 g4 e4 | g2:.5 d3 g3 b3 d4 b3 | [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3]!:3", 28, level=0.44)  # fmt: skip
    p("cellos", legato("ppp < e3:3 | d3 | > d3 | g2:2.4 r:.6"), 28)
    p("glockenspiel", "r:3 | r:1 p g5:.5 b5 d6:1", 28, level=0.22)

    s.trim |= {"harpsichord": -3, "violins": -3, "violas": 0, "cellos": 3, "bassoon_short": -10, "horn": -3, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics(
        [(0, 1), (4, 0.95), (11, 0.95), (12, 1.25), (19, 1.2), (20, 0.68), (27, 0.64), (28, 1), (31, 1)]
    )
