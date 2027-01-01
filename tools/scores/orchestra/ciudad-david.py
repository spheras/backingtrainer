"""Once in Royal David’s City: in the chapel of a college the lights are put out on Christmas Eve, and one child, who was told only a moment before that it would be him, begins it by himself. Nobody breathes. Then the door opens and all of them come in behind him.

Who plays, and why. Nearly nothing in the first lines, one low note of the cellos, because it is known for that: for a voice that is alone. Organ: when the others join him. Plucked double basses: the steps down the nave.
Violas, violins and cellos: the candles, one from another. Horns: the vault. Piano: the floor of stone. Bells: outside, in the cold."""

from bt.patterns import patterns

HALL = 2.6
LOUDNESS = -20
ROUND = (26, 2)
WHY = "It is a hymn of six verses, and one walks all the way down the church with it. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | d3 g2 | g2:3 d3:1 | g2 | g2 | d3 g2 | g2:3 d3:1 | g2 c3 | b2 c3 | g2 c3 | g2:3 d3:1 | g2",
        "violas": "b3 | a3 b3 | b3:3 a3:1 | b3 | b3 | a3 b3 | b3:3 a3:1 | b3 g3 | b3 g3 | b3 g3 | b3:3 a3:1 | b3",
        "violins": "d4 | c4 d4 | d4:3 c4:1 | d4 | d4 | c4 d4 | d4:3 c4:1 | d4 e4 | d4 e4 | d4 e4 | d4:3 c4:1 | d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-1: the lights are put out
    p("organ", "p < [g2 d3 b3 d4]:4 | > [d3 f#3 a3 c4]:2 r", 0, level=0.32)

    # 2-5: a voice that is alone
    hold("cellos", 2, "g2 | g2 | g2 | g2")

    # 6-13: the others join him
    hold("organ", 6, part("violas", 4, 12), level=0.3)
    hold("cellos", 6, part("cellos", 4, 12))
    feet("basses_pizz", 6, 14, 0.36)

    # 14-17: one candle from another
    hold("violas", 14, part("violas", 0, 4))
    hold("violins", 14, part("violins", 0, 4))
    feet("cellos_pizz", 14, 18, 0.42)
    feet("basses_pizz", 14, 18, 0.38)
    p("bells", "p g4:4 | r:4 | g4:4 | r:4", 14, level=0.11)

    # 18-25: all the way down the nave
    feet("piano", 18, 25, 0.46, "mp")
    off("piano", 18, 25, 0.34, "mp")
    feet("basses_pizz", 18, 25, 0.44, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, part(inst, 4, 12), "pp", "mp")
    hold("horn", 18, part("violas", 4, 12), "pp", "p")
    p("bells", "p g4:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | g4:4", 18, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 25, level=0.44)

    # 26-29: the door is closed
    p(
        "organ",
        "p [c3 g3 c4 e4]:4 | [b2 g3 b3 d4]:4 | > [d3 f#3 a3 c4]:3.4 r:.6 | pp [g2 d3 g3 b3]:3.5 r:.5",
        26,
        level=0.3,
    )
    p("bells", "r:4 | p g4:4 | r:4 | r:4", 26, level=0.09)

    s.trim |= {"bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.5), (5, 1.45), (6, 1), (13, 1), (14, 0.9), (17, 0.88), (18, 0.68), (25, 0.68), (26, 1), (29, 1)])  # fmt: skip
