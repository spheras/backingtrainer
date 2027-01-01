"""Still, still, still: the name says all that there is to do. Nobody in this band plays loud at any time, and the accompaniment leaves more and more air, until only the breathing is left.

Who plays, and why. Harp: the one who rocks. Violas and cellos: the blanket. Clarinet: a sigh, in the places where the tune is still. Violins: the snow on the roof. Horn, very far: the mountains round Salzburg.
Glockenspiel, three notes: a star in the window. Double basses, plucked: the heart of the child."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -22
ROUND = (46, 4)
WHY = "It is a lullaby, and is sung until it is no longer needed. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "r": ("g2 | g2 | e3 | d3", "b3 | b3 | g3 | a3", "d4 | d4 | b3 | c4"),
        "e": ("d3 | g2", "a3 | g3", "c4 | b3"),
        "m": ("d3 | a2 | g2 | b2", "a3 | a3 | b3 | b3", "c4 | f#4 | d4 | d4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for x in kinds:
            for inst in who:
                hold(inst, a, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)
            a += 2 if x == "e" else 4

    # 0-3: the one who rocks
    p("harp", "p g2:.5 d3 g3 b3 | c3 g3 c4 e4 | g2 d3 g3 b3 | > [d3 a3 c4 f#4]!:1.6 r:.4", 0, level=0.44)

    # 4-18: the blanket
    wave("harp", 4, 19, 0.42)
    strings(11, "mm", ("cellos",))
    p("clarinet", "r:1 p (b4:.5 > d5:.4) r:.1", 9, level=0.2)

    # 19-30: the snow on the roof
    wave("harp", 19, 31, 0.4)
    strings(19, "rere", ("violas", "cellos"))
    strings(25, "re", ("violins",))
    hold("horn", 25, "b3 | b3 | b3 | a3 | a3 | b3", level=0.28)

    # 31-45: the star in the window
    wave("harp", 31, 45, 0.42)
    strings(32, "mmre", ("violins", "violas", "cellos"), "ppp", "p")
    feet("basses_pizz", 32, 45, 0.34)
    p("glockenspiel", "r:2 | r:1 p g5:.5 b5", 39 - 1, level=0.12)
    p("harp", "p [g2 d3 g3 b3]!:2", 45, level=0.4)

    # 46-49: breathing
    p("harp", "p c3:.5 g3 c4 e4 | > g2 d3 g3 b3 | [d3 a3 c4]!:2 | pp [g2 d3 g3 b3]!:2", 46, level=0.4)
    hold("violas", 46, "g3 | g3 | f#3 | g3")
    p("glockenspiel", "r:2 | r:2 | r:2 | r:1 pp d6:1", 46, level=0.12)

    s.trim |= {"harp": -4, "glockenspiel": -8, "clarinet": -5, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (18, 1), (19, 0.9), (30, 0.85), (31, 0.82), (45, 0.8), (46, 1), (49, 1)])  # fmt: skip
