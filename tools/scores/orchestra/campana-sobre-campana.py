"""Bell upon bell: a guitar in the street, a group that joins it from door to door, and at the end every bell of the town. What the band says of its own
are two bells, D and B, ding and dong, and it is them that open and close.

Who plays, and why. It is a carol of Andalusia, where groups go round the streets before dawn with bells, guitars, tambourine and triangle to call
people to church. Guitar, tambourine, triangle and bells are theirs. Plucked violins and a plucked bass: in place of their bandurrias and lutes, that are
not among these sounds. The strings with their bows come in when the refrain is sung again, because by then the whole street is singing."""

from bt.band import legato

HALL = 2.2
ROUND = (50, 4)
WHY = "It has three verses, one for each bell. The tune ends on its own note; the four bars after it are for the last time only."
CODA = "ours"  # the carol ends with its refrain

G, D7, EM, D, A7 = "[g3 b3 d4]", "[f#3 c4 d4]", "[g3 b3 e4]", "[f#3 a3 d4]", "[g3 c#4 e4]"


def write(s, _):
    p = s.play

    def oompah(rows):
        return " | ".join(f"{a}:.5 {c} {b} {c}" for a, b, c in rows)

    def strummed(rows):
        return " | ".join(f"{a}:.5 {c}:.25 {c} {b}:.5 {c}" for a, b, c in rows)

    # 0-3: two bells, and the guitar that heard them
    p("bells", "mp d5:1 b4 | g4:2 | d5:1 b4 | a4:2", 0, level=0.44)
    p("guitar", "mp g2:.5 d3 g3 b3 | d3:.5 a3 c4 f#4", 2, level=0.46)

    # 4-11: the first verse: a guitar, and a plucked answer when the flute holds
    p(
        "guitar",
        "mp "
        + oompah(
            [
                ("g2", "d3", G),
                ("b2", "d3", G),
                ("a2", "d3", D7),
                ("d3", "a2", D7),
                ("f#2", "a2", D7),
                ("a2", "d3", D7),
                ("g2", "b2", G),
                ("d3", "g2", G),
            ]
        ),
        4,
        level=0.42,
    )
    p("violins_pizz", "r:.5 p f#4:.5 a4 c5", 7)
    p("violins_pizz", "r:1 p d5:.5 b4", 11)

    # 12-19: the bass and the others come out to the street
    p(
        "guitar",
        "mp g2:.5 d3 g3 b3 | b2:.5 g3 b3 d4 | a2:.5 f#3 c4 d4 | d3:.5 a3 c4 f#4 | f#2:.5 d3 a3 c4 | a2:.5 f#3 c4 d4 | g2:.5 d3 g3 b3 | g2:.5 b2 d3:1",
        12,
        level=0.42,
    )
    p(
        "violins_pizz",
        "p b4:.5 d5 b4 g4 | b4 a4 g4:1 | f#4:.5 a4 c5 a4 | f#4:1 r | c5:.5 a4 f#4 a4 | a4 f#4 d4:1 | d4:.5 g4 b4 g4 | b4:1 r",
        12,
    )
    p("basses_pizz", "p g1:2 | b1 | a1 | d2 | f#1 | a1 | g1 | g1:1 d2", 12)
    s.beat("tambourine", "..o. | ..oo", 12, 7, level=0.24)

    # 20-26: bell upon bell
    p("bells", "mp d5:2 | r | b4:2 | r | g4:2 | r | r:1 d5:1", 20, level=0.42)
    p(
        "guitar",
        "mp [g2 d3 b3 g4]!:2 | [c3 g3 e4]!:2 | [b2 g3 d4]!:2 | [a2 f#3 c4]!:2 | g2:.5 d3 g3 b3 | d3:.5 a3 c4 f#4 | g2:.5 d3 g3:1",
        20,
        level=0.42,
    )
    p("violins", legato("pp < b4:2 | p g4:1 c5 | b4:2 | a4:2 | > b4:1 g4 | a4:1 f#4 | pp g4:1.8 r:.2"), 20)
    p("violas", legato("pp < d4:2 | p e4:2 | d4:2 | c4:2 | > b3:2 | c4:2 | pp b3:1.8 r:.2"), 20)
    p("cellos", legato("pp < g3:2 | p c3:2 | b2:2 | a2:2 | > g2:2 | d3:2 | pp g2:1.8 r:.2"), 20)
    s.beat("triangle", "x...", 20, 6, level=0.22)

    # 27-34: the refrain: it is danced
    rows = [
        ("g2", "d3", G),
        ("b2", "g2", G),
        ("g2", "d3", G),
        ("e2", "b2", EM),
        ("d3", "a2", D),
        ("a2", "e3", A7),
        ("d3", "f#2", D7),
        ("g2", "d3", G),
    ]
    p("guitar", "mp " + strummed(rows), 27, level=0.36)
    p("basses_pizz", "mp g1:1 d2 | b1 g1 | g1 d2 | e2 b1 | d2 a1 | a1 e2 | d2 f#1 | g1:2", 27)
    p(
        "violins_pizz",
        "p r:1 g4:.5 b4 | r:1 d5:.5 b4 | r:1 b4:.5 g4 | r:1 e4:.5 g4 | r:1 f#4:.5 a4 | r:1 g4:.5 e4 | r:1 f#4:.5 a4 | r:1 d5:.5 b4",
        27,
    )
    s.beat("tambourine", "x.oo | x.o.", 27, 16, level=0.26)

    # 35-42: once more, and the whole street sings
    p("guitar", "mp " + " | ".join(f"[{a} {c[1:]}!:1 {b}:.5 {c}" for a, b, c in rows), 35, level=0.36)
    p("basses_pizz", "mp g1:2 | e2 | b1 | e2 | d2 | a1 | d2 | g1", 35)
    p(
        "violins",
        legato("p < d5:2 | e5:2 | mp g5:2 | e5:1 g5 | f#5:2 | e5:1 c#5 | > c5:1 a4 | p b4:1.8 r:.2"),
        35,
    )
    p("violas", legato("p < b3:2 | g3:2 | mp d4:2 | b3:2 | a3:2 | c#4:2 | > c4:2 | p b3:1.8 r:.2"), 35)
    p("cellos", legato("p < g3:2 | e3:2 | mp b2:2 | e3:2 | d3:2 | a2:2 | > d3:2 | p g2:1.8 r:.2"), 35)
    s.beat("triangle", "x..o", 35, 8, level=0.2)

    # 43-49: and the bells of all the towers
    p("bells", "mf d5:2 | r | b4:2 | r | g4:2 | r | d5:1 b4", 43, level=0.46)
    p(
        "glockenspiel",
        "p d6:1 b5 | r:2 | d6:1 b5 | r:2 | d6:1 b5 | r:2 | g6:2",
        43,
        level=0.3,
    )
    p(
        "guitar",
        "mf [g2 d3 b3 g4]!:1 d3:.5 g3 | [c3 g3 e4]!:1 g3:.5 c4 | [b2 g3 d4]!:1 g3:.5 b3 | [a2 f#3 c4]!:1 d3:.5 f#3 | g2:.5 d3 g3 b3 | d3:.5 a3 c4 f#4 | [g2 d3 b3]!:2",
        43,
        level=0.42,
    )
    p("basses_pizz", "mp g1:2 | c2 | b1 | a1 | g1 | d2 | g1", 43)
    p(
        "violins",
        legato("p < b4:2 | mp g4:1 c5 | b4:2 | mf a4:2 | > b4:1 g4 | mp a4:1 f#4 | p g4:1.8 r:.2"),
        43,
    )
    p("violas", legato("p < d4:2 | mp e4:2 | d4:2 | mf c4:2 | > b3:2 | mp c4:2 | p b3:1.8 r:.2"), 43)
    p("cellos", legato("p < g3:2 | mp c3:2 | b2:2 | mf a2:2 | > g2:2 | mp d3:2 | p g2:1.8 r:.2"), 43)
    s.beat("tambourine", "x.oo", 43, 6, level=0.24)

    # 50-53: they go up the street
    p("bells", "p d5:1 b4 | g4:2 | pp d5:1 b4 | g4:2", 50, level=0.34)
    p("guitar", "p g2:.5 d3 g3 b3 | g2:.5 d3 b3 d4 | g2:.5 d3 g3 b3 | [g2 d3 b3 g4]!:2", 50, level=0.4)

    s.trim |= {"guitar": -8, "violins_pizz": 3, "violins": -4, "bells": -2, "glockenspiel": -3}
    s.dynamics([(0, 0.95), (20, 0.9), (27, 0.9), (35, 0.9), (43, 0.95), (50, 0.9)])
