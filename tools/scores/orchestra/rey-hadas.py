"""King of the Fairies: it is said that if it is played three times in the same night, he has to come. So nobody raises their voice, just in case; and in the last part, when it is already too late, here he is.

Who plays, and why. Harp: the clearing in the wood. Cellos and double basses: the roots. Plucked strings: those who have come on tiptoe to see. Bassoon: the one who does not believe in it. Glockenspiel: the first light among the leaves.
Violins and violas: the wood, when it moves without any wind. Horns, trombone and timpani: the king. Frame drum: a heart."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -20
ROUND = (36, 4)
WHY = "The story asks for it: three times, and he comes. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "F/A": ("a2", "c3", "[a3 c4 f4]"),
    "F7": ("f2", "c3", "[a3 c4 eb4]"),
    "Eb": ("eb3", "bb2", "[g3 bb3 eb4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "Cm": ("c3", "g2", "[g3 c4 eb4]"),
    "D7": ("d3", "a2", "[f#3 c4 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | g2 | g2 | f2 | g2 eb3 | bb2 | g2 f2 | g2"
    low_b = "g2 | g2 | f2 | f2 | bb2 a2 | g2 f2 | eb3 d3 | eb3 d3"
    low_c = "g2 | g2 | bb2 c3 | f2 | bb2 | eb3 | bb2 d3 | g2"
    mid_a = "bb3 | bb3 | bb3 | a3 | bb3 | d4 | bb3 a3 | bb3"
    mid_b = "d4 | d4 | c4 | c4 | d4 c4 | bb3 a3 | bb3 c4 | bb3 c4"
    mid_c = "d4 | d4 | d4 eb4 | c4 | bb3 | bb3 | bb3 c4 | bb3"
    top_b = "bb4 | bb4 | a4 | a4 | bb4 a4 | g4 f4 | g4 f#4 | g4 f#4"
    top_c = "bb4 | bb4 | f4 g4 | eb4 | d4 | g4 | f4 f#4 | d4"

    # 0-3: the clearing
    p(
        "harp",
        "p g2:.5 d3 g3 bb3 d4 bb3 g3 d3 | c3 g3 c4 eb4 g3 eb4 c4 g3 | g2 d3 g3 bb3 d4 bb3 g3 d3 | > [d3 a3 c4 f#4]!:3 r:1",
        0,
        level=0.46,
    )
    p("glockenspiel", "r:4 | r:4 | r:2 p g5:.5 bb5 d6:1 | r:4", 0, level=0.13)

    # 4-11: on tiptoe
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    off("harp", 4, 12, 0.34)

    # 12-19: the one who does not believe in it
    feet("harp", 12, 20, 0.42)
    off("harp", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.36)
    hold("bassoon", 12, low_a, level=0.34)
    hold("violas", 12, mid_a)
    s.beat("frame_drum", "o..o....", 12, 7, level=0.15)

    # 20-27: the wood moves
    feet("piano", 20, 28, 0.42)
    off("piano", 20, 28, 0.32)
    feet("basses_pizz", 20, 28, 0.4)
    hold("violins", 20, top_b)
    hold("violas", 20, mid_b)
    hold("cellos", 20, low_b)
    s.beat("frame_drum", "o..oo.o.", 20, 8, level=0.17)

    # 28-35: the king
    feet("piano", 28, 35, 0.5, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    hold("violins", 28, top_c, "pp", "mp")
    hold("violas", 28, mid_c, "pp", "mp")
    hold("cellos", 28, low_c, "pp", "mp")
    hold("horn", 28, "bb3 | bb3 | d4 c4 | c4 | bb3 | bb3 | bb3 c4 | bb3", "pp", "mp", 0.4)
    hold("trombone", 28, low_c, "pp", "p", 0.34)
    p(
        "timpani",
        "p g2:1 r:3 | g2:1 r:3 | r:4 | f2:1 r:3 | bb2:1 r:3 | r:4 | r:2 d3:1 r | g2:1 r:3",
        28,
        level=0.26,
    )
    p("piano", "mp [g2 d3 g3 bb3]!:3 r:1", 35, level=0.46)
    s.beat("frame_drum", "x..oo.o.", 28, 7, level=0.2)

    # 36-39: was he here?
    p(
        "harp",
        "p eb3:.5 g3 bb3 eb4 g3 eb4 bb3 g3 | g2 d3 g3 bb3 d4 bb3 g3 d3 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 bb3 d4]!:3.6 r:.4",
        36,
        level=0.44,
    )
    p("glockenspiel", "r:4 | r:1 p g5:.5 bb5 d6:1 r | r:4 | r:2 pp g5:1.6 r:.4", 36, level=0.12)
    hold("cellos", 36, "eb3 | d3 | d3 | g2")

    s.trim |= {"harp": -4, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 0.92), (11, 0.92), (12, 0.95), (19, 0.92), (20, 0.78), (27, 0.74), (28, 0.64), (35, 0.64), (36, 1), (39, 1.05)])  # fmt: skip
