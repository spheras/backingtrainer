"""Gatatumba: in an Andalusian kitchen on Christmas Eve everything that makes a noise is an instrument: the bottle of anise, a mortar, two lids, the jar with a reed through its skin that growls like an old dog. The song is only the noise of all that, said aloud.

Who plays, and why. Guitar: the only one in the house who has studied. Short bassoon: the jar that growls. Tambourine and triangle: the lids and the mortar. Plucked strings: the chairs, drawn up to the fire.
Clarinet: the uncle who arrives late. Violins, violas and cellos: the neighbours, who come in with the cold. Piano, horn and double basses: the whole street dancing. Glockenspiel: the bottle, and a spoon."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (52, 4)
WHY = "It is a carol for a kitchen, and nobody goes to bed on that night. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "c3 | c3 | c3 | g2 | g2 | b2 | g2 | c3",
            "g3 | g3 | g3 | b3 | b3 | b3 | b3 | g3",
            "c4 | c4 | c4 | d4 | d4 | d4 | d4 | c4",
        ),
        "b": (
            "c3 | c3 | e3 | f2 | g2 | c3 | g2 | c3",
            "g3 | g3 | g3 | a3 | b3 | g3 | b3 | g3",
            "c4 | c4 | c4 | c4 | d4 | c4 | d4 | c4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the jar, the lids and the bottle
    p("bassoon_short", "p c3:.5. c3. g2:1. | c3:.5. c3. g2:1. | c3:.5. c3. g2:1. | > g2:1. r", 0, level=0.42)
    s.beat("tambourine", "o.oo", 1, 11, level=0.14)
    p("glockenspiel", "r:2 | r:2 | p g6:.5 e6:.25 e6 g6:.5 r | r:2", 0, level=0.16)

    # 4-11: the one who has studied
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)
    feet("bassoon_short", 8, 12, 0.36)

    # 12-19: the chairs
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    off("guitar", 12, 20, 0.32)
    feet("basses_pizz", 12, 20, 0.36)
    s.beat("tambourine", "o.oo", 12, 8, level=0.13)
    s.beat("triangle", "..o.", 12, 8, level=0.1)

    # 20-35: the neighbours
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.38)
    off("violas_pizz", 28, 36, 0.34)
    strings(20, "ab", ("violas",))
    strings(28, "b", ("violins",))
    feet("bassoon_short", 28, 36, 0.34)
    p("clarinet", "r:2 | r:2 | r:2 | r:1 p (e5:.25 d5 > c5:.3) r:.2", 24, level=0.24)
    p("clarinet", "r:1 p (e5:.25 d5 > c5:.3) r:.2", 35, level=0.24)
    s.beat("tambourine", "o.oo", 20, 16, level=0.13)

    # 36-51: the whole street
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.48, "mp")
    strings(36, "ab", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, parts["b"][1], "pp", "p")
    p(
        "glockenspiel",
        "p [g5 e6]:.5 r [g5 e6] r | r:2 | r:2 | r:2 | r:2 | r:2 | r:2 | r:1 g5:.25 a5 b5 c6",
        36,
        level=0.14,
    )
    p("piano", "mp [c2 g2 e3 g3 c4]!:1.5 r:.5", 51, level=0.46)
    s.beat("tambourine", "x.oo", 36, 15, level=0.17)
    s.beat("triangle", "..o.", 36, 15, level=0.11)
    s.beat("bass_drum", "x...", 36, 15, level=0.15)

    # 52-55: somebody has dropped a lid
    s.beat("tambourine", "o.oo", 52, 3, level=0.1)
    p("bassoon_short", "p c3:.5. c3. g2:1. | c3:.5. c3. g2:1. | > g2:1. r | r:2", 52, level=0.38)
    p("guitar", "p [c3 g3 c4 e4]!:2 | [g2 d3 f3 b3]!:2 | r:2 | pp [c3 g3 c4 e4]!:1.7 r:.3", 52, level=0.4)

    s.trim |= {"guitar": -10, "glockenspiel": -8, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.05), (12, 0.95), (19, 0.95), (20, 0.95), (35, 0.9), (36, 0.62), (51, 0.62), (52, 1.1), (55, 1.1)])  # fmt: skip
