"""Ode to Joy: a piano that tries it alone, the strings that heard it from the next room, and at the end a whole square that goes past. What the band
says of its own is four steps that go up and four that come down, G A B D, C B A D: the piano opens with them.

Who plays, and why. Piano: some fifteen years before the symphony, its composer tried a tune very like this one in his Choral Fantasy, which a piano
begins alone and an orchestra joins little by little; that is the plan here. Then those of the symphony, in the order in which he gave them the tune:
cellos and double basses, violas with a bassoon that goes against it, violins, and everybody. Horns, trumpet and timpani are those of the last time.
Triangle and big drum: he keeps them for the variation that comes down the street like a band. Choir: this tune was written to be sung by one, and it was the
first time in a great symphony. Here it sings around the flute, with no words: first the men alone, and then everybody."""

from bt.band import legato

HALL = 2.4
ROUND = (26, 2)
WHY = "It is a tune in verses, and in the symphony it comes round again and again, each time with more people. The last bar is for the last time only."
CODA = "ours"
GUESTS = {
    "choir": dict(
        at=14,
        full=18,
        under=3,
        swell=[
            (13.9, 0.25),
            (14.5, 0.3),
            (17, 0.42),
            (18, 0.5),
            (20, 0.62),
            (22, 0.8),
            (24, 0.95),
            (25, 1),
            (27, 0.9),
        ],
        lines=[
            (
                -0.35,
                "r:4 | r:4 | r:4 | r:4 | d5:2 d5 | d5:2 d5 | d5:2 d#5 | e5:2 d5:1.8 r:.2 | d5:2 f#5:1 d5 | d5:4 | e5:2 f#5:1 d5 | f#5:1.5 d5:2.4 r:.1 | d5:3 r:1",
            ),
            (
                0.35,
                "r:4 | r:4 | r:4 | r:4 | f#4:2 g4 | f#4:2 g4 | a4:2 f#4 | g4:2 f#4:1.8 r:.2 | g4:2 a4:1 g4 | g4 f#4 g4 f#4 | g4:2 a4:1 g4 | f#4:1.5 g4:2.4 r:.1 | g4:3 r:1",
            ),
            (
                -0.15,
                "b3:2 c4:1 d4 | d4 c4 b3 a3 | b3 c4 c4 d4 | c4:1.5 b3:2.3 r:.2 | c4:2 b3 | c4:2 b3 | c4:2 b3 | b3:1 c#4 a3:1.8 r:.2 | b3:2 c4:1 d4 | d4 c4 b3 a3 | b3 c4 c4 d4 | c4:1.5 b3:2.4 r:.1 | b3:3 r:1",
            ),
            (
                0.15,
                "g3:2 a3:1 b3 | b3 a3 g3 f#3 | e3 c3 d3 g3 | d3:1.5 g3:2.3 r:.2 | d3:2 g3 | d3:2 g3 | d3:2 d#3 | e3:1 c#3 d3:1.8 r:.2 | g3:2 a3:1 b3 | b3 a3 g3 f#3 | e3 c3 d3 g3 | d3:1.5 g2:2.4 r:.1 | g2:3 r:1",
            ),
        ],
    )
}

# The line under each of the two phrases: tenths with the tune where it comes down
LOW_A = "g2:2 a2:1 b2 | b2:1 a2 g2 f#2 | e2:1 c2 d2 g2"
HALF, HOME = "d2:3.8 r:.2", "d2:1.5 g2:2.3 r:.2"
LOW_O = "d2:2 g2 | d2:2 g2 | d2:2 d#2 | e2:1 c#2 d2:1.8 r:.2"

# The piano: that same line, and the chord between its steps
FLOW = "p g2:.5 d3 g3 d3 a2 f#3 b2 g3 | b2 g3 a2 f#3 g2 d3 f#2 d3 | e3 g3 c3 g3 d3 f#3 g2 d3"


def write(s, _):
    p = s.play

    def low(text, at, marks="p "):
        p("cellos", legato(marks + text), at, shift=12)
        p("basses", legato(marks + text), at)

    # 0-5: a piano, alone
    p("piano", "p [g2 g3]:1 [a2 a3] [b2 b3] [d3 d4] | [c3 c4] [b2 b3] [a2 a3] [d2 d3]", 0, level=0.5)
    p("piano", FLOW + " | d3:.5 g3 b3 f#3 [d3 f#3 a3]:2", 2, level=0.46)

    # 6-9: the strings have heard it from the next room
    p("piano", FLOW + " | [d3 f#3 c4]:1.5 g2:.5 [d3 g3 b3]:2", 6, level=0.46)
    p("cellos", legato("pp < g2:2 a2:1 b2 | p b2:1 a2 g2 f#2 | e2:1 c2 d2 g2 | d3:1.5 g2:2.3 r:.2"), 6)
    p("basses", legato("pp g2:2 a2:1 b2 | b2:1 a2 g2 f#2 | e2:1 c2 d2 g2 | " + HOME), 6)
    p("violas", legato("pp < d4:2 f#4:1 g4 | p g4:1 f#4 d4 c4 | b3:1 c4 a3 d4 | > c4:1.5 b3:2.3 r:.2"), 6)

    # 10-17: a bassoon goes against it, and a horn holds the D that the tune turns around
    low(LOW_O, 10)
    p("violas", legato("p f#4:2 g4:1 d4 | f#4:2 g4:1 d4 | f#4:4 | > e4:1 g4 f#4:1.8 r:.2"), 10)
    p("horn", "pp < d4:3.8 r:.2 | d4:3.8 r:.2 | pp < (c4:2 b3 | > b3:1 g3 f#3:1.8) r:.2", 10)
    p("piano", "r:2 pp < d4:.5 f#4 a4 c5", 13, level=0.44)
    low(LOW_A + " | " + HOME, 14)
    p(
        "bassoon",
        "ppp < (b3:1 a3:.5 g3 f#3:1 g3 | mp g3:1 a3 b3 c4 | b3:1 c4 a3 g3 | > f#3:1.5 g3:2.3) r:.2",
        14,
    )
    p("violas", legato("p d4:2 c4:1 d4 | d4:4 | e4:2 f#4:1 g4 | > f#4:1.5 d4:2.3 r:.2"), 14)

    # 18-25: everybody, and the band that comes down the street
    low(LOW_O, 18, "mp ")
    low(LOW_A + " | " + HOME, 22, "mp < ")
    p(
        "violins",
        legato(
            """p < a5:2 g5 | mp f#5:2 g5 | a5:2 f#5 | > g5:2 f#5:1.8 r:.2
 | mp < d5:4~ | mf d5:4 | e5:2 f#5:1 g5 | > f#5:1.5 d5:2.3 r:.2"""
        ),
        18,
    )
    p(
        "violas",
        legato(
            """p c4:2 d4:1 b3 | c4:2 d4 | c4:2 b3 | > b3:1 g3 a3:1.8 r:.2
 | mp d4:2 c4:1 d4 | d4:4 | b3:1 c4 c4 d4 | > c4:1.5 b3:2.3 r:.2"""
        ),
        18,
    )
    p("horn", "p < d4:3.8 r:.2 | d4:3.8 r:.2", 18)
    p("horn", "p < (g3:2 a3:1 g3 | mp g3:1 a3 b3 d4 | > b3:1 c4 a3 d4 | c4:1.5 b3:2.3) r:.2", 22)
    p(
        "bassoon",
        "p < (b3:1 a3:.5 g3 f#3:1 g3 | mp g3:1 a3 b3 c4 | b3:1 c4 a3 g3 | > f#3:1.5 g3:2.3) r:.2",
        22,
    )
    p(
        "trumpet",
        "r:2 pp d4:.5' d4' d4:.8 r:.2 | r:4 | r:2 pp d4:.5' d4' g4:.8 r:.2 | p d4:1.5 g4:.5 g4:1.8 r:.2",
        22,
    )
    p(
        "piano",
        """mp [d3 a3 c4 f#4]!:2 [g2 d3 b3]:1 [b2 g3 d4] | [d3 a3 c4 f#4]!:2 [g2 d3 b3 g4]!:2
 | [d3 a3 c4 f#4]!:2 [d#3 a3 b3 f#4]!:2 | [e3 g3 b3 e4]:1 [c#3 g3 a3 e4] [d3 a3 d4 f#4]!:2""",
        18,
        level=0.44,
    )
    p(
        "piano",
        """mp d5:.5 g5 b5 g5 a5 f#5 b5 g5 | b5 g5 a5 f#5 b5 g5 a5 f#5 | g5 e5 g5 e5 a5 f#5 b5 g5 | [c5 f#5 a5]:1.5 [b4 d5]:.5 [b4 d5 g5]!:2""",
        22,
        level=0.38,
    )
    p("piano", "mp g2:2 a2:1 b2 | b2 a2 g2 f#2 | e2 c3 d3 g2 | d3:1.5 g2:2.5", 22, level=0.46)
    p("timpani", "p d3:2 g2 | d3:2 g2 | d3:1 r:3 | r:2 d3:1 d3", 18, level=0.36)
    p("timpani", "p g2:3 d3:1 | r:4 | r:2 d3:1 g2 | d3:1.5 g2:.5 g2:2", 22, level=0.4)
    s.beat("kick", "x.x.", 18, 7, level=0.3)
    s.beat("kick", "x.x.", 25, 1, level=0.34)
    s.beat("triangle", ".o.o", 18, 4, level=0.26)
    s.beat("triangle", ".ooo", 22, 4, level=0.28)

    # 26: the door
    p("piano", "mf [g2 d3 b3 d4 g4]!:.8 r:1.2 [g1 g2 d4 g4 b4]!:1 r:1", 26, level=0.5)
    p("violins", "mf [b4 d5]!:.7 r:1.3 [d5 b5]!:.9 r:1.1", 26)
    p("violas", "mf [d4 g4]!:.7 r:1.3 [d4 g4]!:.9 r:1.1", 26)
    p("cellos", "mf g2:.7 r:1.3 g2:.9 r:1.1", 26)
    p("basses", "mf g1:.7 r:1.3 g1:.9 r:1.1", 26)
    p("trumpet", "p g4:.7 r:1.3 g4:.9 r:1.1", 26)
    p("horn", "p b3:.7 r:1.3 [g3 b3]:.9 r:1.1", 26)
    p("timpani", "mp g2:1 r g2 r", 26, level=0.44)
    s.beat("triangle", "o.o.", 26, 1, level=0.3)

    s.trim |= {
        "violins": -4,
        "violas": 1,
        "cellos": 4,
        "basses": -1,
        "horn": -1,
        "trumpet": -4,
        "bassoon": -3,
        "timpani": 0,
        "triangle": 4,
    }
    s.dynamics(
        [(0, 0.95), (10, 0.95), (17.5, 0.92), (18, 0.7), (21.5, 0.68), (22, 0.58), (25.5, 0.56), (26, 0.68)]
    )


def back(s, at):
    """The last chord lets go while the low strings begin to walk again"""
    s.play("violas", "pp > [b3 d4]:2.8 r:1.2", at, level=0.3)
