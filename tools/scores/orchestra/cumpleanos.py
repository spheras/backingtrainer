"""Happy Birthday: the lights go out, somebody in the kitchen cannot find the matches, and for ten seconds all of them know something that one person pretends not to know. Then the cake comes in, and with it the song that everybody begins in a different key. Not today.

Who plays, and why. Piano of the house: the aunt who always plays it. Glockenspiel: the candles, lit one by one. Plucked strings: on tiptoe, with the cake. Clarinet: the cousin with a paper trumpet.
Violins, violas and cellos: the whole table. Horns, piano and double basses: the neighbours, through the wall. Triangle: glasses. Cymbal, once: the candles are blown out."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (29, 4)
WHY = "There is always somebody who comes late, and it has to be sung again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | d3 | a2 | g2 | b2 | c3 | b2:2 d3:1 | g2",
        "violas": "b3 | a3 | a3 | b3 | b3 | g3 | b3:2 a3:1 | b3",
        "violins": "d4 | c4 | c4 | d4 | d4 | e4 | d4:2 c4:1 | d4",
    }

    # 0-3: the matches
    feet("piano_upright", 0, 3, 0.46)
    off("piano_upright", 0, 3, 0.4)
    p("piano_upright", "p > [d3 a3 c4 f#4]!:1.5 r", 3, level=0.44)
    p("glockenspiel", "r:3 | p g5:1 r:2 | r:1 b5 r | r:3", 0, level=0.12)

    # 4-11: the aunt who always plays it
    feet("piano_upright", 4, 12, 0.46)
    off("piano_upright", 4, 12, 0.4)
    p("glockenspiel", "p d6:1 r:2", 11, level=0.12)

    # 12-19: on tiptoe
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    hold("violins", 12, lines["violins"])
    p("clarinet", "r:1 p (b4:.25 d5 > b4:.3) r:1.2", 19, level=0.22)
    s.beat("triangle", "o.....", 12, 8, level=0.1)

    # 20-28: the whole table, and the neighbours
    feet("piano", 20, 27, 0.48, "mp")
    off("piano", 20, 27, 0.4, "mp")
    feet("basses_pizz", 20, 27, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 20, lines[inst], "pp", "mp")
    hold("horn", 20, lines["violas"], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5 | [g2 d3 g3 b3]!:1. r:2", 27, level=0.46)
    p("glockenspiel", "r:1 p d6:.5 b5 g5 r", 23, level=0.13)
    s.beat("triangle", "o.....", 20, 7, level=0.11)
    s.beat("crash", "x.....", 28, 1, level=0.07)

    # 29-32: who wants the corner with the chocolate?
    p(
        "piano_upright",
        "p c3:1. [g3 c4 e4]:.5. r [g3 c4 e4]. r | g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | > d3:1. [f#3 a3 c4]:.5. r [f#3 a3 c4]. r | pp [g2 d3 g3 b3]!:2 r:1",
        29,
        level=0.42,
    )
    p("glockenspiel", "r:3 | p d6:.5 b5 g5 r d6 r | r:3 | pp g5:1 r:2", 29, level=0.11)

    s.trim |= {"piano_upright": -5, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.96), (19, 0.94), (20, 0.62), (27, 0.6), (28, 0.4), (29, 1), (32, 1)])  # fmt: skip
