"""Angels We Have Heard on High: first the shepherds, who tell it to one another in few words, because they are not used to talking; and then what they heard, which cannot be told and has to be sung: one single word, very long.

Who plays, and why. Guitar and bassoon: the shepherds. Plucked strings: the sheep. Harp: the wings. Violins, violas and cellos: the “gloria”, that goes down step by step. Horns: the mountains, that give it back.
Oboe: a shepherd’s pipe. Piano and bells: the church of any village in France."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -20
ROUND = (46, 4)
WHY = "It is a carol of several verses, with the same refrain. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | d3 g2 | b2 | d3 g2"
    top_a = "d4 | f#4 d4 | d4 | f#4 d4"
    low_g = ("g2 e3 | a2 d3 | g2 c3 | d3", "g2:1 d3:1 g2:1 c3:1 | d3")
    mid_g = ("b3 | c4 | b3 c4 | a3", "b3:1 a3:1 b3:1 c4:1 | b3 a3")
    top_g = ("g4 | e4 f#4 | d4 e4 | d4", "d4:1 c4:1 d4:1 e4:1 | d4 c4")

    def gloria(a, soft, loud, horn=False):
        """Twice the long word, and the last chord"""
        for k, last in ((a, ""), (a + 6, " | {}")):
            for inst, x, end in (("violins", top_g, "b3"), ("violas", mid_g, "g3"), ("cellos", low_g, "g2")):
                hold(inst, k, x[0], soft, loud)
                hold(inst, k + 4, x[1] + last.format(end), soft, loud)
            if horn:
                hold("horn", k, "b3 | c4 a3 | b3 c4 | a3", "pp", "p")
                hold("horn", k + 4, "g3 f#3 | g3 f#3" + last.format("b3"), "pp", "p")

    # 0-3: a pipe
    p(
        "guitar",
        "p g2:.5 d3 g3 b3 d4 b3 g3 d3 | c3 g3 c4 e4 g3 e4 c4 g3 | g2 d3 g3 b3 d4 b3 g3 d3 | > [d3 a3 c4 f#4]!:3 r:1",
        0,
        level=0.44,
    )
    p("oboe", "r:4 | r:4 | r:1 p (b4:.5 d5 > b4:1.4) r:.6 | r:4", 0, level=0.26)

    # 4-11: in few words
    feet("guitar", 4, 12, 0.44)
    off("guitar", 4, 12, 0.38)
    hold("bassoon", 8, low_a, level=0.34)
    feet("basses_pizz", 8, 12, 0.36)

    # 12-24: what they heard
    feet("harp", 12, 24, 0.42)
    off("harp", 12, 24, 0.36)
    feet("basses_pizz", 12, 24, 0.38)
    gloria(12, "ppp", "p")
    p("harp", "p [g2 d3 g3 b3]!:3 r:1", 24, level=0.42)

    # 25-32: and they tell it again
    feet("guitar", 25, 33, 0.44)
    off("guitar", 25, 33, 0.38)
    feet("cellos_pizz", 25, 33, 0.4)
    off("violas_pizz", 25, 33, 0.34)
    hold("violins", 29, top_a)
    feet("basses_pizz", 25, 33, 0.38)
    s.beat("tambourine", "..o...o.", 25, 8, level=0.1)

    # 33-45: the church
    feet("piano", 33, 45, 0.48, "mp")
    off("piano", 33, 45, 0.38, "mp")
    feet("basses_pizz", 33, 45, 0.46, "mp")
    gloria(33, "pp", "mp", True)
    p("bells", "p g4:4 | r:4 | r:4 | r:4 | r:4 | r:4 | g4:4", 33, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 45, level=0.46)

    # 46-49: the pipe, by itself
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 b3]!:3.6 r:.4",
        46,
        level=0.42,
    )
    p("oboe", "r:4 | r:1 p (b4:.5 d5 > b4:1.4) r:.6 | r:4 | r:4", 46, level=0.24)
    hold("cellos", 46, "c3 | b2 | a2 | g2")

    s.trim |= {"guitar": -10, "harp": -4, "oboe": -7, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 0.8), (24, 0.8), (25, 1), (32, 0.95), (33, 0.62), (45, 0.62), (46, 1), (49, 1)])  # fmt: skip
