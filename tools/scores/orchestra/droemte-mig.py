"""I dreamt a dream last night: of silk and fine cloth, says the only line of it that was kept. He who wrote it had just copied a whole book of laws, in runes; he had half a page left, and on it he did not put one law more.

Who plays, and why. Harp: the one that hung in every hall of the North. Cellos: the sea under the ice, one note. Bells: a lamp. Plucked strings: somebody walks up and down without a light.
Violas and violins: the silk. Bassoon and horn: the wood of the hall, that creaks. Nobody beats time, because one does not beat time in a dream."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -20.5
ROUND = (20, 4)
WHY = "It is four lines long, and a song like that was sung over and over, with new words. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_line = "g2 | g2:1 d3:1 g2:1 | b2 | g2"
    mid_line = "b3 | b3:1 a3:1 b3:1 | b3 | b3"

    # 0-3: the harp in the hall
    p(
        "harp",
        "p g2:.5 d3 g3 b3 d4 b3 | c3 g3 c4 e4 c4 g3 | g2 d3 g3 b3 d4 b3 | > [d3 a3 c4 f#4]!:2.4 r:.6",
        0,
        level=0.44,
    )
    p("bells", "p g4:3 | r:3 | r:3 | r:3", 0, level=0.12)

    # 4-7: one note under the ice
    wave("harp", 4, 8, 0.42)
    hold("cellos", 4, "g2 | g2 | g2 | g2")

    # 8-11: without a light
    feet("cellos_pizz", 8, 12, 0.44)
    off("violas_pizz", 8, 12, 0.36)
    feet("basses_pizz", 8, 12, 0.36)
    hold("bassoon", 8, low_line, level=0.34)

    # 12-15: silk
    wave("harp", 12, 16, 0.38)
    hold("violas", 12, mid_line)
    hold("cellos", 12, low_line)
    feet("basses_pizz", 12, 16, 0.34)

    # 16-19: and the whole dream
    wave("harp", 16, 19, 0.36)
    feet("piano", 16, 19, 0.42, "mp")
    off("piano", 16, 19, 0.32, "mp")
    feet("basses_pizz", 16, 19, 0.42, "mp")
    hold("violins", 16, "d4 | d4 | d4 | d4", "pp", "mp")
    hold("violas", 16, mid_line, "pp", "mp")
    hold("cellos", 16, low_line, "pp", "mp")
    hold("horn", 16, "g3 | g3:1 f#3:1 g3:1 | g3 | g3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 19, level=0.44)
    p("bells", "p g4:3 | r:3 | r:3 | r:3", 16, level=0.12)

    # 20-23: half a page left
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | g2 d3 g3 b3 g3 d3 | > [d3 a3 c4 f#4]!:2.4 r:.6 | pp [g2 d3 g3 b3]!:2.6 r:.4",
        20,
        level=0.42,
    )
    hold("cellos", 20, "c3 | b2 | a2 | g2")
    p("bells", "r:3 | r:3 | r:3 | pp g4:3", 20, level=0.1)

    s.trim |= {"harp": -4, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (7, 1.05), (8, 1), (11, 1), (12, 0.92), (15, 0.9), (16, 0.56), (19, 0.58), (20, 1.05), (23, 1.05)])  # fmt: skip
