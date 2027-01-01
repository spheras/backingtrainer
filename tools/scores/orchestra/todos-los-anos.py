"""Every year again: the same box comes down from the same wardrobe; the star is bent, as last year, and the shepherd has still only one arm. Nobody would have another one. Everything that matters in this house comes back once a year and is the same.

Who plays, and why. Piano of the house: the one that is out of use until this day. Glockenspiel: the balls of glass, unwrapped one by one. Cellos and violas: the carpet, and those who sit on it. Clarinet: an aunt.
Plucked strings: going up and down the ladder. Violins and horns: the tree, when it is lit. Double basses: the grandfather’s voice, that now joins in."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (26, 2)
WHY = "It says so in its title. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "d3 | d3 a2 | d3:2 a2:1 d3:1 | a2 | d3:2 g2:1 d3:1 | d3:2 a2:1 g2:1 | d3 a2 | d3",
        "violas": "a3 | a3 g3 | a3:2 g3:1 a3:1 | a3 | a3:2 b3:1 a3:1 | a3:3 b3:1 | a3 g3 | f#3",
        "violins": "d4 | d4 c#4 | d4:2 c#4:1 d4:1 | c#4 | d4 | d4:2 c#4:1 d4:1 | d4 c#4 | d4",
    }

    # 0-1: the box comes down
    p("piano_upright", "p [d3 a3 d4 f#4]!:2 a2:1 [f#3 a3 d4] | > [a2 e3 g3 c#4]!:2.5 r:1.5", 0, level=0.44)
    p("glockenspiel", "r:2 p a5:.5 d6 f#6:1", 0, level=0.13)

    # 2-5: the piano of this day
    feet("piano_upright", 2, 6, 0.46)
    off("piano_upright", 2, 6, 0.38)

    # 6-9: those who sit on the carpet
    feet("piano_upright", 6, 10, 0.42)
    off("piano_upright", 6, 10, 0.34)
    hold("cellos", 6, " | ".join(lines["cellos"].split(" | ")[4:]))
    hold("violas", 6, " | ".join(lines["violas"].split(" | ")[4:]))

    # 10-17: up and down the ladder
    feet("cellos_pizz", 10, 18, 0.44)
    off("violas_pizz", 10, 18, 0.38)
    feet("basses_pizz", 10, 18, 0.36)
    hold("violins", 14, " | ".join(lines["violins"].split(" | ")[4:]))
    p("clarinet", "r:3 p (c#5:.25 d5 > e5:.3) r:.2", 13, level=0.22)
    p("glockenspiel", "r:3 p a5:.5 d6", 17, level=0.12)

    # 18-25: the tree is lit
    feet("piano", 18, 25, 0.46, "mp")
    off("piano", 18, 25, 0.36, "mp")
    feet("basses_pizz", 18, 25, 0.44, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, lines[inst], "pp", "mp")
    hold("horn", 22, " | ".join(lines["violas"].split(" | ")[4:]), "pp", "p")
    p("glockenspiel", "r:3 p e6:.5 c#6 | r:4 | r:4 | r:4 | r:3 a5:.5 d6", 21, level=0.12)
    p("piano", "mp [d3 a3 d4]!:3 r:1", 25, level=0.44)

    # 26-29: until next year
    p(
        "piano_upright",
        "p [g2 d3 g3 b3]!:4 | [d3 a3 d4 f#4]!:4 | > [a2 e3 g3 c#4]!:2.5 r:1.5 | pp [d3 a3 d4 f#4]!:3.5 r:.5",
        26,
        level=0.4,
    )
    p("glockenspiel", "r:4 | r:2 p f#6:.5 d6 a5:1 | r:4 | r:4", 26, level=0.11)

    s.trim |= {"piano_upright": -5, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1), (5, 1), (6, 0.94), (9, 0.94), (10, 0.98), (13, 0.98), (14, 0.94), (17, 0.92), (18, 0.66), (25, 0.66), (26, 1), (29, 1)])  # fmt: skip
