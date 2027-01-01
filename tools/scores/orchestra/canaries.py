"""Canaries: it was said that it came from the islands, and that is why it was danced with feathers, like savages in a play. In truth it is a quarrel with the heels: one goes up, stamps the best he knows, and goes back with his nose in the air; and now you.

Who plays, and why. Frame drums: the heels of one and the heels of the other. Guitar: the little one that was already in every barber’s shop. Plucked strings: the feathers. Harpsichord: the lady’s turn.
Short bassoon: an uncle who stamps too late. Violins, violas and cellos: the hall. Horns and double basses: when both of them stamp at once. Hands: the people, who take sides."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (37, 4)
WHY = "One answers the other until one of them is tired, as the book says. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 | b2 | c3 g2 | d3 g2", "b3 | b3 | g3 b3 | a3 b3", "d4 | d4 | e4 d4 | d4"),
        "b": (
            "g2 | b2 | c3:3 b2:1 | d3:3 g2:1",
            "b3 | b3 | g3:3 b3:1 | a3:3 b3:1",
            "d4 | d4 | e4:3 d4:1 | f#4:3 d4:1",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the heels
    s.beat("frame_drum", "x..xx.x.", 0, 1, level=0.22)
    s.beat("frame_drum_small", "x..xx.x.", 1, 1, level=0.2)
    s.beat("frame_drum", "x..xx.x.", 2, 1, level=0.22)
    p("guitar", "r:4 | r:4 | p [g2 d3 g3 b3]!:1. r:3 | > [d3 a3 d4 f#4]!:2.5 r:1.5", 0, level=0.44)

    # 4-11: one
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)
    s.beat("frame_drum", "o..oo.o.", 4, 4, level=0.18)
    s.beat("frame_drum_small", "o..oo.o.", 8, 4, level=0.16)

    # 12-19: and now you
    feet("harpsichord", 12, 20, 0.42)
    off("harpsichord", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.36)
    feet("bassoon_short", 16, 20, 0.34)
    s.beat("frame_drum", "o...o...", 12, 8, level=0.15)
    s.beat("clap", "....o...", 16, 4, level=0.1)

    # 20-27: the feathers
    feet("cellos_pizz", 20, 28, 0.44)
    off("violas_pizz", 20, 28, 0.38)
    off("guitar", 20, 28, 0.3)
    feet("basses_pizz", 20, 28, 0.38)
    strings(20, "aa", ("violins",))
    s.beat("frame_drum", "o..oo.o.", 20, 4, level=0.18)
    s.beat("frame_drum_small", "o..oo.o.", 24, 4, level=0.16)

    # 28-36: both at once
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    strings(28, "bb", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 28, parts["b"][1] + " | " + parts["b"][1], "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:1 r:2 [g2 d3 g3 b3]!:1 | r:4", 35, level=0.46)
    s.beat("frame_drum", "x..xx.x.", 28, 8, level=0.2)
    s.beat("clap", "....o...", 28, 7, level=0.12)

    # 37-40: with his nose in the air
    s.beat("frame_drum", "o..oo.o.", 37, 1, level=0.14)
    s.beat("frame_drum_small", "o..oo.o.", 38, 1, level=0.12)
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:1. r:3 | [g2 d3 g3 b3]!:1. r:3 | > [d3 a3 d4 f#4]!:2.5 r:1.5 | pp [g2 d3 g3 b3]!:3 r:1",
        37,
        level=0.42,
    )

    s.trim |= {"guitar": -10, "harpsichord": -8, "bassoon_short": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 1), (19, 1), (20, 0.94), (27, 0.92), (28, 0.62), (36, 0.62), (37, 1.1), (40, 1.1)])  # fmt: skip
