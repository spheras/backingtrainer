"""Between the ox and the grey donkey: the two of them breathe on him, one on each side, and that is all the heating there is. They do it very slowly, since somebody has told them that it is important. Above, a thousand angels, who do not warm anything.

Who plays, and why. Cellos: the ox. Bassoon: the donkey. Harp: the straw, and what moves in it. Plucked strings: the mice, that have also come to look. Violas: the warm breath.
Violins: the angels, who are very high up and very soft. Horn: the night outside. Clarinet: the child, who answers in his sleep. Piano and double basses: all of it, hardly louder."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -20.5
ROUND = (27, 2)
WHY = (
    "It is a lullaby, and he is not asleep yet. The four bars after the last note are for the last time only."
)
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "d3 | c3 f2 | f2 | g2 a2 | d3 f2 | c3 f2 | c3 g2 | a2 d3",
        "violas": "a3 | g3 a3 | a3 | bb3 a3 | a3 | g3 a3 | g3 bb3 | g3 f3",
        "violins": "d4 | c4 | c4 | d4 c#4 | d4 c4 | c4 | c4 d4 | c#4 d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-1: one on each side
    p("cellos", "ppp < d3:2 > d3:1.6 r:.4 | ppp < a2:2 > a2:1.6 r:.4", 0)
    p("bassoon", "r:2 ppp < a2:1 > a2:.8 r:.2 | r:2 ppp < e3:1 > e3:.8 r:.2", 0, level=0.34)
    p("harp", "r:4 | p > [a2 e3 g3 c#4]!:2.5 r:1.5", 0, level=0.42)

    # 2-9: the straw
    wave("harp", 2, 10, 0.44)
    hold("cellos", 6, part("cellos", 4, 8))

    # 10-17: the mice
    feet("cellos_pizz", 10, 18, 0.44)
    off("violas_pizz", 10, 18, 0.38)
    feet("basses_pizz", 10, 18, 0.34)
    hold("violas", 14, part("violas", 4, 8))
    p("clarinet", "r:3 p (c#5:.5 > d5:.4) r:.1", 13, level=0.22)

    # 18-26: a thousand angels
    wave("harp", 18, 25, 0.36)
    feet("piano", 18, 25, 0.42, "mp")
    off("piano", 18, 25, 0.32, "mp")
    feet("basses_pizz", 18, 25, 0.4, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, lines[inst], "pp", "mp")
    hold("horn", 22, part("violas", 4, 8), "pp", "p")
    p("piano", "mp [a2 e3 g3 c#4]!:2 [d3 a3 d4 f4]!:1.6 r:.4 | r:4", 25, level=0.42)

    # 27-30: and they go on breathing
    p(
        "harp",
        "p g2:.5 d3 g3 bb3 d4 bb3 g3 d3 | d3 a3 d4 f4 d4 a3 f3 a3 | > [a2 e3 g3 c#4]!:3 r:1 | pp [d3 a3 d4 f4]!:3.5 r:.5",
        27,
        level=0.42,
    )
    p(
        "cellos",
        "ppp < g2:2 > g2:1.6 r:.4 | ppp < d3:2 > d3:1.6 r:.4 | ppp < a2:2 > a2:1.6 r:.4 | ppp < d3:2 > d3:1.6 r:.4",
        27,
    )

    s.trim |= {"harp": -4, "clarinet": -5, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (2, 1.05), (9, 1), (10, 1), (17, 0.95), (18, 0.67), (26, 0.67), (27, 1.05), (30, 1.05)])  # fmt: skip
