"""Hungarian Dance no. 5: an inn on the plain, late. The tune holds its long notes with its chin up, and the band runs behind it, stops dead when it stops, and
runs again. What the band says of its own is that run, D E F G A, that comes always where the tune is holding a note.

Who plays, and why. Brahms had it from the bands of the inns, that were violins, a clarinet and a bass, and those begin it. Basses and cellos, plucked, on the beat,
violins and violas after it: it is how those bands accompany, the bass and the one who is always late. Clarinet: it is the second voice there. Violins with the bow:
they have the runs. Bassoon, horns, trumpet, timpani, triangle and cymbal: those of the orchestra that plays it in the concerts, for the second time."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -20.5
ROUND = (36, 4)
WHY = "It is a dance of an inn, and it is asked for again. The tune ends on its own note in bar 36; the four bars after it are for the last time only."
CODA = "ours"

D, DA, DF, D7 = ("d3", "[f3 a3 d4]"), ("a2", "[f3 a3 d4]"), ("f2", "[f3 a3 d4]"), ("f#2", "[f#3 c4 d4]")
G, GB, GD = ("g2", "[g3 bb3 d4]"), ("bb2", "[g3 bb3 d4]"), ("d3", "[g3 bb3 d4]")
A, AE, AC = ("a2", "[g3 c#4 e4]"), ("e2", "[g3 c#4 e4]"), ("c#3", "[g3 a3 e4]")
FIRST = [(D, DA), (D, DF), (AE, A), (D, D7)]
HIGH = [(D, DA), (DF, D), (AC, A), (D, D7)]
LAST = [(G, GB), (DA, D), (A, A), (D, DA)]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(chord):
        """The violins have nothing below A: they leave the lowest note to the violas"""
        return "[" + chord.split(" ", 1)[1] if chord[1:3] in ("g3", "f3", "f#") else chord

    def late(line, at, low, high, level, dyn="p"):
        for inst in low:
            p(inst, f"{dyn} " + bars(f"{a[0]}:.5. r:1.5 {b[0]}:.5. r:1.5" for a, b in line), at, level=level)
        for inst in high:
            f = above if "violins" in inst else str
            p(inst, f"{dyn} " + bars(f"r:1 {f(a[1])}:.5. r:1.5 {f(b[1])}:.5. r" for a, b in line), at, level=level * 0.75)  # fmt: skip

    # 0-3: somebody at the back tries the strings, and the inn turns round
    late([(D, DA), (G, GB), (DA, D)], 0, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.52)
    p(
        "clarinet",
        "p < (d4:1.5 e4:.5 f4:1 g4 | > bb4:2 g4:1.8) r:.2 | p < (a4:1.5 g4:.5 f4:1 e4 | > c#4:2.8) r:1.2",
        0,
    )
    p("cellos_pizz", "p a2:.5 r:3.5", 3, level=0.52)
    p("basses_pizz", "p a2:.5 r:3.5", 3, level=0.46)
    p("violins", "r:2 pp < (e4:.25 f4 g4 a4 bb4 c#5 d5 e5)", 3)

    # 4-11: the bass, and those who are always late
    late(FIRST, 4, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    late(LAST, 8, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    p(
        "violins",
        "r:1 pp < (d4:.25 e4 f4 g4 a4:.9) r:1.1 | r:4 | r:1 pp < (e4:.25 f4 g4 a4 g4:.9) r:1.1 | r:4",
        4,
    )
    p("clarinet", "pp < (d4:2 f#4:1.8) r:.2 | p < (g4:3 > f4:.9) r:.1 | r:4 | r", 7)
    p("violins", "r:1 pp < (d4:.25 e4 f4 g4 a4:.9) r:1.1", 9)
    p("violins", "r:1 pp < (d4:.25 e4 f4 g4 a4 bb4 c#5 d5:.9) r:.35", 11)

    # 12-19: the tune goes up to the ceiling
    late(HIGH[:3], 12, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.5)
    late([(D, DF)], 15, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.5)
    late(LAST, 16, ("cellos_short", "basses_pizz"), ("violas_short", "violins_pizz"), 0.5)
    p("clarinet", legato("p < d4:4 | f4:3 d4:1 | > c#4:3 e4:1 | d4:3.8 r:.2"), 12)
    p("bassoon", legato("ppp < bb2:3 a2:1 | > f2:3.8 r:.2 | p c#3:3 a2:1 | d3:2.8 r:1.2"), 16)
    p("violins", "r:1 p < (a4:.25 b4 c#5 d5 e5:.9) r:1.1 | r:1 p < (d5:.25 e5 f5 e5 d5:.9) r:1.1", 14)
    p("violins", "r:1 pp < (d4:.25 e4 f4 g4 a4:.9) r:1.1", 17)
    s.beat("triangle", "..o...o.", 12, 4, level=0.24)

    # 20-27: closer, and lower: the one of the cello tells it to somebody
    late(FIRST, 20, ("basses_pizz",), ("violas_pizz",), 0.48)
    late(LAST, 24, ("basses_pizz",), ("violas_pizz",), 0.48)
    p(
        "cellos",
        legato(
            "pp < f3:3 e3:1 | > d3:3 f3:1 | < e3:3 g3:1 | f3:2 f#3 | p < g3:3 bb3:1 | > a3:3 f3:1 | e3:2 c#3 | d3:2.8 r:1.2"
        ),
        20,
    )
    p("violins", "r:4 | r | r | r:1 pp < (d4:.25 e4 f#4 g4 a4:.9) r:1.1", 20)
    p("horn", "ppp < d4:3.8 r:.2 | pp < d4:3.8 r:.2", 24)
    p("timpani_roll", "r:1 ppp < d3:2.9 r:.1", 27)
    p("violins", "r:1 pp < (d4:.25 e4 f4 g4 a4 bb4 c#5 d5:.9) r:.35", 27)

    # 28-35: the tables are pushed back
    low, high = (
        ("cellos_short", "basses_short", "bassoon_short"),
        ("violins_short", "violas_short", "horn_short"),
    )
    late(HIGH[:3], 28, low, high, 0.6, "mf")
    late([(D, DF)], 31, low, high, 0.6, "mf")
    late(LAST, 32, low, high, 0.6, "mf")
    p("violins", "r:1 mp < (d5:.25 e5 f5 e5 d5:.9) r:1.1 | r:1 (f5:.25 e5 d5 e5 f5:.9) r:1.1 | r:1 (a4:.25 b4 c#5 d5 e5:.9) r:1.1 | r:1 (d5:.25 e5 f5 g5 a5:.9) r:1.1", 28)  # fmt: skip
    p("violins", "r:1 mp < (g4:.25 a4 bb4 c5 d5:.9) r:1.1 | r:1 (d5:.25 c5 bb4 a4 f4:.9) r:1.1", 32)
    p("trombone", legato("p < d3:3 f3:1 | > a3:3 f3:1 | < e3:3 c#3:1 | > d3:3.8 r:.2 | p < bb2:3 d3:1 | > f3:3 d3:1 | c#3:2 e3 | d3:1.8 r:2.2"), 28)  # fmt: skip
    p("trumpet", "r:1 p d4:.5. d4. d4:1. r", 31, level=0.5)
    p("timpani", "mp d3:1 r a2 r | d3 r a2 r | a2 r a2 r | d3 r d3 d3:.5 d3 | g2:1 r r r | a2 r d3 r | a2 r a2 a2:.5 a2 | d3:1 r r r", 28, level=0.44)  # fmt: skip
    s.beat("triangle", "..x...x.", 28, 7, level=0.28)
    s.beat("bass_drum", "x...x...", 28, 7, level=0.2)
    s.beat("crash", "x.......", 28, 1, level=0.2)
    s.beat("tambourine", "..o...oo", 28, 7, level=0.24)
    p("violins", "r:1 mp < (d4:.25 e4 f4 g4 a4 bb4 c#5 d5:.9) r:.35", 35)

    # 36-39: the run goes away on tiptoe… and the door
    late([(D, DA), (G, GB)], 36, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.48)
    p("violins", "r:1 pp (d4:.25 e4 f4 g4 a4:.9) r:1.1 | r:1 pp (g4:.25 a4 bb4 a4 g4:.9) r:1.1 | r:2 p < (a4:.25 b4 c#5 d5 e5 f5 g5 a5)", 36)  # fmt: skip
    for inst, one, two in (("violins_short", "[a3 c#4 g4]", "[a4 d5 f5]"), ("violas_short", "[g3 c#4 e4]", "[f3 a3 d4]"), ("cellos_short", "a2", "[d3 a3]"), ("basses_short", "a1", "d2"), ("bassoon_short", "a2", "d3"), ("horn_short", "[g3 c#4]", "[a3 d4]"), ("trombone_short", "e3", "[a2 d3]")):  # fmt: skip
        p(inst, f"mp {one}:.5. r:3.5 | mf r:1 {two}:.5. r:2.5", 38, level=0.58)
    p("timpani", "mp a2:1 r:3 | mf r:1 d3:1 r:2", 38, level=0.46)
    s.beat("crash", "..x.....", 39, 1, level=0.18)

    s.trim |= {
        "violins": -6,
        "violins_short": -4,
        "clarinet": -4,
        "bassoon": -5,
        "bassoon_short": -7,
        "horn": -4,
        "horn_short": -4,
        "trombone": -7,
        "trombone_short": -5,
        "trumpet": -7,
        "cellos": -2,
        "basses_pizz": -4,
    }
    s.dynamics(
        [
            (0, 0.95),
            (4, 0.95),
            (12, 0.9),
            (20, 0.95),
            (27, 0.95),
            (28, 0.58),
            (32, 0.5),
            (35, 0.5),
            (36, 0.92),
            (38, 0.66),
        ]
    )
