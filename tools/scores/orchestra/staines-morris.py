"""Staines Morris: first of May, very early, with the grass wet. Eight men who on any other day are perfectly serious tie bells round their knees and jump to wake the earth, and the earth, to be left in peace, sends up the flowers.

Who plays, and why. Frame drum: the earth, asleep. Strumstick: the one who leads the file. Bells of the sleigh: the knees. Plucked strings: the first steps, still cold. Bassoon: the oldest of the dancers.
Violins, violas and cellos: the sun. Piano and double basses: when the eight of them land at the same time. Horn: the village, looking out of its windows. Oboe: the girl of the flowers."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (45, 4)
WHY = "It is a dance, and it goes on until the last house of the village. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
    "B": ("b2", "f#3", "[f#3 b3 d#4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "e3 b2 | a2 e3 | e3 a2 | b2 e3",
            "g3 f#3 | a3 g3 | g3 a3 | f#3 g3",
            "b3 b3 | c4 b3 | b3 c4 | a3 b3",
        ),
        "b": ("g2 | d3 e3 | g2 | d3 e3", "b3 | a3 g3 | b3 | a3 g3", "d4 | d4 b3 | d4 | d4 b3"),
        "c": ("g2 | c3 g2 | e3 a2 | b2 e3", "b3 | g3 b3 | g3 a3 | f#3 g3", "d4 | e4 d4 | b3 c4 | a3 b3"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the earth, asleep
    s.beat("frame_drum", "o..oo.o.", 0, 12, level=0.19)
    hold("bassoon", 0, "e3 | e3 | e3 | b2", level=0.36)
    p("strumstick", "r:4 | r:4 | p e4:.5 g4 b4 g4 e4:1. b4:1. | > f#4:.5 a4 b4 a4 f#4:1.5 r:.5", 0, level=0.3)

    # 4-11: the file
    feet("cellos_pizz", 4, 12, 0.44)
    off("strumstick", 4, 12, 0.3)
    off("violas_pizz", 8, 12, 0.34)

    # 12-23: with cold knees
    feet("cellos_pizz", 12, 24, 0.44)
    off("violas_pizz", 12, 24, 0.38)
    feet("basses_pizz", 12, 24, 0.38)
    for k, x in enumerate("bcc"):
        hold("bassoon", 12 + 4 * k, parts[x][0], level=0.32)
    s.beat("frame_drum", "o..oo.o.", 12, 12, level=0.17)
    s.beat("sleigh_bells", "o.o.o.o.", 16, 8, level=0.08)

    # 24-31: the sun
    feet("cellos_pizz", 24, 32, 0.4)
    off("strumstick", 24, 32, 0.28)
    feet("basses_pizz", 24, 32, 0.38)
    strings(24, "aa", ("violas", "violins"))
    s.beat("frame_drum", "o...o...", 24, 8, level=0.15)
    p("oboe", "r:4 | r:4 | r:4 | r:2.5 p (b4:.5 > g4:.7) r:.3", 28, level=0.24)

    # 32-44: eight men landing
    feet("piano", 32, 43, 0.48, "mp")
    off("piano", 32, 43, 0.38, "mp")
    feet("basses_pizz", 32, 43, 0.48, "mp")
    strings(32, "bcc", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 36, "b3 | g3 b3 | b3 a3 | a3 g3 | b3 | g3 b3 | b3 a3 | a3 g3", "pp", "p")
    p("piano", "mp [b2 f#3 a3 d#4]!:1 r [e2 b2 e3 g3]!:2 | r:4", 43, level=0.46)
    s.beat("frame_drum", "x..oo.o.", 32, 12, level=0.21)
    s.beat("sleigh_bells", "o.o.o.o.", 32, 12, level=0.09)

    # 45-48: the last house
    s.beat("frame_drum", "o..oo.o.", 45, 3, level=0.13)
    p("strumstick", "p e4:.5 g4 b4 g4 e4:1. b4:1. | e4:.5 g4 b4 g4 e4:1.5 r:.5 | r:4 | r:4", 45, level=0.28)
    hold("bassoon", 45, "e3 | e3 | b2 | e3", level=0.34)
    p("cellos_pizz", "p e3:1. r b2. r | e3. r b2. r | > b2. r f#3. r | pp e3. r:3", 45, level=0.4)

    s.trim |= {"strumstick": -8, "bassoon": -5, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.05), (12, 0.98), (23, 0.95), (24, 0.92), (31, 0.9), (32, 0.62), (44, 0.62), (45, 1.1), (48, 1.1)])  # fmt: skip
