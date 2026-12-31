"""Pomp and Circumstance, the slow tune: a school hall that is still empty with somebody at the piano, the strings that take their seats, and the doors that open.
What the band says of its own are four notes, E G A G, of the cellos: they are heard before the tune, and against it.

Who plays, and why. Piano: it is the one that is in the halls where people walk in to this tune, and it gives the step. Cellos: the first to join, because there
the tune begins low and warm. Violins, violas, double basses and bassoon: the orchestra of Elgar, that takes the step from the piano the second time. Horns,
timpani, a cymbal and an organ: he keeps them for the great ending, organ included, and here they wait for it too."""

from bt.band import legato

HALL = 2.8
ROUND = (44, 4)
WHY = "People walk in until everybody is inside, and whoever plays begins again as many times as it takes. The four bars after it are for the last time only."
CODA = "ours"

C, G7, AM, F = "[e3 g3 c4]", "[f3 g3 b3]", "[e3 a3 c4]", "[f3 a3 c4]"
D7, G, EM, C7 = "[f#3 a3 c4]", "[d3 g3 b3]", "[e3 g3 b3]", "[e3 g3 bb3]"
# one step for each beat: two notes below, and the chord
ONE = [
    ("c3 g2", C),
    ("b2 g2", G7),
    ("a2 e2", AM),
    ("g2 e2", C),
    ("f2 a2", F),
    ("g2 e2", C),
    ("d2 f#2", D7),
    ("g2 b2", G),
]
TWO = [
    ("c3 g2", C),
    ("d3 a2", D7),
    ("b2 g2", G),
    ("e2 g2", EM),
    ("a2 c3", AM),
    ("d3 d2", D7),
    ("g2 d2", G),
    ("g2 f2", G7),
]
THREE = ONE + [("c3 g2", C), ("d3 a2", D7), ("b2 g2", G), ("b2 g2", G)]
FOUR = [("a2 f2", F), ("g2 b2", G7), ("c3 g2", C), ("bb2 g2", C7), ("a2 f2", F), ("g2 b2", G7), ("c3 e2", C), ("a2 g2", AM), ("f2 a2", F), ("g2 g2", G7), ("c3 g2", C)]  # fmt: skip


def write(s, _):
    p = s.play
    bars = " | ".join

    def low(line):
        return bars("{}:1 {}".format(*x.split()) for x, _ in line)

    def step(line, at, level, dyn="p"):
        p("piano", f"{dyn} " + low(line), at, level=level)
        p("piano", f"{dyn} " + bars(f"{c}:.9 r:.1 {c}:.9 r:.1" for _, c in line), at, level=level * 0.8)

    # 0-3: the empty hall
    step([("c3 g2", C), ("f2 a2", F), ("g2 e2", C), ("g2 g2", G7)], 0, 0.5)
    p("cellos", "ppp < (e3:1 g3 | pp a3:2 | > g3:1 e3 | d3:1.8) r:.2", 0)

    # 4-11: the piano, and nothing else
    step(ONE, 4, 0.52)

    # 12-19: the cellos, that were waiting
    step(TWO, 12, 0.5)
    p(
        "cellos",
        legato(
            "pp < g3:2 | p a3:1 f#3 | g3:2 | > b3:1 g3 | < a3:2 | mp f#3:1 a3 | > b3:2 | p g3:1 f3:.8 r:.2"
        ),
        12,
    )
    p("violas", legato("ppp < e4:2 | pp d4 | d4 | > e4 | < e4 | p d4 | > d4 | d4:1.8 r:.2"), 12)

    # 20-31: the orchestra takes the step, and the piano is free to play around it
    p("cellos", legato("p " + low(THREE)), 20)
    p(
        "basses_pizz",
        "p c2:1 r | b1 r | a1 r | g1 r | f1 r | g1 r | d2 r | g1 r | c2 r | d2 r | b1 r | b1 r",
        20,
        level=0.42,
    )
    p(
        "violas",
        legato(
            "pp < c4:2 | b3 | p c4 | > c4 | < a3 | g3 | a3 | > b3:1.8 r:.2 | pp < c4:2 | p c4 | d4 | > d4:1.8 r:.2"
        ),
        20,
    )
    p(
        "violins",
        legato(
            "pp < g4:2 | f4 | p e4 | > e4 | < c4 | c4 | a3 | > b3:1.8 r:.2 | pp < g4:2 | p c5 | b4 | mp < g4:1 b4:.9 r:.1"
        ),
        20,
    )
    p(
        "bassoon",
        "pp < (e3:1 g3 | p a3:2 | > a3:1 g3 | e3:1.8) r:.2 | pp < (f3:1 a3 | p g3:2 | > f#3:1 a3 | g3:1.8) r:.2 | pp < (e3:1 g3 | p a3:2 | g3 | mp g3:1.8) r:.2",
        20,
    )
    s.add(
        "piano",
        s.harmony("C | G7 | Am | C | F | C | D7 | G | C | D7 | G | G", 20).arpeggio(52, 79, "0 1 2 3"),
        level=0.4,
    )
    p("horn", "r:2 | r | ppp < (b3:2 | p d4:1 b3:.9) r:.1", 28)
    p("timpani_roll", "ppp < g2:1.9 r:.1", 31)
    s.beat("cymbal_swell", "x...", 31, 1, level=0.26)

    # 32-43: the doors
    step(FOUR, 32, 0.56, "mf")
    p("piano", "mf [c2 c3]:2", 43, level=0.5)
    p("cellos", legato("mf " + low(FOUR) + " | c3:1.8 r:.2"), 32)
    p(
        "basses",
        "mf (a1:2 | g1 | c2 | bb1:1.9) r:.1 | (a1:2 | g1 | c2 | a1:1.9) r:.1 | (f1:2 | g1 | c2:3.8) r:.2",
        32,
    )
    p("violas", legato("mp < c4:2 | d4 | e4 | > e4 | < f4 | f4 | mf e4 | e4 | < f4 | f4 | > e4:3.8 r:.2"), 32)
    p(
        "violins",
        legato(
            "mp < a4:2 | b4:1 g4 | mf c5:2 | > bb4 | < c5 | f5 | mf e5 | > e5 | < f5 | b4 | > e5:3.8 r:.2"
        ),
        32,
    )
    p(
        "horn",
        "mp < (a3:2 | b3 | mf c4 | > bb3:1.9) r:.1 | mp < (a3:2 | b3 | mf c4 | > c4:1.9) r:.1 | mp < (c4:1 a3 | mf b3:2 | > c4:3.8) r:.2",
        32,
    )
    p("bassoon", "mp < (f3:1 a3 | > g3:1.9) r:.1", 32)
    p(
        "organ",
        "pp < [f3 a3 c4]:2 | [g3 b3 d4] | p [g3 c4 e4] | [g3 bb3 e4] | [a3 c4 f4] | [g3 b3 f4] | [g3 c4 e4] | [a3 c4 e4] | < [a3 c4 f4] | [g3 b3 f4] | > [g3 c4 e4]:3.8 r:.2",
        32,
    )
    p(
        "timpani",
        "mf c3:1 r | g2 r | c3 r | c3 r | r r | g2 r | c3 r | r r | r r | g2 g2:.5 g2 | mf c3:1 r | c3:1 r",
        32,
        level=0.4,
    )
    s.beat("crash", "x...", 32, 1, level=0.16)

    # 44-47: and those who are left
    p(
        "piano",
        "mp [f2 c3 f3 a3]:2 | p [c2 c3 g3]:1 [e3 g3 c4] | [g2 c3]:1 [e3 g3 c4] | [c2 c3 e3 g3 c4]!:2",
        44,
        level=0.5,
    )
    p("cellos", "p < (f3:1 a3 | > g3:2 | pp e3:3.6) r:.4", 44)
    p("violins", legato("p > a4:2 | g4 | pp g4:3.6 r:.4"), 44)
    p("violas", legato("p > c4:2 | c4 | pp c4:3.6 r:.4"), 44)

    s.trim |= {
        "violins": -3,
        "violas": -1,
        "cellos": 0,
        "basses": -4,
        "horn": -4,
        "bassoon": -4,
        "organ": -5,
        "piano": -3,
    }
    s.dynamics([(0, 0.95), (12, 0.92), (20, 0.88), (31, 0.84), (32, 0.6), (43, 0.65), (44, 0.92)])
