"""Polly Put the Kettle On: and a moment later another girl is told to take it off again, because everybody has gone. Whoever wrote it had been left with the table laid, the good cups out and the water boiling, and had decided to laugh.

Who plays, and why. Piano of the house: the parlour. Plucked strings: whoever goes round with the cups. Clarinet: the kettle, when it is about to boil. Short bassoon: the uncle who came only for the cakes.
Violins, violas and cellos: the good tablecloth. Triangle: a spoon against a cup. Horns, piano and double basses: all the guests at once, before they go."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (36, 4)
WHY = "The kettle is put on and taken off, and put on again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 d3 | g2 | c3 | d3 | g2 d3 | g2 | c3 f2 | g2",
        "violas": "b3 a3 | b3 | g3 | a3 | b3 a3 | b3 | g3 a3 | b3",
        "violins": "d4 c4 | d4 | e4 | c4 | d4 c4 | d4 | e4 c4 | d4",
    }

    # 0-3: the parlour
    feet("piano_upright", 0, 3, 0.48)
    off("piano_upright", 0, 3, 0.42)
    p("piano_upright", "p > [d3 a3 c4 f#4]!:2.5 r:1.5", 3, level=0.46)
    s.beat("triangle", "....o...", 0, 3, level=0.1)

    # 4-11: the one who only came to play
    feet("piano_upright", 4, 12, 0.46)
    off("piano_upright", 4, 12, 0.4)

    # 12-19: round with the cups
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    hold("violins", 12, lines["violins"])
    p("clarinet", "r:2 p (b4:.25 c5 d5 e5 > d5:.6) r:.4", 19, level=0.2)
    s.beat("triangle", "....o...", 12, 8, level=0.09)

    # 20-27: for the cakes
    feet("bassoon_short", 20, 28, 0.38)
    off("piano_upright", 20, 28, 0.38)
    feet("basses_pizz", 20, 28, 0.36)
    hold("violas", 20, lines["violas"])
    s.beat("snare_tap", "..o...o.", 20, 8, level=0.09)

    # 28-35: all at once
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 28, lines[inst], "pp", "mp")
    hold("horn", 28, lines["violas"], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 35, level=0.46)
    s.beat("snare_tap", "x.o.x.oo", 28, 7, level=0.12)
    s.beat("triangle", "....o...", 28, 7, level=0.11)

    # 36-39: they have all gone away
    p(
        "piano_upright",
        "p c3:1. [g3 c4 e4]:.5. r g2:1. [g3 c4 e4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > [d3 a3 c4 f#4]!:2.5 r:1.5 | pp [g2 d3 g3 b3]!:3 r:1",
        36,
        level=0.42,
    )
    p("clarinet", "r:4 | r:2 p (b4:.25 c5 d5 e5 > d5:.6) r:.4 | r:4 | r:4", 36, level=0.18)

    s.trim |= {"piano_upright": -5, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.96), (19, 0.95), (20, 0.96), (27, 0.94), (28, 0.62), (35, 0.62), (36, 1), (39, 1)])  # fmt: skip
