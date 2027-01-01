"""Believe Me, If All Those Endearing Young Charms: he tells her that he will love her the same when she is old and has lost everything that is admired today. One says that in a low
voice, and with a harp, which is what the poet who wrote it was given to sing with in every house he was asked to.

Who plays, and why. Harp: the poet. Cellos: the promise. Clarinet: she, who listens, and hums at the end of each sentence. Violins and violas: the years that are still to come.
Horn: an evening on the lawn. Bassoon: who will be old one day. Double basses, plucked: a dance, very slow. Glockenspiel, three notes: a ring."""

from bt.band import legato

HALL = 2.2
LOUDNESS = -21.5
ROUND = (36, 4)
WHY = "It is a song of several verses, and a promise for always. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": "g2:.5 d3 g3 b3 d4 b3",
    "G7": "g2:.5 d3 f3 b3 d4 b3",
    "C": "c3:.5 g3 c4 e4 c4 g3",
    "C2": "c3:.5 e3 g3 c4 e4 c4",
    "D7": "d3:.5 a3 c4 f#4 c4 a3",
}


def write(s, _):
    p = s.play
    bars = " | ".join

    # 0-3: the poet
    p("harp", "p " + bars(V[c] for c in ("G", "C", "G")) + " | > [d3 a3 c4 f#4]!:2.5 r:.5", 0, level=0.46)
    p("glockenspiel", "r:3 | r:3 | r:1 p d6:.5 g6 b6:1 | r:3", 0, level=0.16)

    # 4-11: in a low voice
    p("harp", "p " + bars(V[c] for c in "G G7 C C2 G D7 G D7".split()), 4, level=0.44)
    p(
        "cellos",
        legato("ppp < g3:3 | f3 | pp e3 | > g3:2.6 r:.4 | ppp < g3:3 | pp f#3 | > g3 | f#3:2.6 r:.4"),
        4,
    )

    # 12-19: she listens
    p("harp", "p " + bars(V[c] for c in "G G7 C C2 G D7 G D7".split()), 12, level=0.42)
    p(
        "violas",
        legato("ppp < b3:3~ | b3 | pp c4~ | > c4:2.6 r:.4 | ppp < d4:3 | pp c4 | > b3 | c4:2.6 r:.4"),
        12,
    )
    p(
        "cellos",
        legato("ppp < g3:3 | f3 | pp e3 | > g3:2.6 r:.4 | ppp < b3:3 | pp a3 | > g3 | a3:2.6 r:.4"),
        12,
    )
    p("clarinet", "r:3 | r:3 | r:3 | r:1 p (c5:.5 a4 > e4:.8) r:.2 | r:3 | r:3 | r:1 p (d4:.5 g4 > b4:.8) r:.2 | r:3", 12, level=0.3)  # fmt: skip
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 f2 c3 c3 g2 d2 g2 d2".split()), 12, level=0.34)

    # 20-27: the years
    p("harp", "p " + bars(V[c] for c in "G G7 C C2 G D7 G D7".split()), 20, level=0.42)
    p(
        "violins",
        legato("ppp < g4:3 | b4 | pp g4~ | > g4:2.6 r:.4 | ppp < g4:3 | pp f#4 | > g4 | f#4:2.6 r:.4"),
        20,
    )
    p(
        "violas",
        legato("ppp < d4:3~ | d4 | pp e4~ | > e4:2.6 r:.4 | ppp < d4:3 | pp c4 | > d4 | c4:2.6 r:.4"),
        20,
    )
    p(
        "cellos",
        legato("ppp < g3:3 | f3 | pp e3 | > g3:2.6 r:.4 | ppp < b3:3 | pp a3 | > g3 | a3:2.6 r:.4"),
        20,
    )
    p("bassoon", legato("ppp < g2:3 | b2 | pp c3~ | > c3:2.6 r:.4 | ppp < g2:3 | pp d3 | > g2 | d3:2.6 r:.4"), 20, level=0.36)  # fmt: skip
    p("basses_pizz", "p " + bars(f"{x}:1 r:2" for x in "g2 f2 c3 c3 g2 d2 g2 d2".split()), 20, level=0.34)

    # 28-35: the same when she is old
    p(
        "harp",
        "mp " + bars(V[c] for c in "G G7 C C2 G D7 G".split()) + " | > [g2 d3 g3 b3]!:2.5 r:.5",
        28,
        level=0.46,
    )
    p(
        "violins",
        legato("pp < d4:3 | f4 | p g4 | > e4:2.6 r:.4 | pp < g4:3 | p > f#4 | d4~ | d4:2.6 r:.4"),
        28,
    )
    p("violas", legato("pp < b3:3 | d4 | p e4 | > c4:2.6 r:.4 | pp < d4:3 | p > c4 | b3~ | b3:2.6 r:.4"), 28)
    p("cellos", legato("pp < g3:3 | b3 | p c4 | > g3:2.6 r:.4 | pp < b3:3 | p > d3 | g3~ | g3:2.6 r:.4"), 28)
    p(
        "horn",
        legato("ppp < d4:3~ | d4 | pp c4~ | > c4:2.6 r:.4 | ppp < b3:3 | pp > a3 | b3~ | b3:2.6 r:.4"),
        28,
    )
    p(
        "basses_pizz",
        "p " + bars(f"{x}:1 r:2" for x in "g2 f2 c3 c3 g2 d2 g2".split()) + " | r:3",
        28,
        level=0.38,
    )

    # 36-39: the lawn
    p("harp", "p " + bars(V[c] for c in "C G".split()) + " | > [d3 a3 c4 f#4]!:3 | pp [g2 d3 g3 b3 d4]!:3", 36, level=0.42)  # fmt: skip
    p("clarinet", "r:1 p (e4:.5 g4 > c5:.8) r:.2 | r:1 p (d4:.5 g4 > b4:.8) r:.2 | r:3 | r:3", 36, level=0.28)
    p("cellos", legato("ppp < e3:3 | d3~ | > d3 | g2:2.6 r:.4"), 36)
    p("glockenspiel", "r:1 p d6:.5 g6 b6:1", 39, level=0.14)

    s.trim |= {"harp": -4, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -4, "bassoon": -5, "basses_pizz": -4, "glockenspiel": -8}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 0.9), (19, 0.88), (20, 0.8), (27, 0.78), (28, 0.68), (35, 0.72), (36, 1), (39, 1)])  # fmt: skip
