"""An angel from heaven: in Hungary it is not Santa Claus who brings the tree, but the angels, while the children are out of the room. Then a little bell rings, the door is opened, there are the lights, and nobody says a word until somebody begins this.

Who plays, and why. Glockenspiel: the little bell that lets them in. Harpsichord: the struck strings of the bands of that country. Plucked strings: shoes that have been cleaned for today. Clarinet: the grandfather, who played it at weddings.
Violins, violas and cellos: the lights. Piano, horns and double basses: the whole room. Triangle: the glass balls."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is sung round the tree, and it has as many verses as people. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | b2 | g2 | b2 | g2 c3 | b2 | g2 c3 | b2 | g2 | b2 | c3 | d3 | g2 d3 | e3 | g2 d3 | g2",
        "violas": "b3 | b3 | b3 | b3 | b3 g3 | b3 | b3 g3 | b3 | b3 | b3 | g3 | a3 | b3 a3 | g3 | b3 a3 | g3",
        "violins": "d4 | d4 | d4 | d4 | d4 e4 | d4 | d4 e4 | d4 | d4 | d4 | e4 | f#4 | d4 c4 | b3 | d4 c4 | b3",
    }

    def part(inst, second):
        return " | ".join(lines[inst].split(" | ")[8 * second : 8 * second + 8])

    # 0-3: the door is opened
    p("glockenspiel", "p g6:.5 d6 b5 d6 | g6:1 r | g5:.5 b5 d6 b5 | > a5:1 r", 0, level=0.16)
    p(
        "harpsichord",
        "p [g2 d3 g3 b3]!:2 | [c3 g3 c4 e4]!:2 | [g2 d3 g3 b3]!:2 | > [d3 a3 c4 f#4]!:1.5 r:.5",
        0,
        level=0.4,
    )

    # 4-11: nobody says a word
    feet("harpsichord", 4, 12, 0.42)
    off("harpsichord", 4, 12, 0.36)
    hold("cellos", 8, "g2 c3 | b2 | g2 c3 | b2")

    # 12-19: clean shoes
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    p("clarinet", "r:2 | r:1 p (b4:.25 d5 > b4:.3) r:.2", 16, level=0.24)

    # 20-35: the lights
    feet("harpsichord", 20, 36, 0.38)
    off("harpsichord", 20, 36, 0.32)
    feet("basses_pizz", 20, 36, 0.36)
    hold("violas", 20, lines["violas"])
    hold("cellos", 20, lines["cellos"])
    hold("violins", 28, part("violins", 1))
    p("glockenspiel", "p d6:.5 b5 g5:1", 27, level=0.12)
    s.beat("triangle", "o...", 20, 16, level=0.1)

    # 36-51: the whole room
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.46, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, lines[inst], "pp", "mp")
    hold("horn", 44, part("violas", 1), "pp", "p")
    p("glockenspiel", "p d6:.5 b5 g5:1", 43, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:1.6 r:.4", 51, level=0.46)
    s.beat("triangle", "o...", 36, 15, level=0.11)

    # 52-55: the candles, one by one
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:2 | [g2 d3 g3 b3]!:2 | > [d3 a3 c4 f#4]!:1.5 r:.5 | pp [g2 d3 g3 b3]!:1.7 r:.3",
        52,
        level=0.36,
    )
    p("glockenspiel", "r:2 | p g5:.5 b5 d6:1 | r:2 | pp g6:1 r", 52, level=0.13)
    hold("cellos", 52, "c3 | b2 | a2 | g2")

    s.trim |= {"harpsichord": -8, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 1), (19, 1), (20, 0.88), (35, 0.85), (36, 0.62), (51, 0.62), (52, 1), (55, 1)])  # fmt: skip
