"""Joseph dearest, Joseph mine: she is tired and asks him to help her rock the child, and he says yes, gladly. In the churches of the Middle Ages there was a real cradle before the altar, and they rocked it in time, singing this.

Who plays, and why. Harp: the cradle, over and back, which is why it is there nearly all the time. Cellos and violas: her hand and his. Bassoon: Joseph, who answers in few words. Plucked double basses: the rocker on the floor.
Violins and horns: the church that sings. Clarinet: the child, not quite asleep. Triangle: the little bell that hung from the cradle."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -20
ROUND = (46, 4)
WHY = "A cradle is not rocked once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    first = {
        "cellos": "f2 | a2 | f2 | a2 | bb2 | bb2 c3 | f2 | c3 | f2",
        "violas": "a3 | a3 | a3 | a3 | f3 | f3 g3 | a3 | g3 | a3",
        "violins": "c4 | c4 | c4 | c4 | d4 | d4 e4 | c4 | bb3 | c4",
    }
    second = {
        "cellos": "f2 | a2 bb2 | a2 bb2 | g2 c3 | f2 | a2 | c3 f2 | f2 | a2 | f2 | bb2 c3 | f2",
        "violas": "a3 | a3 f3 | a3 f3 | f3 g3 | a3 | a3 | g3 a3 | a3 | a3 | a3 | f3 g3 | f3",
        "violins": "c4 | c4 d4 | c4 d4 | b3 c4 | c4 | c4 | bb3 c4 | c4 | c4 | c4 | d4 bb3 | a3",
    }

    # 0-3: the cradle
    wave("harp", 0, 3, 0.44)
    p("harp", "p > [c3 g3 bb3 e4]!:2.5 r:.5", 3, level=0.42)
    s.beat("triangle", "o.....", 0, 3, level=0.09)

    # 4-12: her hand
    wave("harp", 4, 13, 0.42)
    hold("cellos", 4, first["cellos"])

    # 13-24: and his
    wave("harp", 13, 25, 0.38)
    hold("bassoon", 13, second["cellos"], level=0.34)
    hold("violas", 13, second["violas"])
    feet("basses_pizz", 13, 25, 0.34)
    s.beat("triangle", "o.....", 17, 8, level=0.08)

    # 25-33: not quite asleep
    feet("cellos_pizz", 25, 34, 0.42)
    off("harp", 25, 34, 0.38)
    feet("basses_pizz", 25, 34, 0.34)
    hold("violins", 25, first["violins"])
    hold("violas", 25, first["violas"])
    p("clarinet", "r:2 p (c5:.5 > a4:.4) r:.1", 28, level=0.24)

    # 34-45: the church that sings
    wave("harp", 34, 45, 0.34)
    feet("piano", 34, 45, 0.42, "mp")
    off("piano", 34, 45, 0.32, "mp")
    feet("basses_pizz", 34, 45, 0.42, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 34, second[inst], "pp", "mp")
    hold("horn", 34, second["violas"], "pp", "p")
    p("piano", "mp [f2 c3 f3 a3]!:2.5 r:.5", 45, level=0.44)
    s.beat("triangle", "o.....", 34, 12, level=0.1)

    # 46-49: asleep
    p(
        "harp",
        "p bb2:.5 f3 bb3 d4 bb3 f3 | f2 c3 f3 a3 f3 c3 | > [c3 g3 bb3 e4]!:2.5 r:.5 | pp [f2 c3 f3 a3]!:2.6 r:.4",
        46,
        level=0.4,
    )
    hold("cellos", 46, "bb2 | a2 | g2 | f2")
    s.beat("triangle", "o.....", 46, 2, level=0.06)

    s.trim |= {"harp": -4, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (12, 1.05), (13, 0.9), (24, 0.9), (25, 0.9), (33, 0.88), (34, 0.54), (39, 0.54), (40, 0.66), (45, 0.66), (46, 1.05), (49, 1.05)])  # fmt: skip
