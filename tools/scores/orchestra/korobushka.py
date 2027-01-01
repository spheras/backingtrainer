"""Korobeiniki: a pedlar who goes from door to door with a box on his back. First only his steps are heard. At each door somebody else comes out and follows him, and
when the box is opened (the second half of the tune, that climbs) the strings sing what is in it. Halfway he goes on tiptoe, and the last village dances.

Who plays, and why. Bassoon: the pedlar; short, low, and with good humour. Plucked strings, many together, and guitar: the bands of balalaikas that play this song, of
which there is no free sound that is good enough. Piano: the floor of the dance. Violins, violas and cellos with the bow: the box that opens. Xylophone: the tiptoe.
Horn, timpani, tambourine and cymbal: the last village."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "He has more doors to knock at. The two bars after the last note are for the last time only."
CODA = "ours"

V = {  # low, its other foot, chord
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "F7/A": ("a2", "f2", "[f3 a3 eb4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    halves = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def steps(inst, a, b, level, dyn="p"):
        low = (lambda n: n.replace("d3", "d2")) if "basses" in inst else str
        p(inst, f"{dyn} " + bars(f"{low(V[x][0])}:1. r {low(V[y][1] if x == y else V[y][0])}. r" for x, y in halves[a:b]), a, level=level)  # fmt: skip

    def after(inst, a, b, level, quick=1, dyn="p"):
        beat = {1: "r:1 {0}:.5. r", 2: "r:.5 {0}. r {0}."}[quick]
        cut = (lambda c: "[" + c.split(" ", 1)[1]) if inst.startswith("violins") else str
        p(inst, f"{dyn} " + bars(" ".join(beat.format(cut(V[c][2])) for c in h) for h in halves[a:b]), a, level=level)  # fmt: skip

    def box(at, dyn, high=True):
        """What is inside: eight bars that open and close"""
        if high:
            p("violins", legato(f"pp g4:4 | {dyn} a4 | > f4 | g4:4 | pp f#4:4 | {dyn} a4 | > g4:2 eb4 | d4:3 r:1"), at)  # fmt: skip
        p("violas", legato(f"pp eb4:4~ | {dyn} eb4 | > d4~ | d4:4 | pp c4:4~ | {dyn} c4 | > bb3:2 c4 | bb3:3.6 r:.4"), at)  # fmt: skip
        p("cellos", legato(f"pp c3:4 | {dyn} a2 | > bb2 | g2:4 | pp d3:4~ | {dyn} d3 | > g2:2 c3 | g2:3.6 r:.4"), at)  # fmt: skip

    # 0-3: steps
    p("cellos_pizz", "p g2:1. r d3. r | c3:1. r g2. r | g2:1. r d3. r | d3:1. c3. a2. r", 0, level=0.46)
    p("bassoon", "r:4 | r:4 | p < g2:.5. r bb2. r d3. r g3. r | > f#3. r d3. r a2. r:1.5", 0, level=0.42)

    # 4-11: the first door
    steps("bassoon", 4, 12, 0.36)
    steps("basses_pizz", 4, 12, 0.4)
    after("violas_pizz", 4, 12, 0.42)

    # 12-19: the second
    steps("piano", 12, 20, 0.48)
    after("piano", 12, 20, 0.4)
    steps("basses_pizz", 12, 20, 0.42)
    after("violas_pizz", 12, 20, 0.4)
    after("violins_pizz", 16, 20, 0.34)

    # 20-35: the box is opened, twice
    steps("piano", 20, 36, 0.46)
    after("piano", 20, 28, 0.36)
    after("guitar", 28, 36, 0.44, 2)
    steps("basses_pizz", 20, 36, 0.42)
    box(20, "pp", high=False)
    box(28, "pp")
    p("bassoon", legato("ppp < g3:4 | pp f3~ | > f3 | d3:3.6 r:.4 | ppp < a2:4 | pp f#2 | > g2:2 eb3 | d3:3.6 r:.4"), 28)  # fmt: skip

    # 36-43: on tiptoe
    steps("cellos_pizz", 36, 44, 0.44)
    after("violas_pizz", 36, 44, 0.34)
    p("xylophone", "pp " + bars(["r:3 a4:.5. d5.", "r:4", "r:3 g4:.5. bb4.", "r:4", "r:1 f#4:.5. a4. r:2", "r:4", "r:2 eb5:.5. c5. r:1", "r:1 bb4:.5. g4. g4. r:1.5"]), 36, level=0.3)  # fmt: skip

    # 44-51: and off they all go
    steps("piano", 44, 52, 0.48)
    after("guitar", 44, 52, 0.44, 2)
    after("violas_pizz", 44, 52, 0.4, 2)
    after("violins_pizz", 48, 52, 0.36, 2)
    steps("basses_pizz", 44, 52, 0.44)
    steps("bassoon_short", 44, 52, 0.42)
    s.beat("tambourine", "..o.", 44, 8, level=0.2)
    p("timpani_roll", "r:2 ppp < g2:1.7 r:.3", 51)

    # 52-67: the last village
    box(52, "p")
    box(60, "mp")
    steps("piano", 52, 68, 0.5, "mp")
    after("guitar", 52, 68, 0.46, 2, "mp")
    after("violas_pizz", 52, 60, 0.4, 2, "mp")
    after("violas_short", 60, 68, 0.42, 2, "mp")
    after("violins_short", 60, 68, 0.38, 2, "mp")
    steps("basses_pizz", 52, 60, 0.46, "mp")
    steps("basses_short", 60, 68, 0.46, "mp")
    steps("bassoon_short", 52, 68, 0.44, "mp")
    p(
        "horn",
        legato("pp < c4:4~ | > c4 | < d4~ | > d4:3.6 r:.4 | pp < d4:4 | c4 | > bb3:2 c4 | bb3:3.6 r:.4"),
        60,
    )
    p("timpani", "mp " + bars(["c3:1 r g2 r", "a2:1 r f2 r", "bb2:1 r f2 r", "g2:1 r d2 r", "d2:1 r a2 r", "d2:1 r a2 r", "g2:1 r c3 r", "g2:1 r:3"]), 60, level=0.38)  # fmt: skip
    s.beat("tambourine", ".o.o", 52, 8, level=0.22)
    s.beat("tambourine", "oxox", 60, 8, level=0.24)
    s.beat("bass_drum", "x...", 60, 8, level=0.18)
    s.beat("crash", "x...", 60, 1, level=0.12)

    # 68-69: the last door shuts
    for inst, one, two in (("violins_short", "[a3 c4 f#4]", "[bb3 d4 g4]"), ("violas_short", "[f#3 c4]", "[g3 bb3 d4]"), ("cellos_short", "d3", "g2"), ("basses_short", "d2", "g1"), ("bassoon_short", "d3", "g2"), ("guitar", "[d3 f#3 a3 c4]", "[g2 d3 g3 bb3 d4]"), ("piano", "[d2 d3 f#3 a3 c4]", "[g1 g2 g3 bb3 d4]")):  # fmt: skip
        p(inst, f"mf {two}:.5. r {two}. r {one}. r {one}. r | {two}:1. r:3", 68, level=0.54)
    p("timpani", "mf g2:1 g2 d2 d2 | g2:1 r:3", 68, level=0.44)
    s.beat("tambourine", "xxxx | x...", 68, 2, level=0.26)
    s.beat("crash", ".... | x...", 68, 2, level=0.14)

    s.trim |= {"violins": -8, "violins_short": -6, "violas": -4, "cellos": -2, "bassoon": -3, "bassoon_short": -10, "horn": -5, "timpani": -3, "basses_pizz": -4, "guitar": -11, "xylophone": -4}  # fmt: skip
    s.dynamics([(0, 1.3), (11, 1.3), (12, 0.95), (19, 0.95), (20, 0.95), (27, 0.95), (28, 0.8), (35, 0.8), (36, 1.35), (43, 1.35), (44, 0.9), (52, 0.72), (59, 0.68), (60, 0.55), (67, 0.55), (68, 0.48), (69, 0.48)])  # fmt: skip
