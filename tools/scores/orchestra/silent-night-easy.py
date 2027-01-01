"""Silent Night, the easy one: the organ of that village was out of order, or so they say, and what there was in the sacristy was a guitar. It was enough. This version has no black keys and no hurry, and behind it there is a guitar again, and little else.

Who plays, and why. Guitar: the one of that night. Cellos and violas: the pews. Glockenspiel: snow on the bell. Plucked double basses: the schoolmaster’s foot. Harp: the candles.
Violins and horn: the people, who already know it the second time. Clarinet: the priest, who wrote the words and hums."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -20.5
ROUND = (52, 4)
WHY = "It has six verses, and on that night they sang them all. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "c3 | c3 | e3 | c3 | g2 | b2 | c3 | e3 | f2 | a2 | c3 | e3 | f2 | a2 | c3 | c3 | g2 | b2 | c3 | e3 | g2 | g2 | c3 | c3",
        "violas": "g3 | g3 | g3 | g3 | f3 | f3 | g3 | g3 | a3 | a3 | g3 | g3 | a3 | a3 | g3 | g3 | f3 | f3 | g3 | g3 | g3 | f3 | g3 | g3",
        "violins": "c4 | c4 | c4 | c4 | b3 | b3 | c4 | c4 | c4 | c4 | c4 | c4 | c4 | c4 | c4 | c4 | d4 | d4 | c4 | c4 | c4 | b3 | c4 | c4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-3: what there was in the sacristy
    p(
        "guitar",
        "p c3:.5 g3 c4 e4 c4 g3 | f2 c3 f3 a3 f3 c3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5",
        0,
        level=0.46,
    )

    # 4-11: a guitar
    wave("guitar", 4, 12, 0.44)

    # 12-27: the pews
    wave("guitar", 12, 28, 0.42)
    hold("cellos", 12, part("cellos", 8, 24))
    hold("violas", 20, part("violas", 16, 24))
    p("glockenspiel", "p g5:1 r:2 | r:3", 26, level=0.11)

    # 28-35: candles
    wave("harp", 28, 36, 0.42)
    hold("violas", 28, part("violas", 0, 8))
    hold("cellos", 28, part("cellos", 0, 8))
    feet("basses_pizz", 28, 36, 0.34)
    p("clarinet", "r:1 p (e4:1 > g4:.8) r:.2", 31, level=0.22)

    # 36-51: they already know it
    wave("harp", 36, 51, 0.36)
    wave("guitar", 36, 51, 0.32)
    feet("basses_pizz", 36, 51, 0.38)
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, part(inst, 8, 24), "pp", "mp")
    hold("horn", 44, part("violas", 16, 24), "pp", "p")
    p("guitar", "mp [c3 g3 c4 e4]!:2.6 r:.4", 51, level=0.4)

    # 52-55: snow
    p(
        "guitar",
        "p f2:.5 c3 f3 a3 f3 c3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5 | pp [c3 g3 c4 e4]!:2.6 r:.4",
        52,
        level=0.42,
    )
    p("glockenspiel", "r:3 | p g5:1 e6 r | r:3 | pp c6:1 r:2", 52, level=0.1)
    hold("cellos", 52, "f2 | e3 | d3 | c3")

    s.trim |= {"guitar": -10, "harp": -4, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.96), (27, 0.94), (28, 1.25), (35, 1.2), (36, 0.52), (43, 0.54), (44, 0.7), (51, 0.7), (52, 1.05), (55, 1.05)])  # fmt: skip
