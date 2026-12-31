"""Minuet in G: the harpsichord of a house, and then the court that would have danced it. What the band says of its own is the scale of the tune upside
down, five notes that come down: the harpsichord opens with it, and it answers the flute with it when that one holds its A.

Who plays, and why. Harpsichord: it is a piece for one, copied in the notebook that Anna Magdalena Bach had at home; the flute is its right hand, and
its left hand is here as Petzold wrote it, note by note (two copies in the public domain agree). Cellos and double basses: in those years they read the same line as the harpsichord. Violins,
violas and an oboe: Petzold worked for the court of Dresden, and dances were played there by strings and oboes."""

from bt.band import legato

HALL = 1.7
ROUND = (36, 4)
WHY = "It is a dance of two parts, and whoever dances goes on: after the second one, the first again. The last time it ends with the first."
CODA = "work"

A1 = "g3:2 a3:1 | b3:3 | c4:3 | b3:3 | a3:3 | g3:3 | d4:1 b3 g3 | d4:1 d3:.5 c4 b3 a3"
A2 = "b3:2 a3:1 | g3:1 b3 g3 | c4:3 | b3:1 c4:.5 b3 a3 g3 | a3:2 f#3:1 | g3:2 b3:1 | c4:1 d4 d3 | g3:2 g2:1"
B1 = "g3:3 | f#3:3 | e3:1 g3 e3 | a3:2 a2:1 | a3:3 | b3:1 d4 c#4 | d4:1 f#3 a3 | d4:1 d3 c4"
B2 = "b3:2 b3:1 | c4:2 c4:1 | b3:1 a3 g3 | d4:2 r:1 | d3:2 f#3:1 | e3:1 g3 f#3 | g3:1 b2 d3 | g3:1 d3 g2"
UNDER = (
    "[d4 g4]!:2 r:1 | [d4 g4]!:2 r:1 | [e4 g4]!:2 r:1 | [d4 g4]!:2 r:1 | [c4 e4]!:2 r:1 | [b3 d4]!:2 r:1 | "
)


def plain(line):
    """What a bow plays of it: the steps, without the quick notes between them"""
    return line.replace("d4:1 d3:.5 c4 b3 a3", "d4:1 d3:2").replace("b3:1 c4:.5 b3 a3 g3", "b3:2 a3:1")


def write(s, _):
    p = s.play

    # 0-3: the harpsichord, that comes down where the tune will go up
    p(
        "harpsichord",
        "[b3 d4]:1 d5:.5 c5 b4 a4 | g4:1 e4 c4 | [a3 c4]:1 c5:.5 b4 a4 g4 | f#4:1 d4 r",
        0,
        level=0.5,
    )
    p("harpsichord", "g2:3 | c3:3 | d3:3 | d3:1 d2 r", 0, level=0.46)

    # 4-11: at home. Only the two hands, and a cello that reads over the shoulder
    p("harpsichord", "[b3 d4]:2 r:1", 4, level=0.42)
    p("harpsichord", A1, 4, level=0.52)
    p("cellos", legato("pp < a3:3 | p g3:3 | > d4:1 b3 g3 | d3:2.8 r:.2"), 8)
    p("harpsichord", "r:1 f#5:.5 e5 d5 c5", 11, level=0.4)

    # 12-19: there are more in the room
    p("harpsichord", A2, 12, level=0.5)
    p("harpsichord", UNDER + "r:3 | [b3 d4]!:2 r:1", 12, level=0.36)
    p("cellos", legato("p " + plain(A2)), 12)
    p(
        "basses_pizz",
        "p g2:2 a2:1 | g2:3 | c3:3 | b2:3 | a2:2 f#2:1 | g2:2 b2:1 | c3:1 d3 d2 | g2:2 r:1",
        12,
    )

    # 20-27: the second part, in the garden: plucked, and an oboe under the tune
    p("cellos_pizz", "p " + B1, 20)
    p(
        "violins_pizz",
        "p r:1 [b3 d4] [b3 d4] | r [a3 d4] [a3 d4] | r [b3 e4] [b3 e4] | r [c#4 e4] r | r [c#4 g4] [c#4 g4] | r:3 | r:3 | r:1 [f#4 a4] r",
        20,
    )
    p(
        "oboe",
        legato(
            "pp < g4:2 b4:1 | p f#4:2 a4:1 | e4:2 g4:1 | > e4:2.7 r:.3 | pp < g4:3 | p d5:1 a4:2 | > f#4:2 e4:1 | f#4:2.6 r:.4"
        ),
        20,
    )

    # 28-35: back into the hall: the bows, and nobody on the low D of the flute but them
    p("harpsichord", B2, 28, level=0.5)
    p("harpsichord", "r:1 d4:2 | r:1 e4:2", 28, level=0.4)
    p("violins", legato("pp < b4:2 d5:1 | p c5:2 e5:1 | > g5:1 f#5 g5 | d5:1.8 r:1.2"), 28)
    p(
        "violas",
        legato("pp < d4:3 | p e4:3 | d4:3 | > a3:3 | pp < c4:3 | p c4:1 d4:2 | d4:2 c4:1 | > b3:2.8 r:.2"),
        28,
    )
    p("cellos", legato("p " + B2), 28)
    p(
        "basses_pizz",
        "p b2:3 | c3:3 | b2:1 a2 g2 | d2:2 r:1 | r:3 | e2:1 g2 f#2 | g2:1 b1 d2 | g2:1 d2 g1",
        28,
    )

    # 36-51: the first part, danced by everybody
    p("harpsichord", A1 + " | " + A2, 36, level=0.5)
    p("harpsichord", UNDER + "r:3 | r | " + UNDER + "r:3 | [b3 d4]!:2 r:1", 36, level=0.38)
    p(
        "violins",
        legato(
            """p < g5:2 f#5:1 | g5:2 d5:1 | mp g5:3 | > d5:3 | p < e5:3 | d5:3 | mp a4:1 > d5:2 | p r:3
 | p < b5:2 a5:1 | g5:2 b5:1 | mp g5:3 | > b5:3 | p a5:2 e5:1 | < g5:2 d5:1 | mp e5:1 > d5 c5 | p b4:2.8 r:.2"""
        ),
        36,
    )
    p(
        "violas",
        legato(
            """p d4:3 | b3:3 | e4:3 | d4:3 | c4:3 | b3:3 | a3:1 d4:2 | a3:2.8 r:.2
 | p d4:3 | b3:3 | < e4:3 | d4:3 | c4:3 | > b3:3 | a3:1 g3 f#3 | g3:2.8 r:.2"""
        ),
        36,
    )
    p("cellos", legato("p < " + plain(A1)), 36)
    p("cellos", legato("mp " + plain(A2)), 44)
    p(
        "basses",
        legato(
            """p g2:2 a2:1 | b2:3 | c3:3 | b2:3 | a2:3 | g2:3 | d2:1 b2 g2 | d2:2.8 r:.2
 | mp g2:2 a2:1 | b2:3 | c3:3 | b2:3 | a2:2 f#2:1 | g2:2 b2:1 | c3:1 > d2:2 | p g2:2.8 r:.2"""
        ),
        36,
    )
    p("violins", "p (f#4:1 f#5:.5 e5 > d5 c5)", 43)

    s.trim |= {
        "harpsichord": -2,
        "violins": 0,
        "violas": 2,
        "cellos": 1,
        "basses": 0,
        "oboe": 2,
        "cellos_pizz": 0,
        "violins_pizz": 5,
        "basses_pizz": 2,
    }
    s.dynamics([(0, 0.9), (12, 0.95), (28, 0.9), (36, 0.85), (44, 0.88), (51, 0.9)])
