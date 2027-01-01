"""Let us be merry: it is the fifth of December, and the shoes have been put outside the door, brushed for the first time in the year. One tries to fall asleep, one does not, and from time to time somebody gets up to look at his shoe.

Who plays, and why. Plucked strings: bare feet in the corridor. Short bassoon: the father, who has to pretend that he has not seen anybody. Glockenspiel: the nuts, when they fall in the shoe. Triangle: the bell of the donkey.
Clarinet: the smallest brother. Violins, violas and cellos: snow on the roof. Piano and double basses: in the morning. Horns: the saint, who is a bishop and does not run."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (34, 4)
WHY = "It has five verses, and each child wants to sing his own. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 c#4 e4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "d3 | f#3 | e3 | a2 | d3 | f#3 | d3 | d3 a2 | d3 | d3:1 a2:1 d3:2",
        "violas": "a3 | a3 | g3 | g3 | a3 | a3 | f#3 | f#3 e3 | a3 | f#3:1 g3:1 f#3:2",
        "violins": "d4 | d4 | c#4 | c#4 | d4 | d4 | d4 | d4 c#4 | d4 | d4:1 c#4:1 d4:2",
    }

    # 0-3: in the corridor
    p("cellos_pizz", "p d3:1. r a2. r | g2. r d3. r | d3. r a2. r | > a2. r:3", 0, level=0.44)
    p(
        "violas_pizz",
        "p r:1 [f#3 a3 d4]:.5. r r:1 [f#3 a3 d4]:.5. r | r:1 [g3 b3 d4]:.5. r r:1 [g3 b3 d4]:.5. r | r:1 [f#3 a3 d4]:.5. r r:1 [f#3 a3 d4]:.5. r | r:1 > [g3 c#4 e4]:.5. r r:2",
        0,
        level=0.38,
    )
    p("glockenspiel", "r:4 | r:4 | r:2 p f#6:.5 a5 d6 r", 0, level=0.14)

    # 4-13: whoever gets up to look
    feet("cellos_pizz", 4, 14, 0.44)
    off("violas_pizz", 4, 14, 0.38)
    feet("bassoon_short", 10, 14, 0.36)
    s.beat("triangle", "o.......", 8, 6, level=0.1)

    # 14-23: snow on the roof
    feet("cellos_pizz", 14, 24, 0.42)
    off("violas_pizz", 14, 24, 0.36)
    feet("basses_pizz", 14, 24, 0.38)
    feet("bassoon_short", 14, 24, 0.34)
    hold("violins", 14, lines["violins"])
    p("clarinet", "r:3 p (f#5:.25 e5 > d5:.3) r:.2", 15, level=0.22)
    p("clarinet", "r:3 p (e5:.25 d5 > c#5:.3) r:.2", 17, level=0.22)
    s.beat("triangle", "o.......", 14, 10, level=0.1)
    s.beat("tambourine", "..o...o.", 14, 10, level=0.1)

    # 24-33: in the morning
    feet("piano", 24, 33, 0.48, "mp")
    off("piano", 24, 33, 0.4, "mp")
    feet("basses_pizz", 24, 33, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 24, lines[inst], "pp", "mp")
    hold("horn", 24, lines["violas"], "pp", "p")
    p("glockenspiel", "r:3 p f#6:.5 d6 | r:4 | r:3 e6:.5 c#6", 25, level=0.13)
    p("piano", "mp [d3 a3 d4]!:1 [a2 e3 g3 c#4]! [d2 a2 f#3 a3 d4]!:1.6 r:.4", 33, level=0.46)
    s.beat("triangle", "o.......", 24, 9, level=0.11)
    s.beat("tambourine", "x.o.o.o.", 24, 9, level=0.14)

    # 34-37: the donkey, round the corner
    p("cellos_pizz", "p d3:1. r a2. r | g2. r d3. r | > a2. r e3. r | pp d3. r:3", 34, level=0.42)
    p(
        "violas_pizz",
        "p r:1 [f#3 a3 d4]:.5. r r:1 [f#3 a3 d4]:.5. r | r:1 [g3 b3 d4]:.5. r r:1 [g3 b3 d4]:.5. r | r:1 > [g3 c#4 e4]:.5. r r:1 [g3 c#4 e4]:.5. r | pp [f#3 a3 d4]:1. r:3",
        34,
        level=0.36,
    )
    p("bassoon_short", "p d3:1. r a2. r | g2. r d3. r | > a2. r e3. r | pp d3. r:3", 34, level=0.3)
    s.beat("triangle", "o.......", 34, 2, level=0.08)

    s.trim |= {"bassoon_short": -7, "clarinet": -5, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (9, 1.15), (10, 1.05), (13, 1.05), (14, 0.94), (23, 0.94), (24, 0.62), (31, 0.6), (32, 0.48), (33, 0.48), (34, 1.05), (37, 1.05)])  # fmt: skip
