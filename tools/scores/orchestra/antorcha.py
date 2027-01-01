"""Bring a Torch, Jeanette, Isabella: two girls who were milking have seen the child, and now they run through the whole village shouting; and when everybody has come out with lights they have to be told to be quiet, because he is asleep. That is the whole story, and it is told in one breath.

Who plays, and why. Harp: sparks. Plucked strings: wooden shoes, running. Short bassoon: the neighbour, who cannot find his. Oboe: Jeanette. Clarinet: Isabella. Glockenspiel: windows being lit, one after another.
Violins, violas and cellos: the street, full of light. Horns: those of the next village. Piano and double basses: everybody, before they are told to hush. Tambourine: Provence."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (58, 4)
WHY = "It is a dance that was given words, and they have to run to more than one village. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | g2:1 d3:1 g2:1 | d3 | g2:2 d3:1 | g2 | b2 | d3 | g2 | g2 | b2 | g2 | g2:2 d3:1 | e3 | d3 | a2 | g2:2 d3:1 | g2 | d3 | g2 | d3 | b2:2 d3:1 | g2 | d3 | g2 | d3 | g2 | g2",
        "violas": "b3 | b3:1 a3:1 b3:1 | a3 | b3:2 a3:1 | b3 | b3 | a3 | b3 | b3 | b3 | b3 | b3:2 a3:1 | g3 | a3 | a3 | b3:2 a3:1 | b3 | a3 | b3 | a3 | b3:2 a3:1 | b3 | a3 | b3 | a3 | b3 | b3",
        "violins": "d4 | d4 | f#4 | d4:2 c4:1 | d4 | d4 | f#4 | d4 | d4 | d4 | d4 | d4:2 c4:1 | b3 | a3 | e4 | d4:2 c4:1 | d4 | f#4 | d4 | f#4 | d4:2 c4:1 | d4 | f#4 | d4 | f#4 | d4 | d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-3: sparks
    p(
        "harp",
        "p g3:.5 b3 d4 g4 b4 d5 | g3 c4 e4 g4 c5 e5 | g3 b3 d4 g4 b4 d5 | > [d3 a3 c4 f#4]!:2 r:1",
        0,
        level=0.42,
    )

    # 4-11: two girls who were milking
    feet("harp", 4, 12, 0.44)
    off("harp", 4, 12, 0.38)

    # 12-20: wooden shoes
    feet("cellos_pizz", 12, 21, 0.44)
    off("violas_pizz", 12, 21, 0.38)
    feet("basses_pizz", 12, 21, 0.36)
    s.beat("tambourine", "o...o.", 12, 9, level=0.11)

    # 21-30: windows
    feet("harp", 21, 31, 0.42)
    off("harp", 21, 31, 0.36)
    feet("basses_pizz", 21, 31, 0.36)
    hold("violins", 21, part("violins", 17, 27))
    p("glockenspiel", "r:3 | p d6:1 r:2 | r:3 | b5:1 r:2 | r:3 | d6:1 r:2", 21, level=0.12)
    p("oboe", "r:3 | p (b4:.5 d5 g5:.9) r:1.1", 29, level=0.22)

    # 31-46: the one who cannot find his shoes
    feet("cellos_pizz", 31, 47, 0.42)
    off("violas_pizz", 31, 47, 0.38)
    feet("basses_pizz", 31, 47, 0.38)
    feet("bassoon_short", 31, 47, 0.34)
    for k in (39,):
        hold("violas", k, part("violas", 8, 16))
        hold("violins", k, part("violins", 8, 16))
    p("clarinet", "r:2 p (b4:.5 > d5:.4) r:.1", 38, level=0.24)
    s.beat("tambourine", "o...o.", 31, 16, level=0.12)

    # 47-57: the street, full of light
    feet("piano", 47, 56, 0.48, "mp")
    off("piano", 47, 56, 0.4, "mp")
    feet("basses_pizz", 47, 56, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 47, part(inst, 16, 27), "pp", "mp")
    hold("horn", 47, part("violas", 16, 27), "pp", "p")
    p("glockenspiel", "r:3 | p d6:1 r:2 | r:3 | b5:1 r:2 | r:3 | d6:1 r:2", 48, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5 | r:3", 56, level=0.46)
    s.beat("tambourine", "x.o.o.", 47, 10, level=0.14)

    # 58-61: hush
    p(
        "harp",
        "pp c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2 r:1 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        58,
        level=0.42,
    )
    p("oboe", "r:3 | pp (b4:.5 d5 > b4:.9) r:1.1 | r:3 | r:3", 58, level=0.22)

    s.trim |= {"harp": -4, "oboe": -7, "clarinet": -5, "glockenspiel": -8, "bassoon_short": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 0.98), (20, 0.98), (21, 0.98), (30, 0.95), (31, 0.94), (38, 0.94), (39, 0.86), (46, 0.84), (47, 0.62), (57, 0.62), (58, 1.05), (61, 1.05)])  # fmt: skip
