"""The bird-catcher: a man dressed in feathers comes out of the wood, with a cage on his back, very pleased with himself. The first verse is the walk; in the
second one the forest has got used to him, and answers. What the band says of its own is that answer: a bird that gives him back his five notes the other way.

Who plays, and why. They are those of the opera, and few: strings, that walk with short steps; bassoon, the big shoes; two horns, because he is out in the
country; an oboe for the bird, because what would be right, another pipe like his, would be taken for the flute that has the tune. In the second verse, a glockenspiel:
Mozart gives him one, the magic bells that will make everybody dance, and plays a joke with it. No drum: he walks, he does not march."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a song with verses, and he sings three of them, all alike. The two bars after the last note are for the last time only."
CODA = "ours"

G, GB, GD = ("g2", "[g3 b3 d4]"), ("b2", "[g3 b3 d4]"), ("d3", "[g3 b3 d4]")
D7, DA, DF = ("d3", "[f#3 c4 d4]"), ("a2", "[f#3 c4 d4]"), ("f#2", "[a3 c4 d4]")
D, FD, A7 = ("d3", "[f#3 a3 d4]"), ("f#2", "[f#3 a3 d4]"), ("a2", "[g3 c#4 e4]")
C = ("c3", "[g3 c4 e4]")
WALK = [(G, GB), (DA, DF), (GB, GD), (G, GB), (D7, DA), (D, FD), (D7, DF), (DA, D)]
PIPES = [(DF, DA), (G, GB), (D7, DF), (DA, D7), (G, GD), (GB, G), (GD, D7), (G, G)]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f#") else chord

    def steps(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{a[0]}:.5. r {b[0]}. r" for a, b in line), at, level=level)
        for inst in high:
            f = above if "violins" in inst else str
            p(
                inst,
                f"{dyn} " + bars(f"r:.5 {f(a[1])}. r {f(b[1])}." for a, b in line),
                at,
                level=level * 0.72,
            )

    # 0-3: big shoes on the path, and a bird that sees him first
    steps([(G, GB), (C, C), (GD, GB), (D7, D7)], 0, ("bassoon_short", "cellos_pizz"), ("violas_pizz",), 0.5)
    p("basses_pizz", "p g2:.5 r:1.5 | c3:.5 r:1.5 | d3:.5 r:1.5 | d2:.5 r:1.5", 0, level=0.46)
    p("oboe_short", "r:2 | p r:1 g5:.25. e5. c5:.5. | r:2 | r:.5 a5:.25. f#5. d5:.5. r", 0, level=0.42)

    # 4-11: he walks
    steps(WALK, 4, ("cellos_pizz", "basses_pizz"), ("violins_pizz", "violas_pizz"), 0.5)
    p("bassoon_short", "r:2 | r | r | r | r | r | p d3:.5. c3. b2. a2. | d3. a2. d2. r", 4, level=0.42)

    # 12-19: and looks for what he came for
    steps(PIPES, 12, ("cellos_short", "basses_pizz"), ("violas_short",), 0.46)
    p("horn", "ppp < d4:2~ | > d4:1.8 r:.2 | ppp < d4:2~ | > d4:1.8 r:.2 | pp < b3:2 | > d4:1.8 r:.2", 12)
    p("violins_pizz", "r:2 | r | r | r | p r:.5 [b3 d4] r [b3 d4] | r [b3 d4] r [b3 d4] | r [b3 d4] r [a3 c4] | r [b3 d4] [b3 d4] r", 12, level=0.36)  # fmt: skip

    # 20-27: again, with the bow
    steps(PIPES, 20, ("basses_pizz", "bassoon_short"), ("violins_short", "violas_short"), 0.46)
    p(
        "cellos",
        legato("pp < f#3:1 a3 | > g3 d3 | < c3 a3 | > f#3 c3 | < b2 d3 | g3 > b3 | d3 c3 | b2:.9 r:1.1"),
        20,
    )
    p("oboe_short", "p r:1 g5:.25. d5. b4:.5.", 27, level=0.4)

    # 28-35: the second verse: he has the bells with him
    steps(WALK, 28, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.48)
    p(
        "glockenspiel",
        "p r:1.5 g5:.25 b5 | d6:.5 r:1.5 | r:1.5 g5:.25 b5 | d6:.5 r:1.5 | r:1.5 f#5:.25 a5 | d6:.5 r:1.5 | r:2 | r:1.5 a5:.25 c6",
        28,
        level=0.36,
    )
    p("clarinet", legato("ppp < b3:2 | pp c4 | > d4 | b3:1.8 r:.2 | pp < c4:2 | > d4 | c4 | a3:1.8 r:.2"), 28)

    # 36-43: the horns of the country, and the bird that answers
    steps(PIPES, 36, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.48)
    p("horn", "pp < (a3:2 | > b3:1.8) r:.2 | pp < (a3:2 | > c4:1.8) r:.2 | pp < (b3:1 d4 | > d4:1.8) r:.2 | (d4:1 c4 | > b3:.9) r:1.1", 36)  # fmt: skip
    p("bassoon", "pp < (f#3:2 | > g3:1.8) r:.2 | pp < (f#3:2 | > a3:1.8) r:.2 | pp < (g3:1 b3 | > g3:1.8) r:.2 | (g3:1 f#3 | > g3:.9) r:1.1", 36)  # fmt: skip
    p("oboe_short", "p r:1 g5:.25. d5. b4:.5.", 43, level=0.4)

    # 44-51: everybody in the wood
    steps(PIPES, 44, ("cellos_short", "basses_short", "bassoon_short"), ("violins_short", "violas_short", "horn_short"), 0.54, "mp")  # fmt: skip
    p(
        "cellos",
        legato("p < f#3:1 a3 | > g3 d3 | < c3 a3 | > f#3 c3 | mp < b2 d3 | g3 > b3 | d3 c3 | b2:.9 r:1.1"),
        44,
    )
    p(
        "glockenspiel",
        "r:2 | r | r | r | p r:1 d6:.5 r | r:1 d6:.5 r | r:2 | g5:.25 b5 d6:.5 g6 r",
        44,
        level=0.4,
    )

    # 52-53: he goes back in among the trees
    p("oboe_short", "p g5:.25. d5. b4:.5. r:1 | r:2", 52, level=0.42)
    p("bassoon_short", "p r:1 g3:.25. d3. b2:.5. | mp g2:.5. r g2. r", 52, level=0.44)
    for inst, chord in (("violins_pizz", "[b3 g4]"), ("violas_pizz", "[g3 d4]"), ("cellos_pizz", "[g2 d3]"), ("basses_pizz", "g2")):  # fmt: skip
        p(inst, f"r:2 | mp {chord}:.5 r {chord} r", 52, level=0.52)
    p("glockenspiel", "r:2 | r:1 p g6:1", 52, level=0.34)

    s.trim |= {
        "bassoon_short": -6,
        "bassoon": -4,
        "horn": -4,
        "horn_short": -4,
        "oboe_short": -3,
        "clarinet": -4,
        "violins_short": -4,
        "cellos": -3,
        "basses_pizz": -4,
        "cellos_pizz": -1,
    }
    s.dynamics([(0, 0.92), (4, 0.95), (28, 0.92), (43, 0.92), (44, 0.66), (51, 0.62), (52, 0.8)])
