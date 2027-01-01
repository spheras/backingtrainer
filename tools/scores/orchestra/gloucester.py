"""Gloucestershire Wassail: they go from door to door with a big bowl of beer, and drink to the health of the master, of the mistress and of the cows, each one by her name. By the third house the cows are the ones who get the best wishes.

Who plays, and why. Guitar: the one who knows the verses. Plucked strings: the first street, still walking straight. Bassoon: the cow Cherry. Horn: the cow Fillpail. Clarinet: the maid who draws the bolt.
Tambourine: the bowl. Violins, violas and cellos: the warm kitchen. Piano and double basses: all of them round the table. Glockenspiel: the spoons."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is sung from door to door, and there is always one door more. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | b2 | d3 | g2 | a2 | c3 | b2 | d3",
            "b3 | b3 | a3 | b3 | c4 | a3 | b3 | a3",
            "d4 | d4 | f#4 | d4 | e4 | e4 | d4 | f#4",
        ),
        "b": (
            "g2 | b2 | g2 | d3 | g2 | c3:2 g2:1 | d3 | g2",
            "b3 | b3 | b3 | a3 | b3 | g3:2 b3:1 | a3 | g3",
            "d4 | d4 | d4 | f#4 | d4 | e4:2 d4:1 | c4 | b3",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: a knock at the door
    p(
        "guitar",
        "p g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | c3:1. [g3 c4 e4]:.5. r [g3 c4 e4]. r | g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | > [d3 a3 c4 f#4]!:2 r:1",
        0,
        level=0.46,
    )
    p("bassoon", "r:3 | r:3 | r:1 p (g2:.9 > d3:.8) r:.3 | r:3", 0, level=0.34)

    # 4-11: the one who knows the verses
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)

    # 12-19: a street, still straight
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    s.beat("tambourine", "o...o.", 12, 8, level=0.12)
    p("clarinet", "r:3 | r:1 p (d5:.5 b4 > g4:.8) r:.2", 18, level=0.24)

    # 20-35: the cows
    feet("cellos_pizz", 20, 36, 0.42)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    hold("bassoon", 20, parts["a"][0], level=0.34)
    hold("horn", 28, parts["b"][1], level=0.36)
    strings(28, "b", ("violins",))
    s.beat("tambourine", "o...o.", 20, 16, level=0.13)

    # 36-51: round the table
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.48, "mp")
    strings(36, "ab", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, parts["b"][1], "pp", "p")
    p("glockenspiel", "r:1 p d6:.5 r d6 r | r:3 | r:3 | r:3 | r:1 d6:.5 r d6 r", 43, level=0.14)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("tambourine", "x...o.", 36, 15, level=0.16)

    # 52-55: the next door
    p(
        "guitar",
        "p c3:1. [g3 c4 e4]:.5. r [g3 c4 e4]. r | g2:1. [g3 b3 d4]:.5. r [g3 b3 d4]. r | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        52,
        level=0.42,
    )
    p("bassoon", "r:3 | r:1 p (g2:.9 > d3:.8) r:.3 | r:3 | r:3", 52, level=0.34)
    s.beat("tambourine", "o...o.", 52, 2, level=0.08)

    s.trim |= {"guitar": -10, "clarinet": -5, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.95), (19, 0.95), (20, 0.96), (35, 0.92), (36, 0.63), (51, 0.63), (52, 1.05), (55, 1.05)])  # fmt: skip
