"""The can-can: the gods are bored, and one of them begins to tap with a foot under the table. The next one joins in, and five minutes later nobody on that mountain
remembers what being serious was. What the band says of its own is a leap: a run of the violins that flies up where the tune lands on its long note.

Who plays, and why. They are those of a small theatre in Paris. Plucked strings and a bassoon: the foot under the table; the tune is low and whoever plays it must be
heard without pushing. Clarinet and horn: the first ones who get up. Violins with the bow: the leap, always when the flute rests on its note, and never against
it. Trombone, timpani, cymbal, snare, tambourine and bass drum: the pit of the theatre, that waits for the last two rounds, as it does there."""

from bt.band import legato

HALL = 1.5
LOUDNESS = -21
ROUND = (52, 4)
WHY = "It is a dance that begins again as long as there are legs. The four bars after the last note are for the last time only."
CODA = "ours"

D, A7 = ("d3", "a2", "[f#3 a3 d4]"), ("a2", "e2", "[g3 c#4 e4]")
AC = ("c#3", "a2", "[g3 a3 e4]")
DF = ("f#2", "a2", "[f#3 a3 d4]")
ONE = [D, AC, D, DF, A7, A7, D, A7]
TWO = [D, AC, D, DF, A7, A7]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f#") else chord

    def legs(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{x[0]}:.5. r {x[1]}. r" for x in line), at, level=level)
        for inst in high:
            f = above if "violins" in inst else str
            p(inst, f"{dyn} " + bars(f"r:.5 {f(x[2])}. r {f(x[2])}." for x in line), at, level=level * 0.72)

    def lands(at, low, high, level, dyn="p"):
        """The two bars that close: D A7 | D"""
        for inst in low:
            p(inst, f"{dyn} d3:.5. r a2. r | d3. r d3. r", at, level=level)
        for inst in high:
            a, b = ("[a3 d4]", "[c#4 e4]") if "violins" in inst else ("[f#3 a3]", "[g3 e4]")
            p(inst, f"{dyn} r:.5 {a}. r {b}. | r {a}. {a}. r", at, level=level * 0.72)

    soft, plucked = ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz")

    # 0-3: a foot under the table
    p("cellos_pizz", "p d3:.5 r:1.5 | g2:.5 r:1.5 | d3:.5 r a2 r | a2 a2 a2 r", 0, level=0.5)
    p("basses_pizz", "p d3:.5 r:1.5 | g2:.5 r:1.5 | d3:.5 r a2 r | a2 a2 a2 r", 0, level=0.4)
    p("bassoon_short", "r:2 | p r:1 b2:.5. d3. | f#3. d3. a2. r | r:2", 0, level=0.44)

    # 4-19: one, and then the one beside
    legs(ONE, 4, soft, ("violas_pizz",), 0.48)
    legs(TWO, 12, soft, plucked, 0.48)
    lands(18, soft, plucked, 0.48)
    p("violins", "r:.5 p < (d5:.25 e5 f#5 g5 a5:.5)", 19)
    p("bassoon", legato("ppp < f#3:2 | > g3 | < a3 | > f#3 | < c#3 | > e3 | f#3:1 c#3 | d3:.9 r:1.1"), 12)

    # 20-35: chairs that are pushed back
    legs(ONE, 20, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.46)
    legs(TWO, 28, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.48)
    lands(34, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.48)
    p("horn", legato("ppp < a3:2 | > g3 | < a3 | > d4 | < c#4 | > g3 | a3 | > g3:1.8 r:.2"), 20)
    p("clarinet", legato("ppp < f#4:2 | > e4 | < f#4 | > a4 | < g4 | > e4 | f#4:1 e4 | d4:.9 r:1.1"), 28)
    s.beat("triangle", "..o.", 20, 16, level=0.24)
    s.beat("snare_tap", "o.oo", 28, 7, level=0.2)
    p("violins", "r:.5 mp < (d5:.25 e5 f#5 g5 a5:.5)", 35)

    # 36-51: nobody is serious any more
    low, high = (
        ("cellos_short", "basses_short", "bassoon_short"),
        ("violins_short", "violas_short", "horn_short"),
    )
    legs(ONE, 36, low, high, 0.54, "mp")
    legs(TWO, 44, low, high, 0.58, "mf")
    lands(50, low, high, 0.58, "mf")
    under = "p < d3:2 | > c#3 | < d3 | > f#3 | < e3 | > c#3 | d3 | > c#3:1.8 r:.2"
    p("trombone", legato(under), 36)
    p("trombone", legato("p < d3:2 | > c#3 | < d3 | > f#3 | < e3 | > c#3 | d3:1 c#3 | d3:.9 r:1.1"), 44)
    p("timpani", "mp " + bars(["d3:1 r", "a2:1 r", "d3:1 r", "d3:1 r", "a2:1 r", "a2:1 r", "d3:1 r", "a2:.5 a2 a2 r"]), 36, level=0.4)  # fmt: skip
    p("timpani", "mp " + bars(["d3:1 r", "a2:1 r", "d3:1 r", "d3:1 r", "a2:1 r", "a2:1 r", "d3:1 a2", "d3:1 r"]), 44, level=0.42)  # fmt: skip
    s.beat("snare", "o.oo", 36, 15, level=0.8)
    s.beat("tambourine", "..o.", 36, 15, level=0.3)
    s.beat("bass_drum", "x...", 36, 16, level=0.22)
    s.beat("crash", "x...", 36, 1, level=0.18)
    s.beat("crash", "x...", 44, 1, level=0.18)
    p("violins", "r:.5 mp < (d5:.25 e5 f#5 g5 a5:.5)", 51)

    # 52-55: the last leg goes up
    legs([D, A7], 52, low, high, 0.58, "mf")
    p("violins", "r:.5 mp < (a4:.25 b4 c#5 d5 e5:.5) | r:.5 (a4:.25 b4 c#5 e5 g5:.5)", 52)
    for inst, chord in (("violins_short", "[a4 d5 f#5]"), ("violas_short", "[f#3 a3 d4]"), ("cellos_short", "d3"), ("basses_short", "d2"), ("bassoon_short", "d3"), ("trombone_short", "[a2 d3]"), ("horn_short", "[a3 d4]")):  # fmt: skip
        p(inst, f"mf {chord}:.5. r {chord}. {chord}. | {chord}:1. r", 54, level=0.6)
    p("timpani", "mp d3:1 r | a2 r | d3:.5 r d3 d3 | mf d3:1 r", 52, level=0.46)
    s.beat("snare", "o.oo | o.oo | x.xx | x...", 52, 4, level=0.7)
    s.beat("bass_drum", "x... | x... | x.xx | x...", 52, 4, level=0.24)
    s.beat("crash", "x...", 55, 1, level=0.18)

    s.trim |= {
        "violins": -8,
        "violins_short": -5,
        "trombone": -7,
        "trombone_short": -5,
        "horn": -5,
        "horn_short": -5,
        "bassoon": -4,
        "bassoon_short": -7,
        "clarinet": -6,
        "cellos_short": -2,
        "basses_pizz": -4,
    }
    s.dynamics([(0, 0.92), (35, 0.92), (36, 0.62), (43, 0.58), (44, 0.52), (51, 0.52), (53, 0.56), (55, 0.6)])
