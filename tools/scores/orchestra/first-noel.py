"""The First Noel: some poor shepherds, in the fields, on a cold winter’s night. They see a star and do not know what it is; they look at it for a whole verse before they say anything. In the second they are on their way.

Who plays, and why. Harp: the cold. Cellos and bassoon: the shepherds. Glockenspiel: the star. Violas: the sheep, all in a heap. Horns: the east, where it shines.
Piano and bells: the church where it is sung now. Violins: the sky, when they begin to walk. Double basses: the ground, frozen."""

from bt.patterns import patterns

HALL = 2.4
LOUDNESS = -20.5
ROUND = (52, 4)
WHY = "It is a carol of many verses, with the same refrain. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 | d3 | d3:1 a2:1 g2:1 | d3 | d3:1 a2:1 g2:1 | a2 | d3 | d3"
    low_c = "d3 | d3 | g2 | d3 | d3:1 a2:1 g2:1 | a2 | d3 | d3"
    mid_a = "f#3 | d4 | d4:1 c#4:1 b3:1 | d4 | d4:1 c#4:1 b3:1 | c#4 | a3 | a3"
    mid_c = "f#3 | d4 | d4 | d4 | d4:1 c#4:1 b3:1 | c#4 | a3 | a3"
    top_a = "a3 | f#4 | f#4:1 e4:1 d4:1 | f#4 | f#4:1 e4:1 d4:1 | e4 | d4 | d4"
    top_c = "a3 | f#4 | g4 | f#4 | f#4:1 e4:1 d4:1 | e4 | d4 | d4"

    # 0-3: something shines
    p(
        "harp",
        "p d3:.5 a3 d4 f#4 d4 a3 | g2 d3 g3 b3 g3 d3 | d3 a3 d4 f#4 d4 a3 | > [a2 e3 g3 c#4]!:2.5 r:.5",
        0,
        level=0.44,
    )
    p("glockenspiel", "p d6:3 | r:3 | r:1 p a5:.5 d6 f#6:1 | r:3", 0, level=0.13)

    # 4-19: they look at it
    wave("harp", 4, 20, 0.42)
    hold("cellos", 12, low_a)
    hold("bassoon", 12, low_a, level=0.3)
    hold("violas", 12, mid_a)

    # 20-27: the refrain, in a low voice
    wave("harp", 20, 28, 0.4)
    hold("violins", 20, top_c)
    hold("violas", 20, mid_c)
    hold("cellos", 20, low_c)
    feet("basses_pizz", 20, 28, 0.36)
    p("glockenspiel", "r:3 | r:3 | r:1 p g5:.5 b5 d6:1 | r:3", 20, level=0.11)

    # 28-43: on their way
    feet("piano", 28, 44, 0.42)
    off("piano", 28, 44, 0.32)
    feet("basses_pizz", 28, 44, 0.4)
    hold("violas", 28, mid_a)
    hold("cellos", 28, low_a)
    hold("horn", 36, "a3 | a3 | a3:1 a3:1 b3:1 | a3 | a3:1 a3:1 b3:1 | a3 | a3 | a3", level=0.34)
    hold("violins", 36, top_a)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)

    # 44-51: the refrain, in the church
    wave("harp", 44, 51, 0.4, "mp")
    feet("piano", 44, 51, 0.46, "mp")
    off("piano", 44, 51, 0.36, "mp")
    feet("basses_pizz", 44, 51, 0.46, "mp")
    hold("violins", 44, top_c, "pp", "mp")
    hold("violas", 44, mid_c, "pp", "mp")
    hold("cellos", 44, low_c, "pp", "mp")
    hold("horn", 44, "a3 | a3 | b3 | a3 | a3 | a3 | a3 | a3", "pp", "p")
    p("bells", "p d5:3 | r:3 | g4:3 | r:3 | r:3 | r:3 | r:3 | d5:3", 44, level=0.12)
    p("piano", "mp [d3 a3 d4 f#4]!:2.6 r:.4", 51, level=0.44)

    # 52-55: it still shines
    p(
        "harp",
        "p g2:.5 d3 g3 b3 g3 d3 | d3 a3 d4 f#4 d4 a3 | > [a2 e3 g3 c#4]!:2.5 r:.5 | pp [d3 a3 d4 f#4 a4]!:3",
        52,
        level=0.42,
    )
    p("glockenspiel", "r:3 | r:1 p a5:.5 d6 f#6:1 | r:3 | pp d6:3", 52, level=0.12)
    hold("cellos", 52, "b2 | a2 | a2 | d3")

    s.trim |= {"harp": -4, "glockenspiel": -8, "bells": -8, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "bassoon": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.9), (19, 0.88), (20, 0.8), (27, 0.78), (28, 0.84), (35, 0.8), (36, 0.72), (43, 0.7), (44, 0.62), (51, 0.64), (52, 1), (55, 1)])  # fmt: skip
