"""The Surprise: an orchestra on tiptoe, one chord that wakes up whoever was asleep, and then two people who wait for the next one, that never comes. What the
band says of its own are the steps: two notes, and a silence.

Who plays, and why. They are those of the symphony. Piano: Haydn directed these concerts in London sitting at one, and a piano knows how to go on tiptoe. Violins,
violas, cellos and double basses: first plucked and short, as he writes them when the tune is said again, and then bowed when it opens. Bassoon: it walks under the
second half, as his do. Horns, trumpet and timpani: they are there for one chord, and he makes them wait for it as well; they come back for the end."""

from bt.band import legato

HALL = 1.8
LOUDNESS = -21
ROUND = (68, 4)
WHY = "In the symphony the tune goes on for four variations. Each round has its chord, in its place; the four bars after the last note are for the last time only."
CODA = "ours"

F, FA, C7, CG = ("f2", "[a3 c4]"), ("a2", "[a3 c4]"), ("c3", "[g3 bb3]"), ("g2", "[bb3 e4]")
G7, GB, CC = ("g2", "[g3 b3]"), ("b2", "[g3 d4]"), ("c3", "[g3 c4]")
A = [(F, FA), (F, FA), (CG, C7), (C7, CG), (FA, F), (FA, F), (G7, GB)]


def write(s, _):
    p = s.play

    def steps(line, at, low, high, level, dyn="p"):
        """A note below, a chord in its silence"""
        p(low, f"{dyn} " + " | ".join(f"{a[0]}:.5. r {b[0]}. r" for a, b in line), at, level=level)
        p(high, f"{dyn} " + " | ".join(f"r:.5 {a[1]}. r {b[1]}." for a, b in line), at, level=level * 0.75)

    # 0-3: shh
    steps([(F, FA), (("bb2", "[bb3 d4]"), ("f2", "[bb3 d4]")), (FA, F), (C7, CG)], 0, "piano", "piano", 0.42)

    # 4-11: the piano, on tiptoe
    steps(A, 4, "piano", "piano", 0.44)
    p("piano", "p c3:.5. [g3 c4]. c2. r", 11, level=0.44)
    p("violas", "ppp < c4:2 | c4 | bb3:1.8 r:.2 | r:2", 4)
    p("violins_pizz", "r:1 p c5:.5 r", 11, level=0.3)

    # 12-19: softer still, plucked; and then…
    steps(A, 12, "cellos_pizz", "violas_pizz", 0.4)
    p("cellos_pizz", "p c3:.5 r r:1", 19, level=0.4)
    p("violas_pizz", "p r:.5 [g3 c4] r:1", 19, level=0.3)
    for inst, chord, level in (
        ("violins_short", "[g4 c5 e5]", 0.85), ("violas_short", "[g3 c4 e4]", 0.8), ("cellos_short", "[c3 g3]", 0.85), ("basses_short", "c2", 0.85),
        ("horn_short", "[g3 c4]", 0.7), ("trumpet_short", "[e4 g4]", 0.5), ("bassoon_short", "[c3 e3]", 0.6), ("timpani", "c3", 0.8),
        ("piano", "[c2 c3 g3 c4 e4]", 0.45),
    ):  # fmt: skip
        p(inst, f"r:1 f {chord}:.8 r:.2", 19, level=level)

    # 20-27: nothing has happened. The bows
    p(
        "violins",
        legato("pp < e4:1 f4 | e4:2 | f4:1 e4 | > f4:1.8 r:.2 | pp < f4:2 | p c5 | > bb4 | a4:1.4 r:.6"),
        20,
    )
    p(
        "violas",
        legato("pp < bb3:1 c4 | bb3:2 | a3:1 bb3 | > c4:1.8 r:.2 | pp < c4:2 | p f4 | > e4 | f4:1.4 r:.6"),
        20,
    )
    p(
        "cellos",
        legato("pp < g3:1 f3 | c3:2 | f3:1 g3 | > f3:1.8 r:.2 | pp < f3:2 | p a3 | > c4:1 bb3 | a3:1.4 r:.6"),
        20,
    )
    p("basses_pizz", "p c2:1 f2 | c2 r | f2 c2 | f2 r | f2 r | a2 r | c2 r | f2 r", 20, level=0.44)

    # 28-35: the same, and a bassoon that walks
    p(
        "bassoon",
        """p e3:.5. g3. f3. a3. | c3:.5. e3. g3. e3. | f3:.5. a3. c3. e3. | f3:.5. c3. f3. r
     | f3:.5. a3. c3. f3. | a3:.5. f3. c3. f3. | c3:.5. e3. g3. bb3. | a3:.5. f3. r:1""",
        28,
    )
    p(
        "violins",
        legato("pp < bb4:1 c5 | bb4:2 | a4:1 g4 | > c5:1.8 r:.2 | pp < a4:2 | p a4 | > bb4 | a4:1.4 r:.6"),
        28,
    )
    p(
        "violas_pizz",
        "p r:.5 [bb3 e4] r [c4 f4] | r [bb3 e4] r [bb3 e4] | r [a3 c4] r [g3 bb3] | r [a3 c4] r r | r [a3 c4] r [a3 c4] | r [c4 f4] r [c4 f4] | r [bb3 e4] r [bb3 e4] | r [a3 c4] r:1",
        28,
        level=0.36,
    )

    # 36-43: again on tiptoe. The piano cannot keep its fingers still
    steps(A, 36, "cellos_pizz", "violas_pizz", 0.42)
    p(
        "piano",
        """p f4:.25 c4 a3 c4 f4 c4 a3 c4 | c4 a3 f3 a3 c4 a3 f3 a3 | bb3 g3 e3 g3 bb3 g3 e3 g3 | g3 e3 c3 e3 g3 bb3 g3 e3
     | f3 a3 c4 a3 f3 a3 c4 a3 | f3 a3 c4 a3 f3 a3 c4 a3 | g3 b3 d4 b3 g3 b3 d4 b3 | c4:.5. g3. c3. r""",
        36,
        level=0.36,
    )
    p("cellos_pizz", "p c3:.5 r c2 r", 43, level=0.42)

    # 44-51: now the violins run, everybody expects the chord, and there is nothing
    steps(A, 44, "cellos_pizz", "violas_pizz", 0.44)
    p(
        "violins",
        """pp < (f4:.25 g4 a4 bb4 c5 bb4 a4 g4) | (a4 bb4 c5 d5 c5 a4 g4 f4) | p (e4 f4 g4 a4 bb4 a4 g4 f4) | > (g4 f4 e4 d4 c4 d4 e4 g4)
     | pp < (f4 g4 a4 bb4 c5 bb4 a4 g4) | (a4 bb4 c5 d5 c5 a4 g4 f4) | mp (g4 a4 b4 c5 d5 c5 b4 a4) | > (g4 a4 b4 d5 c5:.5) r:.5""",
        44,
    )
    p("cellos_pizz", "p c3:.5 r r:1", 51, level=0.44)

    # 52-67: it opens, and those who were waiting come in
    p(
        "violins",
        legato("p < e4:1 f4 | e4:2 | f4:1 e4 | > f4:1.8 r:.2 | p < f4:2 | mp c5 | > bb4 | a4:1.4 r:.6"),
        52,
    )
    p(
        "violas",
        legato("p < bb3:1 c4 | bb3:2 | a3:1 bb3 | > c4:1.8 r:.2 | p < c4:2 | mp f4 | > e4 | f4:1.4 r:.6"),
        52,
    )
    p(
        "cellos",
        legato("p < g3:1 f3 | c3:2 | f3:1 g3 | > f3:1.8 r:.2 | p < f3:2 | mp a3 | > c4:1 bb3 | a3:1.4 r:.6"),
        52,
    )
    p("basses_pizz", "p c2:1 f2 | c2 r | f2 c2 | f2 r | f2 r | a2 r | c2 r | f2 r", 52, level=0.48)
    p(
        "violins",
        legato(
            "mp < bb4:1 c5 | bb4:2 | a4:1 g4 | > c5:1.8 r:.2 | mp < a4:2 | mf c5 | > bb4 | mp a4:1.4 r:.6"
        ),
        60,
    )
    p(
        "violas",
        legato("mp < e4:1 f4 | e4:2 | c4:1 bb3 | > a3:1.8 r:.2 | mp < c4:2 | mf f4 | > e4 | mp c4:1.4 r:.6"),
        60,
    )
    p(
        "cellos",
        legato("mp < c3:1 f3 | c3:2 | f3:1 e3 | > f3:1.8 r:.2 | mp < f3:2 | mf a3 | > c3 | mp f3:1.4 r:.6"),
        60,
    )
    p(
        "basses",
        legato("p < c2:1 f2 | c2:2 | f2:1 c2 | > f2:1.8 r:.2 | p < f2:2 | mp a2 | > c2 | p f2:1.4 r:.6"),
        60,
    )
    p(
        "bassoon",
        """mp e3:.5. g3. f3. a3. | c3:.5. e3. g3. e3. | f3:.5. a3. c3. e3. | f3:.5. c3. f3. r
     | f3:.5. a3. c3. f3. | a3:.5. f3. c3. f3. | c3:.5. e3. g3. bb3. | a3:.5. f3. r:1""",
        60,
    )
    p(
        "horn",
        "pp < (g3:1 a3 | g3:2 | a3:1 g3 | > a3:1.8) r:.2 | pp < (a3:2 | mp c4 | > bb3 | p a3:1.4) r:.6",
        60,
    )
    p("timpani", "r:2 | r | r | r | p f2:1 f2:.5 f2 | f2:1 r | c3:1 c3:.5 c3 | mp f2:1 r", 60, level=0.42)

    # 68-71: they go away on tiptoe… all but one
    p("piano", "p f3:.5. f3. a3. a3. | c4:.5. c4. a3. r | pp c3:.5. r [g3 bb3]. r", 68, level=0.4)
    p("cellos_pizz", "p f2:.5 r a2 r | f2 r f2 r | c3 r r:1", 68, level=0.38)
    for inst, chord, level in (
        ("violins_short", "[a4 c5 f5]", 0.62), ("violas_short", "[a3 c4 f4]", 0.6), ("cellos_short", "[f2 c3]", 0.62), ("basses_short", "f1", 0.6),
        ("horn_short", "[a3 c4]", 0.5), ("timpani", "f2", 0.55), ("piano", "[f2 c3 a3 c4 f4]", 0.55),
    ):  # fmt: skip
        p(inst, f"mf {chord}:.8 r:1.2", 71, level=level)

    s.trim |= {
        "violins": -5,
        "violas": -4,
        "cellos": -3,
        "horn": -5,
        "bassoon_short": -10,
        "violins_short": -3,
        "violas_short": -8,
        "cellos_short": -8,
        "basses_short": -4,
        "horn_short": -8,
        "trumpet_short": -8,
        "piano": -5,
    }
    s.dynamics(
        [
            (0, 0.95),
            (18, 0.95),
            (19, 0.36),
            (20, 0.92),
            (36, 0.95),
            (52, 0.88),
            (59, 0.84),
            (60, 0.76),
            (67, 0.8),
            (68, 0.95),
            (70, 0.9),
            (71, 0.5),
        ]
    )
