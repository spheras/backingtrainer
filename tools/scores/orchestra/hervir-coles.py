"""Bile Them Cabbage Down: cabbage in the pot, a corn cake in the pan, and only four notes, because one hand has to go on stirring. Everything that is heard is in the kitchen.

Who plays, and why. Strumstick: who cooks. Claves and clap: the spoons and the table. Short bassoon: the pot, when it begins to boil. Guitar: who came to ask for salt. Harmonica: the grandfather at the door, smelling.
Violins, violas and cellos: the smoke, going up the chimney. Plucked double basses: the wooden floor."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.2
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a tune to learn with, and a cabbage takes an hour. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def stir(inst, a, b, level, dyn="p"):
        """A low note and a chord, twice in each bar"""

        def n(k):
            return f"{k[0]}{int(k[1]) + 1}" if inst == "strumstick" else k

        p(
            inst,
            f"{dyn} "
            + bars(f"{n(V[h[0]][0])}:.5. {V[h[0]][2]}. {n(V[h[0]][1])}. {V[h[0]][2]}." for h in song[a:b]),
            a,
            level=level,
        )

    def floor(a, b, level, dyn="p"):
        p(
            "basses_pizz",
            f"{dyn} " + bars(f"{V[h[0]][0]}:.5. r {V[h[0]][1]}. r" for h in song[a:b]),
            a,
            level=level,
        )

    low_a = "c3 | f2 | c3 | g2 | c3 | f2 | g2 | c3"
    low_b = "c3 | c3 | e3 | g2 | c3 | f2 | g2 | c3"
    mid_a = "c4 | c4 | c4 | b3 | c4 | c4 | b3 | c4"
    top_a = "e4 | f4 | e4 | d4 | e4 | f4 | d4 | e4"
    top_b = "e4 | e4 | e4 | d4 | e4 | f4 | d4 | e4"

    # 0-3: the spoon
    s.beat("claves", "o.o.", 0, 4, level=0.13)
    p("strumstick", "r:2 | r:2 | p [g3 c4 e4]:.5. r [g3 c4 e4]. r | > [g3 b3 f4]:1.5 r:.5", 0, level=0.3)

    # 4-19: who cooks
    stir("strumstick", 4, 20, 0.3)
    floor(4, 20, 0.38)
    s.beat("claves", ".o.o", 12, 7, level=0.12)

    # 20-35: who came for salt
    stir("guitar", 20, 36, 0.4)
    floor(20, 36, 0.4)
    p(
        "bassoon_short",
        "p " + bars(f"{V[h[0]][0]}:.5. r {V[h[0]][1]}. r" for h in song[20:36]),
        20,
        level=0.36,
    )
    s.beat("clap", ".x.x", 20, 15, level=0.12)
    p("harmonica", legato("pp < [e4 g4]:2 | p > [d4 g4]:1.6") + " r:.4", 26, level=0.26)
    p("harmonica", legato("pp < [e4 g4]:2 | p > [d4 g4]:1.6") + " r:.4", 34 - 4, level=0.26)

    # 36-51: the smoke
    stir("guitar", 36, 52, 0.4)
    floor(36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("claves", ".o.o", 36, 15, level=0.12)

    # 52-67: to the table
    stir("guitar", 52, 67, 0.4, "mp")
    stir("strumstick", 52, 67, 0.28, "mp")
    floor(52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_a, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_a, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    p(
        "bassoon_short",
        "p " + bars(f"{V[h[0]][0]}:.5. r {V[h[0]][1]}. r" for h in song[52:67]),
        52,
        level=0.34,
    )
    p("guitar", "mp [c3 g3 c4 e4]!:1.5 r:.5", 67, level=0.42)
    s.beat("clap", ".x.x", 52, 15, level=0.13)
    s.beat("tambourine", "oooo", 52, 15, level=0.1)

    # 68-71: the plate is clean
    p(
        "strumstick",
        "p [a3 c4 f4]:.5. r [a3 c4 f4]. r | [g3 c4 e4]. r [g3 c4 e4]. r | > [g3 b3 f4]:1.5 r:.5 | pp [g3 c4 e4]:1.5 r:.5",
        68,
        level=0.28,
    )
    p(
        "harmonica",
        legato("pp < [f4 a4]:2 | p [e4 g4]:2 | > [d4 g4]:1.6") + " r:.4 | pp [e4 g4]:1.5 r:.5",
        68,
        level=0.24,
    )
    s.beat("claves", "..o.", 71, 1, level=0.12)

    s.trim |= {"guitar": -11, "strumstick": -8, "harmonica": -7, "violins": -2, "violas": 0, "cellos": 2, "bassoon_short": -7, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (19, 1.1), (20, 1.05), (35, 1), (36, 0.95), (51, 0.85), (52, 0.72), (67, 0.72), (68, 1.1), (71, 1.1)])  # fmt: skip
