"""Itsy Bitsy Spider: there is nobody more stubborn in the whole literature. She goes up, it rains, she falls down; the sun comes out, she dries her eight feet one by one, and there she goes again. It is not said anywhere that she ever gets to the roof.

Who plays, and why. Strumstick and plucked strings: eight feet on the spout. Glockenspiel: the first drops. Short bassoon: the spout, with an echo. Clarinet: the spider, when she looks up.
Violins, violas and cellos: the sun. Horns, piano and double basses: the whole garden, which has made a bet on her. Triangle: one drop that was late."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (52, 4)
WHY = (
    "And up she goes again: it says so itself. The four bars after the last note are for the last time only."
)
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | b2 | d3 | g2 | g2 | b2 | d3 | g2 | g2 | b2 | d3 | g2 d3 | g2 | b2 | d3 | g2",
        "violas": "b3 | b3 | a3 | b3 | b3 | b3 | a3 | b3 | b3 | b3 | a3 | b3 a3 | b3 | b3 | a3 | g3",
        "violins": "d4 | d4 | c4 | d4 | d4 | d4 | f#4 | d4 | d4 | d4 | c4 | d4 c4 | d4 | d4 | c4 | b3",
    }

    def part(inst, second):
        return " | ".join(lines[inst].split(" | ")[8 * second : 8 * second + 8])

    # 0-3: the spout
    p(
        "bassoon_short",
        "p g2:1. r:.5 d3:1. r:.5 | c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:2",
        0,
        level=0.42,
    )
    p("strumstick", "r:3 | r:3 | p g4:.5. a4. b4. c5. d5. r", 0, level=0.28)

    # 4-11: eight feet
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)

    # 12-19: the sun
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.34)
    hold("violins", 12, part("violins", 1))

    # 20-35: it rains again
    feet("bassoon_short", 20, 36, 0.38)
    off("violas_pizz", 20, 36, 0.38)
    off("strumstick", 20, 36, 0.24)
    feet("basses_pizz", 20, 36, 0.36)
    p("glockenspiel", "p d6:.5 r b5 r a5 r | g5 r:2.5 | r:3 | d6:.5 r b5 r g5 r", 24, level=0.11)
    hold("violas", 28, part("violas", 1))
    p("clarinet", "r:1.5 p (g4:.25 a4 b4 c5 > d5:.3) r:.2", 35, level=0.2)
    s.beat("triangle", "....o.", 20, 8, level=0.08)

    # 36-51: the whole garden
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, lines[inst], "pp", "mp")
    hold("horn", 44, part("violas", 1), "pp", "p")
    p("glockenspiel", "p d6:.5 r b5 r a5 r | g5 r:2.5", 40, level=0.12)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("triangle", "o..o..", 36, 15, level=0.1)

    # 52-55: one drop that was late
    p(
        "bassoon_short",
        "p c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:2 | pp g2:1. r:2",
        52,
        level=0.36,
    )
    p("strumstick", "r:3 | p g4:.5. a4. b4. c5. d5. r | r:3 | r:3", 52, level=0.24)
    p("glockenspiel", "r:3 | r:3 | r:3 | r:1.5 pp d6:.5 r:1", 52, level=0.11)

    s.trim |= {"strumstick": -8, "glockenspiel": -8, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 0.96), (19, 0.95), (20, 0.96), (35, 0.92), (36, 0.62), (51, 0.62), (52, 1.1), (55, 1.1)])  # fmt: skip
