"""Huntsmen’s Chorus: in the opera the hunters sing that there is no greater pleasure on earth, and Weber has them sing with the horns, which in those years had no valves and came straight from the wood. It would be a sin to take them away.

Who plays, and why. Horns: the hunt; they open, and are in every section. Plucked strings: the path. Bassoon: the one who tells how big it was. Trombones: the hunters, when they sing.
Violins, violas and cellos: the wood, when the sun gets in. Piano: the inn. Timpani: the boots at the door."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "In the opera it has two verses and the people ask for a third. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/D": ("d3", "g2", "[g3 b3 d4]"),
    "G7/F": ("f2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "C/E": ("e3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 | g2 e3 | d3 | g2 d3", "b3 | b3 | a3 | b3 a3", "d4 | g4 | f#4 | d4 c4"),
        "b": ("g2 | f2 e3 | d3 | g2", "b3 | b3 g3 | b3 a3 | g3", "d4 | f4 e4 | d4 c4 | b3"),
        "c": ("g2 b2 | e3 | a2 | d3", "b3 a3 | b3 | c4 | a3", "d4 d#4 | e4 | e4 | c4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def call(a, level, dyn="p"):
        """The natural notes of a horn, two by two"""
        p(
            "horn",
            f"{dyn} [b3 d4]:1. [b3 d4]:.5. [b3 d4]. [d4 g4]:1. [b3 d4]. | [g3 d4]:1.6 r:2.4",
            a,
            level=level,
        )

    # 0-3: from the wood
    p("horn", "mp [b3 g4]:1. [b3 g4]:.5. [b3 g4]. [d4 g4]:1. [b3 d4]. | p [c4 e4]. [c4 e4]:.5. [c4 e4]. [e4 g4]:1. [c4 e4]. | mp [b3 g4]. [b3 g4]:.5. [b3 g4]. [d4 g4]:1. [b3 d4]. | > [a3 d4]:2 r", 0, level=0.34)  # fmt: skip

    # 4-19: the path
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    hold("horn", 8, "b3 | b3 c4 | b3 a3 | b3", level=0.32)
    hold("horn", 16, "b3 | b3 c4 | b3 a3 | b3", level=0.32)

    # 20-35: how big it was
    feet("cellos_pizz", 20, 36, 0.42)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.36)
    for k, x in enumerate("cbcb"):
        hold("bassoon", 20 + 4 * k, parts[x][0], level=0.32)
    strings(28, "cb", ("violins",))
    call(27, 0.24)

    # 36-51: the sun gets in
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.4)
    strings(36, "abab", ("violas", "cellos"))
    strings(44, "ab", ("violins",))
    hold("horn", 40, "b3 | b3 c4 | b3 a3 | b3", level=0.32)
    hold("horn", 48, "b3 | b3 c4 | b3 a3 | b3", level=0.32)

    # 52-67: when they sing
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, "cbcb", ("violins", "violas", "cellos"), "pp", "mp")
    for k, x in enumerate("cbcb"):
        hold("horn", 52 + 4 * k, {"c": "b3 | b3 | c4 | a3", "b": "b3 | b3 c4 | b3 a3 | b3"}[x], "pp", "mp")
        hold(
            "trombone",
            52 + 4 * k,
            {"c": "g3 f#3 | g3 | a3 | f#3", "b": "g3 | g3 | g3 f#3 | g3"}[x],
            level=0.32,
        )
    p(
        "timpani",
        "p g2:1 r:3 | r:4 | r:4 | d2:1 r d2:.5 d2 d2:1 | g2:1 r:3 | r:4 | d2:1 r d2 r | g2:1 r:3",
        60,
        level=0.26,
    )
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)

    # 68-71: into the wood
    p("horn", "p [c4 e4]:1. [c4 e4]:.5. [c4 e4]. [e4 g4]:1. [c4 e4]. | [b3 d4]. [b3 d4]:.5. [b3 d4]. [d4 g4]:1. [b3 d4]. | > [a3 d4]:2 r | ppp < [g3 d4]:2 > [g3 d4]:1.6 r:.4", 68, level=0.32)  # fmt: skip
    p("cellos_pizz", "p c3:1. r g2. r | g2. r d3. r | > d3. r a2. r | pp g2. r:3", 68, level=0.42)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.1), (11, 1.1), (12, 0.98), (19, 0.98), (20, 0.95), (35, 0.9), (36, 0.82), (51, 0.76), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
