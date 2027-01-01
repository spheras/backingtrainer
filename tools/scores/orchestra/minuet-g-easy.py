"""Minuet in G, the first part only: in that house there were a lot of children, one harpsichord and one notebook, and each one waited for his turn. This is the page that they all began with, and some of them were later more famous than their father, for a while.

Who plays, and why. Harpsichord: the one of the notebook. Cellos, plucked: the smallest one, who counts to three with his foot. Bassoon: an uncle who is a town musician. Glockenspiel: the clock of the room.
Violins, violas and cellos: the older brothers, who cannot wait. Horn: a hunt that goes by outside. Piano and double basses: a piano that will be in this room a hundred years later. Triangle: the cups."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a dance, and there are always more children waiting for their turn. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | b2 | c3 | b2 | a2 | g2 | d3 | d3",
            "b3 | b3 | g3 | b3 | a3 | b3 | a3 | a3",
            "d4 | d4 | e4 | d4 | c4 | d4 | c4 | c4",
        ),
        "b": (
            "g2 | b2 | c3 | b2 | a2 | g2 | d3 | g2",
            "b3 | b3 | g3 | b3 | a3 | b3 | a3 | g3",
            "d4 | d4 | e4 | d4 | c4 | d4 | c4 | b3",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the clock
    p("glockenspiel", "p g5:1 r d6 | g5:1 r c6 | g5:1 r d6 | > a5:1 r:2", 0, level=0.13)
    p(
        "harpsichord",
        "p [g2 d3 g3 b3]!:2.5 r:.5 | [c3 g3 c4 e4]!:2.5 r:.5 | [g2 d3 g3 b3]!:2.5 r:.5 | > [d3 a3 c4 f#4]!:2 r:1",
        0,
        level=0.42,
    )

    # 4-11: the notebook
    feet("harpsichord", 4, 12, 0.44)
    off("harpsichord", 4, 12, 0.36)

    # 12-19: whoever counts to three
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    off("harpsichord", 12, 20, 0.28)
    hold("bassoon", 12, parts["b"][0], level=0.3)
    s.beat("triangle", "o.....", 16, 4, level=0.09)

    # 20-35: the older brothers
    feet("harpsichord", 20, 36, 0.4)
    off("harpsichord", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.36)
    strings(20, "ab", ("violas",))
    strings(28, "b", ("violins", "cellos"))
    p("glockenspiel", "p g5:.5 b5 d6:1 r", 35, level=0.11)
    s.beat("triangle", "o.....", 28, 8, level=0.09)

    # 36-51: a hundred years later
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.46, "mp")
    strings(36, "ab", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, parts["b"][1], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("triangle", "o.....", 36, 15, level=0.11)

    # 52-55: bedtime
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:3 | [g2 d3 g3 b3]!:3 | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        52,
        level=0.38,
    )
    p("glockenspiel", "p g5:1 r c6 | g5:1 r d6 | r:3 | pp g5:1 r:2", 52, level=0.11)

    s.trim |= {"harpsichord": -8, "glockenspiel": -8, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1.05), (12, 1), (19, 1), (20, 0.92), (35, 0.88), (36, 0.63), (51, 0.63), (52, 1), (55, 1)])  # fmt: skip
