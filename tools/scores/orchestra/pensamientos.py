"""Thoughts are free: somebody is locked up, and sings. There is only a guitar in the cell. Through the window comes a waltz, from people who do not know that they are
heard; and the third time the walls are not there. The more it is forbidden the larger the orchestra, and nobody has to shout.

Who plays, and why. Guitar: who is inside; the song went about in loose sheets, sung to one. Cellos: the night. Piano, clarinet and plucked double basses: the waltz in
the street, in the south of Germany, where it was printed. Violins, violas and bassoon: what one thinks, and nobody can guess. Horn: the open air."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21
ROUND = (52, 4)
WHY = "It has five verses, and each of them goes further. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "[g3 c4 e4]"),
    "C/E": ("e3", "[g3 c4 e4]"),
    "C/G": ("g2", "[g3 c4 e4]"),
    "G7": ("g2", "[f3 b3 d4]"),
    "G/B": ("b2", "[f3 g3 d4]"),
    "D": ("d3", "[f3 g3 b3]"),
    "F": ("f2", "[a3 c4 f4]"),
    "Am": ("a2", "[a3 c4 e4]"),
}
VERSE = "C C/E G7 C C C/E D C G7 C G/B C F C/E * C".split()


def write(s, _):
    p = s.play
    bars = " | ".join

    def waltz(inst, at, what, level, dyn="p"):
        first = (lambda n: "r:1") if inst == "violas_pizz" else (lambda n: f"{n}:1")
        b = [f"{first(V[c][0])} {V[c][1]}:.5. r {V[c][1]}. r" if c != "*" else f"{first('g2')} {V['C'][1]}:.5. r {V['G7'][1]}. r" for c in what]  # fmt: skip
        p(inst, f"{dyn} " + bars(b), at, level=level)

    def feet(inst, at, what, level, dyn="p"):
        low = {"d3": "d2", "e3": "e2"} if "basses" in inst else {}
        p(inst, f"{dyn} " + bars(f"{low.get(x, x)}:1. r:2" for x in ("g2" if c == "*" else V[c][0] for c in what)), at, level=level)  # fmt: skip

    # 0-3: a cell
    p("guitar", "p c3:.5 g3 c4 e4 c4 g3 | f3:.5 a3 c4 f4 c4 a3 | c3:.5 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2 r:1", 0, level=0.5)  # fmt: skip

    # 4-19: who is inside
    pick = {"C": "c3:.5 g3 c4 e4 c4 g3", "C/E": "e3:.5 g3 c4 e4 c4 g3", "G7": "g2:.5 d3 f3 b3 f3 d3", "D": "d3:.5 f3 g3 b3 g3 f3", "G/B": "b2:.5 d3 g3 f4 d4 g3", "F": "f3:.5 a3 c4 f4 c4 a3", "*": "g2:.5 e3 c4 e3 f3 b3"}  # fmt: skip
    p("guitar", "p " + bars(pick[c] for c in VERSE), 4, level=0.5)
    p("cellos", legato("r:3 | r | r | r | ppp < c3:3 | e3 | > d3 | c3:2.6 r:.4 | ppp < d3:3 | e3 | f3 | > e3:2.6 r:.4 | ppp < f3:3 | e3 | > g2 | c3:2.4 r:.6"), 4)  # fmt: skip

    # 20-35: a waltz in the street
    waltz("piano", 20, VERSE, 0.42)
    feet("basses_pizz", 20, VERSE, 0.42)
    p("guitar", "p " + bars(pick[c] for c in VERSE), 20, level=0.36)
    p("clarinet", legato("r:3 | r | r | r:1 ppp < e4:1 g4 | pp > c5:3 | g4:2.6 r:.4 | r:3 | r | ppp < g4:3~ | g4 | pp f4 | > e4:2.6 r:.4 | ppp < f4:3 | g4 | > e4:2 d4:1 | e4:2.4 r:.6"), 20)  # fmt: skip
    s.beat("triangle", ".oo", 20, 15, level=0.13)

    # 36-51: without walls
    waltz("piano", 36, VERSE, 0.48, "mp")
    feet("basses_pizz", 36, VERSE, 0.46, "mp")
    waltz("violas_pizz", 36, VERSE, 0.3)
    p("violins", legato("pp < e4:3 | g4 | p f4 | > e4:2.6 r:.4 | pp < g4:3 | c5 | p b4 | > c5:2.6 r:.4 | pp < d5:3 | c5 | p g4~ | > g4:2.6 r:.4 | pp < c5:3~ | p c5 | > g4:2 f4:1 | e4:2.6 r:.4"), 36)  # fmt: skip
    p("violas", legato("pp < g3:3 | c4 | p b3 | > g3:2.6 r:.4 | pp < e4:3~ | e4 | p d4 | > e4:2.6 r:.4 | pp < f4:3 | e4 | p d4 | > e4:2.6 r:.4 | pp < f4:3 | p e4 | > c4:2 b3:1 | c4:2.6 r:.4"), 36)  # fmt: skip
    p("cellos", legato("pp < c3:3 | e3 | p d3 | > c3:2.6 r:.4 | pp < c3:3 | e3 | p d3 | > g3:2.6 r:.4 | pp < b2:3 | c3 | p b2 | > c3:2.6 r:.4 | pp < a2:3 | p e3 | > g2 | c3:2.6 r:.4"), 36)  # fmt: skip
    p("bassoon", legato("r:3 | r | r | r | r | r | r | r | ppp < g3:3~ | g3 | pp d3 | > e3:2.6 r:.4 | ppp < f3:3 | pp g3 | > e3:2 d3:1 | e3:2.6 r:.4"), 36)  # fmt: skip
    p(
        "horn",
        legato("ppp < d4:3 | c4 | pp g3~ | > g3:2.6 r:.4 | ppp < a3:3 | pp c4 | > c4:2 b3:1 | g3:2.6 r:.4"),
        44,
    )
    s.beat("triangle", ".oo", 36, 15, level=0.15)

    # 52-55: the same cell, and nobody is in it
    p("guitar", "p f3:.5 a3 c4 f4 c4 a3 | c3:.5 g3 c4 e4 c4 g3 | > g2:.5 d3 f3 b3 f3 d3 | pp [c3 g3 c4 e4]!:3", 52, level=0.46)  # fmt: skip
    p("cellos", legato("ppp < a2:3 | g2~ | > g2 | c3:2.4 r:.6"), 52)
    p("clarinet", legato("r:3 | r:1 ppp < e4:1 g4 | > f4:2 d4:1 | e4:2.4 r:.6"), 52)

    s.trim |= {"guitar": -10, "violins": -3, "violas": 0, "cellos": 2, "bassoon": -4, "clarinet": -5, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics(
        [
            (0, 1),
            (4, 0.85),
            (19, 0.85),
            (20, 0.68),
            (35, 0.68),
            (36, 0.56),
            (51, 0.54),
            (52, 0.95),
            (55, 0.95),
        ]
    )
