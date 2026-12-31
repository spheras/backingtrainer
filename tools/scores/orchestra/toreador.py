"""The Toreador: he is heard from the street, with a small march and nobody else, and then the doors open and there is the whole square. What the band says of its
own is a call, D D D G, first far away and then in the middle of everything.

Who plays, and why. They are those of Bizet. Plucked strings and a bassoon: the refrain begins softly in the opera, over a march that hardly touches the floor.
Cellos: they sing where the tune turns to minor and thinks of a pair of dark eyes that watch him. Trumpet: the one of the bullring, that gives the orders there. Horns
and trombone: the square, the second time. Snare, cymbal, timpani and tambourine: it is a march, and it is Seville."""

from bt.band import legato

HALL = 1.9
LOUDNESS = -20.5
ROUND = (26, 2)
WHY = "It is the refrain, and everybody in the inn sings it again after each verse. The two bars after the last note are for the last time only."
CODA = "ours"

G, GB, D7, DF = ("g2", "[g3 b3 d4]"), ("b2", "[g3 b3 d4]"), ("d3", "[f#3 c4 d4]"), ("f#2", "[a3 c4 d4]")
C, D, BM, BF = ("c3", "[g3 c4 e4]"), ("d3", "[f#3 a3 d4]"), ("b2", "[f#3 b3 d4]"), ("f#2", "[f#3 a#3 c#4]")
AM, AE, GD, DD = ("a2", "[a3 c4 e4]"), ("e2", "[a3 c4 e4]"), ("d3", "[g3 b3 d4]"), ("d2", "[f#3 c4 d4]")
BB = ("f#2", "[f#3 b3 d4]")
LINE = [
    (G, GD),
    (G, GB),
    (DF, G),
    (C, D),
    (DD, DF),
    (G, GD),
    (BM, BF),
    (BM, BB),
    (AM, AE),
    (G, GB),
    (GD, DD),
    (G, GD),
]


def write(s, _):
    p = s.play
    bars = " | ".join

    def above(inst, chord):
        """The violins have nothing below A: they leave the lowest note to the others"""
        return "[" + chord.split(" ", 1)[1] if "violins" in inst and chord[1:3] in ("g3", "f#") else chord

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

    # 0-1: a street, and somebody who comes
    march([(G, GD), (DD, D7)], 0, ("cellos_pizz", "basses_pizz"), ("violas_pizz",), 0.5)
    p("trumpet_muted", "r:2 p d4:.5. d4:.25. d4. d4:.5. r | (g4:1.5 f#4:.5 d4:.9) r:1.1", 0)
    s.beat("snare_tap", "o...o.oo | o.ooo...", 0, 2, level=0.3)

    # 2-7: the march, that hardly touches the floor
    march(LINE[:6], 2, ("cellos_pizz", "basses_pizz"), ("violas_pizz", "violins_pizz"), 0.5)
    s.beat("snare_tap", "o...o.oo", 2, 6, level=0.24)
    p("bassoon", "r:4 | r | r | r:3 p d3:.5. c3. | b2:1. a2. f#2. d2. | g2:1. b2. d3. r", 2)

    # 8-13: a pair of dark eyes
    march(LINE[6:], 8, ("basses_pizz",), ("violas_pizz",), 0.46)
    p(
        "cellos",
        legato(
            "pp < b2:2 d3:1 c#3 | p b2:1 d3 f#3 d3 | > e3:2 c3 | b2:2 g2:1.9 r:.1 | p < b2:3 c3:1 | > b2:1.8 r:2.2"
        ),
        8,
    )
    p("clarinet", "r:3 pp < (d4:.5 e4 | > c4:2 a3:1.9) r:.1", 9)
    p("horn", "ppp < (d4:3 c#4:1 | pp > d4:3.8) r:.2", 8)
    p("trumpet_muted", "r:2 p d4:.5. d4:.25. d4. d4:.5. r", 13)
    s.beat("snare_tap", "o...o.oo | o.ooo.oo", 12, 2, level=0.3)
    p("timpani_roll", "r:2 ppp < d3:1.9 r:.1", 13)

    # 14-25: the doors open
    march(
        LINE[:6],
        14,
        ("cellos_short", "basses_short", "bassoon_short"),
        ("violins_short", "violas_short", "horn_short"),
        0.62,
        "mf",
    )
    s.beat("snare", "o...o.oo | o...o.oo | o...o.oo | o.ooo.oo", 14, 6, level=0.24)
    s.beat("tambourine", "..o...o.", 14, 6, level=0.32)
    s.beat("crash", "x.......", 14, 1, level=0.2)
    s.beat("bass_drum", "x...x...", 14, 6, level=0.24)
    p(
        "trombone",
        "p < (b2:2 d3 | > d3:3.8) r:.2 | p (c3:2 b2:1.8) r:.2 | (e3:2 d3:1.8) r:.2 | p < (a2:2 c3 | > b2:3.8) r:.2",
        14,
    )
    p(
        "horn",
        "p < (d4:2 b3 | > g3:3.8) r:.2 | p (a3:2 b3:1.8) r:.2 | (c4:2 a3:1.8) r:.2 | p < (f#3:2 a3 | > g3:3.8) r:.2",
        14,
    )
    p("trumpet", "r:3 p d4:.5. d4:.25. d4. | (f#4:2 d4:1.8) r:.2", 17, level=0.5)
    p(
        "timpani",
        "mp g2:1 r d3 r | g2 r r r | d3 r g2 r | r r d3 d3:.5 d3 | d3:1 r r r | g2 r d3 r",
        14,
        level=0.42,
    )

    march(LINE[6:9], 20, ("basses_short",), ("violas_short",), 0.54)
    p("cellos", legato("mp < b2:2 d3:1 c#3 | mf b2:1 d3 f#3 d3 | > e3:2 c3"), 20)
    p("violins", legato("p < d5:3 c#5:1 | mf d5:2 b4 | > c5:2 a4"), 20)
    p("horn", "p < (d4:3 c#4:1 | mp > d4:2 f#3 | a3:2 e3:1.8) r:.2", 20)
    p("clarinet", "r:3 p < (d4:.5 e4 | > c4:2 a3:1.9) r:.1", 21)

    march(
        LINE[9:],
        23,
        ("cellos_short", "basses_short", "bassoon_short"),
        ("violins_short", "violas_short", "horn_short"),
        0.64,
        "mf",
    )
    s.beat("snare", "o...o.oo | o.ooo.oo | o...x...", 23, 3, level=0.26)
    s.beat("tambourine", "..o...o.", 23, 2, level=0.32)
    s.beat("bass_drum", "x...x...", 23, 3, level=0.26)
    p("trombone", "mp (d3:2 b2 | > b2:3 c3:1 | b2:3.8) r:.2", 23)
    p("timpani", "mp g2:1 r g2 r | d3 r d3 d3:.5 d3 | g2:1 r d3 r", 23, level=0.44)
    s.beat("crash", "x.......", 25, 1, level=0.2)

    # 26-27: that call once more, and there
    p("trumpet", "mp d4:.5. d4:.25. d4. d4:.5. d4. g4:1.8 r:.2", 26, level=0.55)
    p("horn", "p b3:3.8 r:.2", 26)
    p("trombone", "p d3:3.8 r:.2", 26)
    p("timpani", "mp g2:1 r d3 d3:.5 d3 | mf g2:1 r:3", 26, level=0.46)
    s.beat("snare", "o.ooo.oo | x.......", 26, 2, level=0.26)
    for inst, chord in (("violins_short", "[b3 d4 g4]"), ("violas_short", "[g3 b3 d4]"), ("cellos_short", "[g2 d3]"), ("basses_short", "g1"), ("bassoon_short", "g2"), ("trombone_short", "d3"), ("horn_short", "[g3 b3]")):  # fmt: skip
        p(inst, f"mf {chord}:.8 r:3.2", 27, level=0.6)
    s.beat("crash", "x.......", 27, 1, level=0.18)

    s.trim |= {
        "trumpet": -6,
        "trumpet_muted": -7,
        "trombone": -6,
        "horn": -5,
        "cellos": -2,
        "violins": -7,
        "violins_short": -4,
        "clarinet": -4,
        "bassoon_short": -7,
        "horn_short": -4,
    }
    s.dynamics([(0, 0.95), (2, 0.95), (13, 0.92), (14, 0.6), (20, 0.8), (23, 0.64), (27, 0.6)])
