"""The Radetzky March: the last piece of a concert on the morning of the first of January. The orchestra begins as if it wanted to be heard by nobody, and the
people in the seats join in with their hands, first a few and then all of them. What the band says of its own is a knock at the door, three short notes and a long one.

Who plays, and why. They are those of a Vienna orchestra. Plucked and short strings: the soft parts of this march walk on their toes. Clarinet and bassoon: they
are the ones that talk below while the tune runs. Horns: they knock where the tune holds its two long notes, and nowhere else is there room. Trombone, timpani,
cymbal and bass drum: the parade, that comes in twice and goes away once. Snare: it is a march. Clapping hands: in Vienna the audience has played them for
a century, softly in the soft parts and with all its strength in the others; they are part of the piece."""

from bt.band import legato

HALL = 2.0
LOUDNESS = -21
ROUND = (52, 4)
WHY = "It is a parade that goes round the square: each part is said twice, and all of it can come back. The two bars after the last note are for the last time only."
CODA = "ours"

D, DA, DF = ("d3", "[f#3 a3 d4]"), ("a2", "[f#3 a3 d4]"), ("f#2", "[f#3 a3 d4]")
AS, AE, A, E = ("a2", "[g3 c#4 e4]"), ("e2", "[g3 c#4 e4]"), ("a2", "[a3 c#4 e4]"), ("e2", "[g#3 b3 d4]")
AC = ("c#3", "[a3 c#4 e4]")
ONE = [(D, DA), (D, DA), (D, DA), (D, DF), (AS, AE), (D, DA), (A, E), (A, AE)]
TWO = [(D, DA), (D, DA), (D, DA), (D, DF), (E, AC), (D, DF), (AS, AE), (D, DA)]
UNDER = (
    "p < d3:4 | f#3:2 a3 | > d3:4 | f#3:2 a3 | < g3:4 | > f#3:2 d3 | c#3:2 d3 | c#3:3 r:1",
    "p < d3:4 | f#3:2 a3 | > d3:4 | a3:2 f#3 | < e3:2 c#3 | d3:2 f#3 | > g3:2 e3 | f#3:2 d3:1 r",
)


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(inst, chord):
        """The violins have nothing below A: they leave the lowest note to the others"""
        return (
            "[" + chord.split(" ", 1)[1] if "violins" in inst and chord[1:3] in ("g3", "f#", "g#") else chord
        )

    def march(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{a[0]}:.5. r:1.5 {b[0]}:.5. r:1.5" for a, b in line), at, level=level)
        for inst in high:
            p(
                inst,
                f"{dyn} "
                + bars(f"r:1 {above(inst, a[1])}:.5. r:1.5 {above(inst, b[1])}:.5. r" for a, b in line),
                at,
                level=level * 0.75,
            )

    def knock(inst, at, dyn, level):
        """The tune holds two long notes, one bar after the other: there is the knock"""
        p(inst, f"{dyn} r:2.5 e4:.5. e4. e4. | r:2.5 d4:.5. d4. d4.", at, level=level)

    # 0-3: the knock, and everybody sits up
    for inst, chord, last in (("violins_short", "[a4 d5]", "[c#4 a4]"), ("violas_short", "[f#3 d4]", "[g3 e4]"), ("cellos_short", "d3", "a2"), ("basses_short", "d2", "a1"), ("horn_short", "[a3 d4]", "[a3 e4]"), ("bassoon_short", "d3", "a2")):  # fmt: skip
        p(inst, f"mf {chord}:.5. {chord}. {chord}. r {chord}:1. r | r:4 | {chord}:.5. {chord}. {chord}. r {chord}:1. r | mp {last}:1. r:3", 0, level=0.6)  # fmt: skip
    p("timpani", "r:4 | mp g2:.5 g2 g2 r g2:1 r | r:4 | a2:1 r:3", 0, level=0.46)
    p("horn_short", "r:4 | mp [b3 d4]:.5. [b3 d4]. [b3 d4]. r [b3 d4]:1. r | r:4 | r", 0, level=0.5)
    s.beat("snare", "o.....oo | oo.oo...", 2, 2, level=0.55)

    # 4-19: on their toes, and somebody taps with one finger
    march(ONE, 4, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    s.beat("snare_tap", "o...o.oo", 4, 8, level=0.2)
    march(TWO, 12, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    s.beat("snare_tap", "o...o.oo", 12, 7, level=0.24)
    p("bassoon", legato(UNDER[1].replace("p <", "pp <", 1)), 12)
    knock("horn_short", 16, "p", 0.44)
    s.beat("clap", "o...o...", 12, 8, level=0.16)

    # 20-35: the hands, and then the parade
    march(ONE, 20, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.5)
    s.beat("snare_tap", "o...o.oo", 20, 8, level=0.26)
    s.beat("clap", "o...o...", 20, 8, level=0.24)
    p(
        "clarinet",
        legato("pp < a3:4 | d4:2 f#4 | > a3:4 | d4:2 f#4 | < e4:4 | > d4:2 a3 | a3:2 g#3 | a3:3 r:1"),
        20,
    )
    p("timpani_roll", "r:2 ppp < a2:1.9 r:.1", 27)

    def parade(line, at, under, level):
        march(
            line,
            at,
            ("cellos_short", "basses_short", "bassoon_short"),
            ("violins_short", "violas_short", "horn_short"),
            level,
            "mf",
        )
        p("trombone", legato(under), at)
        s.beat("snare", "o...o.oo | o...o.oo | o...o.oo | o.ooo.oo", at, 7, level=0.6)
        s.beat("clap", "x...x...", at, 7, level=0.55)
        s.beat("clap", "x.x.x...", at + 7, 1, level=0.55)
        s.beat("bass_drum", "x...x...", at, 7, level=0.22)
        s.beat("crash", "x.......", at, 1, level=0.2)

    parade(TWO, 28, UNDER[1], 0.6)
    p("timpani", "mp d3:1 r a2 r | d3 r r r | d3 r a2 r | d3 r r r | r r a2 r | d3 r r r | a2 r a2 a2:.5 a2 | d3:1 a2 d3 r", 28, level=0.44)  # fmt: skip
    knock("trumpet", 32, "p", 0.5)

    # 36-43: it goes round the corner; only the fingers are left
    march(ONE, 36, ("basses_pizz",), ("violas_pizz",), 0.48)
    s.beat("clap", "o...o...", 36, 8, level=0.16)
    s.beat("triangle", "..o...o.", 36, 8, level=0.24)
    p("cellos", legato(UNDER[0].replace("p <", "pp <", 1)), 36)
    p("clarinet_short", "r:4 | p r:1 a4:.5. r f#4. r r:1 | r:4 | r:1 d4:.5. r f#4. r r:1 | r:1 c#4:.5. r e4. r r:1 | r:1 d4:.5. r f#4. r r:1 | r:4 | r", 36, level=0.4)  # fmt: skip
    s.beat("snare_roll", "o.......", 43, 1, level=0.5)
    p("timpani_roll", "r:1 ppp < a2:2.9 r:.1", 43)

    # 44-51: the whole street
    parade(TWO, 44, UNDER[1], 0.64)
    p("timpani", "mp d3:1 r a2 r | d3 r r r | d3 r a2 r | d3 r r r | r r a2 r | d3 r r r | a2 r a2 a2:.5 a2 | d3:1 a2 d3 r", 44, level=0.46)  # fmt: skip
    knock("trumpet", 48, "p", 0.55)
    p("violins", legato("p < d5:4 | f#5:2 d5 | a5:4 | f#5:2 d5:1.9 r:.1"), 44)
    s.beat("tambourine", "..o...o.", 44, 7, level=0.26)

    # 52-53: the knock once more, and hats in the air
    for inst, chord in (("violins_short", "[a4 d5 f#5]"), ("violas_short", "[f#3 a3 d4]"), ("cellos_short", "d3"), ("basses_short", "d2"), ("bassoon_short", "d3"), ("trombone_short", "[a2 d3]"), ("horn_short", "[a3 d4]"), ("trumpet_short", "[d4 f#4]")):  # fmt: skip
        p(inst, f"mf {chord}:.5. {chord}. {chord}. r {chord}:1. r | {chord}:1. r:3", 52, level=0.6)
    p("timpani", "mp d3:.5 d3 d3 r a2:1 a2:.5 a2 | mf d3:1 r:3", 52, level=0.48)
    s.beat("clap", "xxx.x... | x.......", 52, 2, level=0.55)
    s.beat("crash", "x.......", 53, 1, level=0.18)
    s.beat("bass_drum", "x...x... | x.......", 52, 2, level=0.24)

    s.trim |= {
        "trombone": -7,
        "trombone_short": -6,
        "trumpet": -8,
        "trumpet_short": -8,
        "horn_short": -4,
        "bassoon": -2,
        "bassoon_short": -7,
        "violins": -8,
        "violins_short": -4,
        "clarinet": -4,
        "cellos": -2,
    }
    s.dynamics(
        [
            (0, 0.7),
            (3, 0.7),
            (4, 0.95),
            (27, 0.95),
            (28, 0.58),
            (32, 0.46),
            (35, 0.52),
            (36, 0.95),
            (43, 0.95),
            (44, 0.62),
            (51, 0.56),
            (53, 0.56),
        ]
    )
