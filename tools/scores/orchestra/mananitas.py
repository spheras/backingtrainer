"""Las mañanitas: it is five in the morning and below the balcony there are eight people with big hats who are trying to tune without being heard. Somebody counts three. In the whole street there is only one person who is still pretending to be asleep.

Who plays, and why. Guitar: the vihuela, the one who counts three. Plucked double basses and cellos: the guitarrón, which carries all of them on its back. Violins: in thirds below the tune, as they stand in every mariachi. Trumpet: it waits at the corner, with a hand over the bell.
Clarinet: a cock who is early. Violas and horns: windows that open. Piano: the breakfast. Triangle: cups."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is sung until the person comes out to the balcony, and it has verses enough for that. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | d3 | g2 | c3 | b2 | d3 | g2:1 c3:1 d3:1 | g2 | d3 | b2 | d3 | g2 | c3 | b2 | g2:1 c3:1 d3:1 | g2",
        "violas": "b3 | a3 | b3 | g3 | b3 | a3 | b3:1 g3:1 a3:1 | b3 | a3 | b3 | a3 | b3 | g3 | b3 | b3:1 g3:1 a3:1 | g3",
        "violins": "d4 | c4 | d4 | e4 | d4 | c4 | d4:1 e4:1 d4:1 | d4 | c4 | d4 | c4 | d4 | e4 | d4 | d4:1 e4:1 d4:1 | b3",
    }

    def part(inst, second):
        return " | ".join(lines[inst].split(" | ")[8 * second : 8 * second + 8])

    # 0-3: somebody counts three
    p(
        "guitar",
        "p g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | c3:1. [g3 c4 e4]:.5. r [g3 c4 e4]. r | g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | > [d3 a3 c4 f#4]!:1.5 r",
        0,
        level=0.46,
    )
    p("violins", legato("p < b3:2 d4:1 | e4:2 g4:1 | > b4:1 a4:.5 g4 d4:1 | c4:1.5 r"), 0, level=0.3)

    # 4-11: one vihuela
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)

    # 12-19: on its back
    feet("guitar", 12, 20, 0.42)
    off("guitar", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    hold("violins", 12, part("violins", 1))
    p("clarinet", "r:1 p (b4:.25 d5 > b4:.3) r:1.2", 19, level=0.22)

    # 20-35: windows
    feet("cellos_pizz", 20, 36, 0.42)
    off("guitar", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    hold("violins", 20, lines["violins"])
    hold("violas", 28, part("violas", 1))
    p("trumpet", "r:1.5 p d4:.25. d4. > g4:.8 r:.2", 27, level=0.17)
    s.beat("triangle", "o.....", 20, 16, level=0.09)

    # 36-51: on the balcony
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    off("guitar", 36, 51, 0.32)
    feet("basses_pizz", 36, 51, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, lines[inst], "pp", "mp")
    hold("horn", 44, part("violas", 1), "pp", "p")
    p("trumpet", "r:1.5 p d4:.25. d4. > g4:.8 r:.2", 43, level=0.18)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("triangle", "o.....", 36, 15, level=0.1)

    # 52-55: and now the breakfast
    p(
        "guitar",
        "p c3:1. [g3 c4 e4]:.5. r [g3 c4 e4]. r | g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        52,
        level=0.42,
    )
    p("violins", legato("p g4:2 e4:1 | > d4:2 b3:1 | c4:2 r:1 | pp b3:2.6 r:.4"), 52, level=0.28)

    s.trim |= {"guitar": -10, "clarinet": -5, "trumpet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1.05), (12, 0.96), (19, 0.96), (20, 0.92), (35, 0.88), (36, 0.62), (51, 0.62), (52, 1), (55, 1)])  # fmt: skip
