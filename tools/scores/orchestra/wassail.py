"""Here We Come A-wassailing: they go from house to house with a big cup that is filled at each door, and they wish love and joy, more and more warmly. At the first door there are three of them; at the last, half the village.

Who plays, and why. Guitar and tambourine: the first three. Short bassoon: the one who carries the cup. Clarinet: the thirsty one. Upright piano: the first house where they are asked in.
Violins, violas and cellos: the good wishes of the chorus. Horns: the big house on the hill. Piano: the big house, inside. Triangle: a coin in the cup."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a song to go from door to door with, and there are more doors. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D7/A": ("a2", "d3", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 | b2 | g2 | d3", "b3 | b3 | b3 | c4", "d4 | d4 | d4 | f#4"),
        "b": ("g2 | f2 c3 | b2 | c3", "b3 | a3 c4 | b3 | g3", "g4 | f4 e4 | d4 | e4"),
        "c": ("g2 a2 | b2 c3 | a2 d3 | g2", "b3 c4 | d4 c4 | c4 | b3", "g4 f#4 | g4 | e4 f#4 | d4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: a knock at the door
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 g3 d3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:1.5 r",
        0,
        level=0.44,
    )
    s.beat("claves", "o.o.o.", 3, 1, level=0.12)

    # 4-19: three of them
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    s.beat("tambourine", "..o..o", 12, 7, level=0.11)
    feet("bassoon_short", 12, 20, 0.34)

    # 20-35: the first house where they are asked in
    feet("piano_upright", 20, 36, 0.42)
    off("piano_upright", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.38)
    strings(20, "bcaa", ("violas",))
    strings(28, "aa", ("cellos",))
    p(
        "clarinet",
        "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1.5 p (a4:.5 d5 > f#5:.4) r:.1",
        28,
        level=0.22,
    )
    s.beat("triangle", "...o..", 20, 15, level=0.11)

    # 36-43: the big house
    feet("piano", 36, 44, 0.44)
    off("piano", 36, 44, 0.34)
    feet("basses_pizz", 36, 44, 0.42)
    strings(36, "bc", ("violins", "violas", "cellos"))
    hold("horn", 40, "b3 a3 | b3 c4 | c4 | b3", level=0.34)

    # 44-51: half the village
    feet("piano", 44, 51, 0.5, "mp")
    off("piano", 44, 51, 0.4, "mp")
    off("guitar", 44, 51, 0.34, "mp")
    feet("basses_pizz", 44, 51, 0.48, "mp")
    strings(44, "bc", ("violins", "violas", "cellos"), "pp", "mf")
    hold("horn", 44, "b3 | c4 | b3 | c4 | b3 a3 | b3 c4 | c4 | b3", "pp", "mp")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("tambourine", "o.oo.o", 44, 7, level=0.13)
    s.beat("triangle", "...o..", 44, 7, level=0.12)

    # 52-55: and on to the next
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:3 | [g2 d3 g3 b3]!:3 | > [d3 a3 c4 f#4]!:1.5 r | pp [g2 d3 g3 b3]!:2.6 r:.4",
        52,
        level=0.42,
    )
    p(
        "bassoon_short",
        "p c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | d3:1. r:2 | pp g2:1. r:2",
        52,
        level=0.34,
    )

    s.trim |= {"guitar": -11, "piano_upright": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.98), (19, 0.98), (20, 0.95), (35, 0.9), (36, 0.76), (43, 0.72), (44, 0.6), (51, 0.6), (52, 1.05), (55, 1.05)])  # fmt: skip
