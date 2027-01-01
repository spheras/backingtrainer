"""The Keel Row: the keels were the flat boats that took the coal down the Tyne, and she sings because the one of her lad is coming in. At first it is a dot on the river, with
the pipes of the quay; halfway one can hear the oars; and when the tune comes back the boat ties up, and there is a dance on the coal.

Who plays, and why. Bassoon and violas with two open notes: the small pipes of the North, whose drone never stops. Harp: the light on the water. Cellos and double basses,
plucked: the oars, two by two. Oboe: she, from the quay. Violins: the wind, that is behind them. Horns: the other boats. Snare, hardly touched: clogs, for they were danced in
clogs there. Piano: the quay, full of people."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -20.0
ROUND = (36, 4)
WHY = "It is a dance tune, and a boat goes and comes every day. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def second(h):
        return V[h[2]][0] if h[2] != h[0] else V[h[2]][1]

    # 0-3: a dot on the river
    p("bassoon", "pp < ([g2 d3]:4~ | [g2 d3]~ | [g2 d3]~ | > [g2 d3]:2.5) r:1.5", 0, level=0.4)
    p("harp", "p g3:.5 b3 d4 g4 b4 g4 d4 b3 | g3 c4 e4 g4 c5 g4 e4 c4 | g3 b3 d4 g4 b4 g4 d4 b3 | > [d3 a3 c4 f#4]!:2.5 r:1.5", 0, level=0.44)  # fmt: skip

    # 4-11: the pipes of the quay
    p("violas", legato("ppp < [g3 d4]:4~ | [g3 d4]:3.6 r:.4 | ppp < [g3 d4]:4~ | > [g3 d4]:3.6 r:.4 | ppp < [g3 d4]:4~ | [g3 d4]:3.6 r:.4 | ppp < [g3 d4]:4~ | > [g3 d4]:3.6 r:.4"), 4)  # fmt: skip
    p("harp", "p " + bars(" ".join(f"{V[k][2]}!:1" if i % 2 else f"{V[k][0]}:1" for i, k in enumerate(h)) for h in song[4:12]), 4, level=0.46)  # fmt: skip
    s.beat("snare_tap", "o...o.o.", 8, 3, level=0.16)

    # 12-19: the oars
    feet("cellos_pizz", 12, 20, 0.44)
    feet("basses_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.38)
    p("oboe", "p < (g4:2 > e4:1.5) r:.5 | r:4 | p < (g4:2 > e4:1.5) r:.5 | r:4 | p < (g4:2 > e4:1.5) r:.5 | r:4 | p < (g4:2 > a4:1.5) r:.5 | r:4", 12, level=0.36)  # fmt: skip
    p("harp", "r:4 | r:4 | r:4 | r:4 | p g3:.5 b3 d4 g4 c4 e4 g4 e4 | g3 b3 d4 b3 f#3 a3 c4 a3 | g3 b3 d4 g4 c4 e4 g4 e4 | [g3 b3 d4]!:1 [f#3 a3 c4]! > [g3 b3 d4]!:1.5 r:.5", 12, level=0.4)  # fmt: skip
    s.beat("snare_tap", "o...o.o.", 12, 7, level=0.16)

    # 20-27: the wind is behind them
    feet("cellos_pizz", 20, 28, 0.42)
    feet("basses_pizz", 20, 28, 0.42)
    off("harp", 20, 28, 0.42)
    p("violins", legato("pp < d4:2 e4 | p d4 > c4:1.6 r:.4 | pp < g4:2 f#4 | p g4:2 > d4:1.6 r:.4 | pp < d4:2 e4 | p d4 > c4:1.6 r:.4 | pp < g4:2 f#4 | p d4:2 > d4:1.6 r:.4"), 20)  # fmt: skip
    p("violas", legato("pp < b3:2 c4 | p b3 > a3:1.6 r:.4 | pp < d4:2 c4 | p b3:2 > b3:1.6 r:.4 | pp < b3:2 c4 | p b3 > a3:1.6 r:.4 | pp < d4:2 c4 | p b3:2 > b3:1.6 r:.4"), 20)  # fmt: skip
    p("horn", legato("ppp < g3:2 a3 | pp g3 > f#3:1.6 r:.4 | ppp < b3:2 a3 | pp g3:3.6 r:.4"), 24)
    s.beat("snare_tap", "o..oo.o.", 20, 8, level=0.18)

    # 28-35: a dance on the coal
    feet("piano", 28, 36, 0.5, "mp")
    off("piano", 28, 36, 0.4, "mp")
    feet("basses_pizz", 28, 36, 0.48, "mp")
    p("bassoon", "p " + bars(f"{V[h[0]][0]}:.5. r {V[h[0]][0]}. {V[h[0]][0]}. {V[h[2]][0]}. r {V[h[2]][0]}. {V[h[2]][0]}." for h in song[28:35]) + " | g2:.5. r d3. r g2:1. r", 28, level=0.34)  # fmt: skip
    p("violins", legato("p < d4:2 > g4:1.6 r:.4 | p < g4:2 > f#4:1.6 r:.4 | p < d4:2 > g4:1.6 r:.4 | mp d4:3.6 r:.4 | p < d4:2 > g4:1.6 r:.4 | p < g4:2 > f#4:1.6 r:.4 | p < d4:2 mp g4 | > g4:3 r:1"), 28)  # fmt: skip
    p("violas", legato("p < b3:2 > c4:1.6 r:.4 | p < b3:2 > c4:1.6 r:.4 | p < b3:2 > e4:1.6 r:.4 | mp b3:3.6 r:.4 | p < b3:2 > c4:1.6 r:.4 | p < b3:2 > c4:1.6 r:.4 | p < b3:2 mp e4 | > d4:3 r:1"), 28)  # fmt: skip
    p("cellos", legato("p < g3:2 > c3:1.6 r:.4 | p < g3:2 > d3:1.6 r:.4 | p < g3:2 > c3:1.6 r:.4 | mp g3:3.6 r:.4 | p < g3:2 > c3:1.6 r:.4 | p < g3:2 > d3:1.6 r:.4 | p < g3:2 mp c3 | > g2:3 r:1"), 28)  # fmt: skip
    p("horn", legato("pp < d4:2 > e4:1.6 r:.4 | pp < d4:2 > d4:1.6 r:.4 | pp < d4:2 > c4:1.6 r:.4 | p d4:3.6 r:.4 | pp < d4:2 > e4:1.6 r:.4 | pp < d4:2 > d4:1.6 r:.4 | pp < d4:2 p c4 | > b3:3 r:1"), 28)  # fmt: skip
    s.beat("snare_tap", "o..oo.oo", 28, 7, level=0.2)
    s.beat("tambourine", "..o...o.", 28, 7, level=0.18)

    # 36-39: the river is alone again
    p("bassoon", "pp < ([g2 d3]:4~ | [g2 d3]~ | [g2 d3]~ | > [g2 d3]:3.5) r:.5", 36, level=0.38)
    p("harp", "p g3:.5 c4 e4 g4 c5 g4 e4 c4 | g3 b3 d4 g4 b4 g4 d4 b3 | > f#3 a3 c4 d4 f#4 d4 c4 a3 | pp [g3 b3 d4 g4]!:4", 36, level=0.42)  # fmt: skip
    p("oboe", "p < (e4:1 g4 > e4:2 | d4:1.5) r:2.5 | r:4 | r:4", 36, level=0.3)

    s.trim |= {"harp": -4, "violins": -5, "violas": -2, "cellos": 0, "oboe": -8, "bassoon": -5, "bassoon_short": -10, "horn": -3, "basses_pizz": -4, "cellos_pizz": -2}  # fmt: skip
    s.dynamics([(0, 1), (4, 0.95), (11, 0.95), (12, 0.85), (19, 0.8), (20, 0.9), (27, 0.88), (28, 0.48), (35, 0.48), (36, 0.95), (39, 0.95)])  # fmt: skip
