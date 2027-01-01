"""Mary walked through a wood of thorns: the wood has had no leaves for seven years, and it is so quiet that one hears every branch. She goes through it with the child under her heart; and when they have passed, somebody looks round, and there are roses.

Who plays, and why. Harp: the steps, one by one. Cellos and bassoon: the bare wood, that closes over the path. Plucked strings: thorns. Violas: her cloak. Organ: the silence.
Violins and horns: the roses. Oboe: the first of them, which nobody has seen open. Piano and double basses: the earth, when it wakes."""

from bt.patterns import patterns

HALL = 2.4
LOUDNESS = -20.5
ROUND = (22, 2)
WHY = "It was sung by pilgrims on their way, and it has seven verses, one for each year. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | g2 d3 | g2 c3 | g2 | bb2 | f2 | g2 | d3 | g2 | g2",
        "violas": "bb3 | bb3 a3 | bb3 g3 | bb3 | f3 | a3 | bb3 | a3 | bb3 | g3",
        "violins": "d4 | d4 | d4 eb4 | d4 | d4 | c4 | d4 | d4 | d4 | d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-1: bare branches
    p("harp", "p g2:.5 d3 g3 bb3 d4 bb3 g3 d3 | > [d3 a3 c4 f#4]!:2.5 r:1.5", 0, level=0.44)
    hold("cellos", 0, "g2 | d3")

    # 2-5: the steps
    wave("harp", 2, 6, 0.42)
    hold("cellos", 2, part("cellos", 0, 4))

    # 6-11: the wood closes
    wave("harp", 6, 12, 0.4)
    hold("violas", 6, part("violas", 4, 10))
    hold("bassoon", 6, part("cellos", 4, 10), level=0.32)
    feet("basses_pizz", 6, 12, 0.34)

    # 12-15: thorns
    feet("cellos_pizz", 12, 16, 0.42)
    off("violas_pizz", 12, 16, 0.38)
    hold("organ", 12, part("violas", 0, 4), level=0.28)
    p("oboe", "r:4 | r:4 | r:4 | r:3 p (g4:.5 > bb4:.4) r:.1", 12, level=0.22)

    # 16-21: roses
    wave("harp", 16, 21, 0.36)
    feet("piano", 16, 21, 0.44, "mp")
    off("piano", 16, 21, 0.34, "mp")
    feet("basses_pizz", 16, 21, 0.44, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 16, part(inst, 4, 10), "pp", "mp")
    hold("horn", 16, part("violas", 4, 10), "pp", "p")
    p("piano", "mp [g2 d3 g3 bb3]!:3.6 r:.4", 21, level=0.44)

    # 22-25: somebody looks round
    p(
        "harp",
        "p c3:.5 g3 c4 eb4 c4 g3 eb3 g3 | g2 d3 g3 bb3 d4 bb3 g3 d3 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 bb3]!:3.5 r:.5",
        22,
        level=0.42,
    )
    p("oboe", "r:4 | r:1 p (bb4:.5 c5 > d5:1.5) r:.5 | r:4 | r:4", 22, level=0.22)
    hold("cellos", 22, "c3 | bb2 | a2 | g2")

    s.trim |= {"harp": -4, "oboe": -7, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (2, 1.05), (5, 1.05), (6, 0.92), (11, 0.92), (12, 1), (15, 1), (16, 0.62), (19, 0.62), (20, 0.46), (21, 0.5), (22, 1.05), (25, 1.05)])  # fmt: skip
