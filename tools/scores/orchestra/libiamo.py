"""The toast: a party in Paris, past midnight. Somebody stands up with a glass, sings to three or four friends, and by the end the whole room is singing.
What the band says of its own is the clink: two notes that touch, D and B, one after the other round the table.

Who plays, and why. They are those of Verdi. Plucked strings: in the opera they are all that there is under the voice, a waltz that hardly weighs. Cellos: they
answer from below whoever sings, as the soprano will do later. Clarinet and horn: the middle of the song, where it thinks for a moment that all this ends.
Violins with the bow, trombone, timpani, cymbal and bass drum: the guests, that come in only for the last verse. Triangle: the glasses."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20
ROUND = (54, 4)
WHY = "It is a toast: one sings it, then another one, and then all of them. The four bars after the last note are for the last time only."
CODA = "ours"

G, GB, GD = ("g2", "[g3 b3 d4]"), ("b2", "[g3 b3 d4]"), ("d3", "[g3 b3 d4]")
D7, DA, DF = ("d3", "[f#3 c4 d4]"), ("a2", "[f#3 c4 d4]"), ("f#2", "[a3 c4 d4]")
C, CG, CE = ("c3", "[g3 c4 e4]"), ("g2", "[g3 c4 e4]"), ("e2", "[g3 c4 e4]")
BF, F7, FC, BM = (
    ("f#2", "[f#3 b3 d4]"),
    ("f#2", "[f#3 a#3 e4]"),
    ("c#3", "[f#3 a#3 e4]"),
    ("b2", "[f#3 b3 d4]"),
)
SONG = [G, GD, G, GD, GB, GD, D7, DA, D7, G]
AGAIN = [G, GD, G, GB, GD, GB, DA, D7, DA, DF]
MIDDLE = [G, GD, C, CG, GB, GD, D7, DA, G, GB, C, CG, CE, BF, F7, FC, BM, D7]
ALL = [G, GD, G, GB, C, CE, GD, D7]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f#") else chord

    def waltz(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{x[0]}:.5. r:2.5" for x in line), at, level=level)
        for inst in high:
            f = above if "violins" in inst else str
            p(
                inst,
                f"{dyn} " + bars(f"r:1 {f(x[1])}:.5. r {f(x[1])}. r" for x in line),
                at,
                level=level * 0.7,
            )

    # 0-3: chairs, a laugh, and a knife that rings on a glass
    waltz([G, CE, GD, D7], 0, ("cellos_pizz", "basses_pizz"), ("violins_pizz", "violas_pizz"), 0.52)
    p("clarinet", "r:2 p < (d4:1 | > e4:2) d4:1 | (b4:2 a4:.5 g4 | > f#4:1.5) r", 0)
    s.beat("triangle", "x..... | ...... | x..... | ......", 0, 4, level=0.26)

    # 4-13: one voice, and a guitar made of an orchestra
    waltz(SONG, 4, ("cellos_pizz", "basses_pizz"), ("violins_pizz", "violas_pizz"), 0.5)
    p("horn", "ppp < d4:3~ | > d4:2.8 r:.2 | r:3", 8)
    p("bassoon", "p r:3 | r | r | ppp < (f#3:1 e3 d3 | > g3:1.8) r:1.2", 10)

    # 14-23: the same words, and somebody hums below
    waltz(AGAIN, 14, ("basses_pizz",), ("violins_pizz", "violas_pizz"), 0.5)
    p("cellos", legato("pp < b2:3 | d3 | g3 | > d3 | < b3 | > g3 | f#3 | a3 | < f#3 | > c3:1.8 r:1.2"), 14)
    s.beat("triangle", "x.....", 14, 1, level=0.22)
    s.beat("triangle", "x.....", 18, 1, level=0.22)

    # 24-41: for a moment it thinks that all this ends
    waltz(MIDDLE, 24, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.48)
    p("clarinet", legato("pp < d4:3 | > g4:1.8 r:1.2 | pp < g4:3 | > e4 | d4 | g4:1.8 r:1.2 | pp < f#4:3 | > c4 | d4 | b3:1.8 r:1.2"), 24)  # fmt: skip
    p("horn", legato("ppp < e4:3 | g4 | pp > e4 | d4 | < c#4 | > a#3 | b3:2.8 r:.2"), 34)
    p(
        "cellos",
        legato("ppp < g3:3 | c3 | pp > e3 | f#3 | < e3 | f#3 | p > d3:2.8 r:.2 | p < f#3:1 a3 c4:.9 r:.1"),
        34,
    )
    p("timpani_roll", "ppp < d3:2.9 r:.1", 41)
    p("bassoon", "r:1 ppp < (d3:1 f#3:.9) r:.1", 41)

    # 42-53: the whole room
    waltz(ALL, 42, ("cellos_short", "basses_short", "bassoon_short"), ("violins_short", "violas_short", "horn_short"), 0.58, "mf")  # fmt: skip
    p("violins", legato("p < d5:3 | g5 | > d5 | g5 | mp < g5 | > e5 | d5 | c5:2.8 r:.2"), 42)
    p("trombone", legato("p < b2:3 | d3 | > g3 | d3 | < e3 | > g3 | d3 | c3:2.8 r:.2"), 42)
    s.beat("crash", "x.....", 42, 1, level=0.2)
    s.beat("bass_drum", "x.....", 42, 12, level=0.2)
    s.beat("triangle", "..x.x.", 42, 8, level=0.26)
    s.beat("snare_tap", "..o.o.", 42, 8, level=0.22)
    p("timpani", "mp g2:1 r:2 | r:3 | g2:1 r:2 | r:3 | c3:1 r:2 | r:3 | d3:1 r:2 | d3:1 r:2", 42, level=0.44)
    for inst, a, b in (("violins_short", "[b3 d4]", "[a3 c4]"), ("violas_short", "[g3 d4]", "[f#3 d4]"), ("horn_short", "[g3 b3]", "[f#3 c4]"), ("cellos_short", "g2", "d3"), ("basses_short", "g1", "d2"), ("bassoon_short", "g2", "d3")):  # fmt: skip
        p(inst, f"mf {a}:1. {b}. {a}. | {b}. {a}. {b}. | {a}. r:2 | r:3", 50, level=0.54)
    p("timpani", "r:3 | mp d3:1 r d3 | mf g2:1 r:2 | r:3", 50, level=0.46)
    # The last note is held, and the clink goes round the table
    p("horn", "ppp < b3:3~ | pp b3:2.8 r:.2", 52)
    p("violins_pizz", "p r:1 d4:1 b4 | r:1 d5:1 b5", 52, level=0.5)
    s.beat("triangle", "..x...", 52, 2, level=0.3)

    # 54-57: to your health
    waltz([G, CE, D7], 54, ("cellos_short", "basses_short", "bassoon_short"), ("violas_short", "horn_short"), 0.52, "mp")  # fmt: skip
    p("violins", "mp < (b4:2 d5:1 | g5:2 e5:1 | > d5:1.5 c5:.5 a4:.9) r:.1", 54)
    for inst, chord in (("violins_short", "[b4 d5 g5]"), ("violas_short", "[g3 b3 d4]"), ("cellos_short", "[g2 d3]"), ("basses_short", "g1"), ("bassoon_short", "g2"), ("trombone_short", "[b2 d3]"), ("horn_short", "[g3 b3]")):  # fmt: skip
        p(inst, f"mf {chord}:1. r:2", 57, level=0.6)
    p("timpani", "r:3 | r | p < d3:.5 d3 d3 d3 d3 d3 | mf g2:1 r:2", 54, level=0.42)
    s.beat("triangle", "x.....", 54, 4, level=0.28)
    s.beat("crash", "x.....", 57, 1, level=0.18)

    s.trim |= {
        "trombone": -7,
        "trombone_short": -5,
        "horn": -3,
        "horn_short": -4,
        "bassoon_short": -7,
        "violins": -8,
        "violins_short": -4,
        "clarinet": -4,
        "bassoon": -5,
        "cellos": -2,
        "timpani": -2,
    }
    s.dynamics(
        [
            (0, 0.9),
            (4, 0.95),
            (24, 0.92),
            (41, 0.92),
            (42, 0.68),
            (46, 0.55),
            (49, 0.5),
            (51, 0.5),
            (52, 0.62),
            (57, 0.6),
        ]
    )
