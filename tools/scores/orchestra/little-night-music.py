"""A little night music: a garden with lamps in the trees, people who talk, and five who bring a serenade. They tune, they call for silence, and they play.
What the band says of its own is a turn round one note, B C B A B, that the violins leave hanging where the tune rests.

Who plays, and why. Only strings: it is a serenade for strings, and any wind would make another piece of it. In the call everybody plays the same notes as whoever has
the tune, one octave lower: it is the only place where the band doubles it, because Mozart wrote a call and not a melody, and a call is given all together.
After it, second violins and violas are the engine, in eighths, that he never lets stop; the cellos sing; and the basses pluck in the second half, that is a gallantry."""

from bt.band import legato

HALL = 1.7
LOUDNESS = -20
ROUND = (42, 4)
WHY = "It is the first theme of the movement, said twice, and a serenade is played as long as there are people in the garden. The two bars after the last note are for the last time only."
CODA = "ours"


def write(s, _):
    p = s.play

    def engine(at, bars, level, dyn="p", who=("violins_short", "violas_short")):
        """Eighths in the middle, one chord for every half bar: `[high low]` for each section"""
        for inst, k in zip(who, (0, 1), strict=True):
            line = " | ".join(" ".join(f"{h[k]}:.5. {h[k]}. {h[k]}. {h[k]}." for h in bar) for bar in bars)
            p(inst, f"{dyn} {line}", at, level=level)

    def bass(at, line, level, who=("cellos_short", "basses_short")):
        for inst in who:
            p(inst, line, at, level=level)

    G, D7, C = ("[b3 d4]", "[g3 d4]"), ("[c4 d4]", "[f#3 c4]"), ("[c4 e4]", "[g3 e4]")
    DA = ("[a3 c4]", "[f#3 d4]")

    # 0-3: the lamps are lit
    engine(0, [(G, G), (C, C), (G, G), (D7, D7)], 0.36, "pp")
    bass(0, "pp g2:1. r:3 | g2:1. r:3 | g2:1. r:3 | p < d3:.5. d3. d3. d3. d3:1. r", 0.46)
    p(
        "violins",
        "r:1 pp < (b4:.5 c5 b4 a4 b4:1 | > c5:2.8) r:1.2 | r:1 pp < (d5:.5 e5 d5 c5 b4:1 | > a4:2.8) r:1.2",
        0,
    )

    # 4-7: silence, please
    def call(at, level):
        tune = "f {g}:1. r:.5 {d}:.5. {g}:1. r:.5 {d}:.5. | {g}:.5. {d}. {g}. {b}. {D}:1. r | {c}:1. r:.5 {a}:.5. {c}:1. r:.5 {a}:.5. | {c}:.5. {a}. {f}. {a}. {d}:1. r"
        low = dict(g="g3", d="d3", b="b3", D="d4", c="c4", a="a3", f="f#3")
        p("violas_short", tune.format(**low), at, level=level)
        p("cellos_short", tune.format(**low), at, level=level)
        deep = dict(g="g2", d="d2", b="b2", D="d3", c="c3", a="a2", f="f#2")
        p("basses_short", tune.format(**deep), at, level=level)
        p(
            "violins_short",
            "f [b3 g4]:1. r:3 | r:2 [d4 b4]:1. r | [c4 a4]:1. r:3 | r:2 [a3 f#4]:1. r",
            at,
            level=level,
        )

    call(4, 0.6)

    # 8-13: and the engine starts
    eights = [(G, G), (D7, D7), (G, G), (D7, D7), (G, G), (G, G)]
    engine(8, eights, 0.42)
    bass(8, "p g2:1. r:3 | g2:1. r:3 | g2:1. r:3 | g2:1. r:3 | g2:.5. g2. g2. g2. b2. b2. b2. b2. | g2. g2. g2. g2. b2:1. r", 0.46)  # fmt: skip
    p("cellos", legato("pp < d3:4 | > c3 | < d3 | > c3:3.8 r:.2"), 8)

    # 14-22: a bow, and the same one softer
    dance = [(G, C), (DA, G), (D7, D7), (G, G)]
    engine(14, dance, 0.42)
    bass(14, "mp g2:1. r c3. r | f#2. r g2. r | d3. r d2. r | g2. r g2. r", 0.5)
    p("violas", legato("p < b3:2 g3 | > a3 b3 | < f#3 a3 | > b3:1.8 r:2.2"), 14)
    engine(18, dance, 0.4, "pp", ("violins_pizz", "violas_pizz"))
    bass(18, "p g2:1 r c3 r | f#2 r g2 r | d3 r d2 r | g2 r g2 r", 0.48, ("cellos_pizz", "basses_pizz"))
    p("violins_short", "r:2 p b4:.5. c5. b4. a4. | b4:1. r:3", 21, level=0.42)
    bass(22, "p r:2 < d3:.5. d3. d3. d3.", 0.5)
    p("violas_short", "p r:2 < [f#3 c4]:.5. [f#3 c4]. [f#3 c4]. [f#3 c4].", 22, level=0.44)

    # 23-26: the call, for those who were still talking
    call(23, 0.62)

    # 27-32: under the trees: the cellos sing it back
    engine(27, eights, 0.4, "p", ("violins_pizz", "violas_short"))
    bass(27, "p g2:1 r:3 | g2:1 r:3 | g2:1 r:3 | g2:1 r:3 | g2:1 r b2 r | g2 r b2 r", 0.48, ("basses_pizz",))
    p("cellos", legato("p < b2:2 d3 | > c3 a2 | < b2 d3 | > a2 c3 | < b2 g3 | > d3:2.8 r:1.2"), 27)

    # 33-36: the bow, plucked; and one violin that has something to add
    engine(33, dance, 0.42, "p", ("violins_pizz", "violas_pizz"))
    bass(33, "p g2:1 r c3 r | f#2 r g2 r | d3 r d2 r | g2 r g2 r", 0.5, ("cellos_pizz", "basses_pizz"))
    p("violin", "r:4 | r:2 pp < (d5:1 g5 | > f#5:2 a5 | g5:1.8) r:2.2", 33)

    # 37-41: and all of them
    engine(37, dance, 0.5, "mf")
    bass(37, "mf g2:1. r c3. r | f#2. r g2. r | d3. r d2. r | g2. r g2. r", 0.56)
    p("violins", legato("p < g4:2 g4 | > a4 d5 | < c5 a4 | > g4:1.8 r:2.2"), 37)
    p("cellos", legato("p < b2:2 e3 | > d3 b2 | < a2 c3 | > b2:1.8 r:2.2"), 37)
    p("violins", "mp r:1 < (b4:.5 c5 b4 a4 b4 d5 | > g5:1.8) r:2.2", 41)
    engine(41, [(G, G)], 0.44)
    bass(41, "mp g2:1. r b2. r", 0.52)

    # 42-43: three bows, and good night
    for inst, a, b in (("violins_short", "[b3 g4]", "[a3 f#4]"), ("violas_short", "[g3 d4]", "[f#3 c4]"), ("cellos_short", "[g2 d3]", "d3"), ("basses_short", "g2", "d2")):  # fmt: skip
        p(inst, f"mf {a}:1. r {b}. r | {a}. r {a}. r", 42, level=0.56)

    s.trim |= {
        "violins": -7,
        "violins_short": -3,
        "violin": -7,
        "violas": -2,
        "cellos": -2,
        "basses_short": -3,
        "cellos_short": -3,
    }
    s.dynamics(
        [
            (0, 0.95),
            (3, 0.95),
            (4, 0.52),
            (7, 0.52),
            (8, 0.92),
            (22, 0.92),
            (23, 0.52),
            (26, 0.52),
            (27, 0.92),
            (36, 0.92),
            (37, 0.72),
            (43, 0.68),
        ]
    )
