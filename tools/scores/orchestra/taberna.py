"""Aita-semeak: father and sons are at the tavern, and mother and daughters are at home, playing cards. The song has nothing else, and it laughs. First it is at home, with
the clock; then at the tavern, with more noise; and the second time one opens both doors and hears both at once.

Who plays, and why. Plucked strings: the cards on the table. Kalimba: the clock of the kitchen. Upright piano, guitar and tambourine: the tavern. Bassoon: the father. Clarinet:
the daughters, who win. Violins, violas and cellos: the street between the two houses. Horn: the eldest son, when they come back."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -20.0
ROUND = (68, 4)
WHY = "It is a song to sing in company, and there is always another hand of cards. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f2", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 bb3 c4]"),
}


def write(s, piece):
    p = s.play
    bars = " | ".join
    song = [(x.split()[0], x.split()[-1]) for x in piece.chords.split("|")]

    def waltz(inst, a, b, level, dyn="p", what="both", quick=False):
        out = []
        for i, (x, y) in enumerate(song[a:b]):
            n = V[x][(i % 2) if i and song[a + i - 1][0] == x else 0]
            up = f"{V[y][2]}:.5. r {V[y][2]}. {V[y][2] if quick else 'r'}{'.' if quick else ''}"
            out.append(f"{n}:1. {up if what == 'both' else 'r:2'}" if what != "up" else f"r:1 {up}")
        p(inst, f"{dyn} " + bars(out), a, level=level)

    # 0-3: the clock
    p("kalimba", "p c5:1 a4 a4 | d5 bb4 bb4 | c5 a4 a4 | bb4 g4 r", 0, level=0.4)
    p("cellos_pizz", "p f2:1. r:2 | bb2:1. r:2 | f2:1. r:2 | c3:1. r c3.", 0, level=0.44)

    # 4-19: cards
    waltz("cellos_pizz", 4, 20, 0.44, what="low")
    waltz("violas_pizz", 4, 20, 0.4, what="up")
    p("kalimba", "p f4:1 c5 a4", 11, level=0.3)
    p(
        "clarinet",
        "r:3 | r:3 | r:3 | r:1 p (c5:.5 bb4 a4. r) | r:3 | r:3 | r:3 | r:1 p (f4:.5 a4 c5. r)",
        12,
        level=0.34,
    )
    waltz("basses_pizz", 12, 20, 0.38, what="low")

    # 20-35: the tavern
    waltz("piano_upright", 20, 36, 0.46)
    waltz("guitar", 20, 36, 0.38, what="up", quick=True)
    waltz("basses_pizz", 20, 36, 0.42, what="low")
    p("bassoon", "p " + bars(["f2:1. r:2", "r:3", "a2:1. r:2", "r:1 p c3:.5. d3. e3. r", "c3:1. r:2", "r:3", "f2:1. r:2", "r:1 p a2:.5. bb2. c3. r"]), 20, level=0.36)  # fmt: skip
    p(
        "violas",
        legato("pp < a3:3 | bb3~ | p bb3 | > a3:2.6 r:.4 | pp < c4:3 | p bb3 | > a3:2 bb3:1 | a3:2.6 r:.4"),
        28,
    )
    p("cellos", legato("pp < f3:3~ | f3 | p d3 | > f3:2.6 r:.4 | pp < a3:3 | p g3 | > f3:2 e3:1 | f3:2.6 r:.4"), 28)  # fmt: skip
    s.beat("tambourine", "x..oo.", 20, 15, level=0.18)

    # 36-51: the street between the two houses
    waltz("cellos_pizz", 36, 52, 0.42, what="low")
    waltz("violas_pizz", 36, 52, 0.36, what="up")
    waltz("basses_pizz", 36, 52, 0.4, what="low")
    p("violins", legato("ppp < a4:3 | f4~ | pp f4 | > g4:1 f4:1.6 r:.4 | ppp < c4:3 | e4 | pp > c4~ | c4:2.6 r:.4 | ppp < a4:3 | bb4 | pp f4 | > e4:1 f4:1.6 r:.4 | ppp < c4:3 | e4 | pp > f4~ | f4:2.6 r:.4"), 36)  # fmt: skip
    p("clarinet", "r:1 p (f4:.5 a4 c5. r) | r:3", 43, level=0.34)
    p(
        "horn",
        legato("ppp < c4:3 | d4 | pp c4 | > bb3:1 a3:1.6 r:.4 | ppp < a3:3 | c4 | pp > a3~ | a3:2.6 r:.4"),
        44,
    )
    p("kalimba", "p f4:1 c5 a4", 51, level=0.28)

    # 52-67: both doors open
    waltz("piano_upright", 52, 67, 0.48, "mp")
    waltz("guitar", 52, 67, 0.38, "mp", what="up", quick=True)
    waltz("basses_pizz", 52, 67, 0.46, "mp", what="low")
    p("violins", legato("p < c4:3 | f4 | mp f4 | > e4:2.6 r:.4 | p < e4:3~ | e4 | mp c4 | > f4:2.6 r:.4 | p < a4:3 | bb4 | mp f4 | > f4:2.6 r:.4 | p < f4:3 | mp e4 | > f4:2 e4:1 | f4:2.6 r:.4"), 52)  # fmt: skip
    p("violas", legato("p < a3:3 | c4 | mp c4 | > a3:1 bb3:1.6 r:.4 | p < bb3:3~ | bb3 | mp a3 | > a3:2.6 r:.4 | p < c4:3 | d4 | mp d4 | > c4:2.6 r:.4 | p < c4:3 | mp c4 | > c4:2 bb3:1 | a3:2.6 r:.4"), 52)  # fmt: skip
    p("cellos", legato("p < f3:3~ | f3 | mp f3 | > c3:2.6 r:.4 | p < c3:3 | g3 | mp f3~ | > f3:2.6 r:.4 | p < f3:3 | f3 | mp d3 | > f3:2.6 r:.4 | p < a3:3 | mp g3 | > f3:2 c3:1 | f3:2.6 r:.4"), 52)  # fmt: skip
    p(
        "horn",
        legato("pp < c4:3 | d4 | p bb3 | > a3:2.6 r:.4 | pp < a3:3 | p bb3 | > a3:2 g3:1 | a3:2.6 r:.4"),
        60,
    )
    p("piano_upright", "mp [f2 c3 f3 a3]:2.5 r:.5", 67, level=0.46)
    s.beat("tambourine", "x..oo.", 52, 15, level=0.2)

    # 68-71: the clock
    p("kalimba", "p d5:1 bb4 bb4 | c5 a4 a4 | bb4 g4 g4 | pp a4 f4 r", 68, level=0.36)
    p("cellos_pizz", "p bb2:1. r:2 | f2:1. r:2 | c3:1. r:2 | pp f2:1. r:2", 68, level=0.42)
    p("violas_pizz", "r:1 p [f3 bb3 d4]:.5. r [f3 bb3 d4]. r | r:1 [f3 a3 c4]:.5. r [f3 a3 c4]. r | r:1 [e3 bb3 c4]:.5. r [e3 bb3 c4]. r | pp [f3 a3 c4]:1. r:2", 68, level=0.36)  # fmt: skip

    s.trim |= {"kalimba": -4, "piano_upright": -6, "guitar": -14, "bassoon_short": -8, "clarinet": -4, "clarinet_short": -6, "violins": -2, "violas": 1, "cellos": 2, "horn": -3, "cellos_pizz": -2, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.2), (4, 1.3), (19, 1.25), (20, 1.05), (35, 1), (36, 1.45), (51, 1.35), (52, 0.74), (67, 0.74), (68, 1.3), (71, 1.3)])  # fmt: skip
