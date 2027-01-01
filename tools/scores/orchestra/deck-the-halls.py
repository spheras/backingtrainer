"""Deck the Halls: branches of holly are brought in from the snow, somebody climbs on a chair, and the ones below answer “fa la la” to all that he says. It was a song for New Year’s Eve in Wales, where there was a harp in each house.

Who plays, and why. Harp: the one of the house. Plucked strings: the steps with the branches. Glockenspiel: the things that shine. Short bassoon: he who holds the chair. Piano: the hall, when the candles are lit.
Violins, violas and cellos: those who answer. Horns: the fire in the chimney. Triangle and tambourine: the children, who are in the way."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (61, 4)
WHY = "It is a carol of several verses, and there are more halls. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "C7": ("c3", "g2", "[e3 g3 bb3]"),
    "G7": ("g2", "d3", "[f3 g3 b3]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_p = "f2 | f2 | bb2 g2 | c3 f2"
    low_q = "c3 | f3 c3 | a2 bb2 | g2 c3"
    mid_p = "a3 | a3 | bb3 g3 | g3 f3"
    mid_q = "bb3 | c4 bb3 | c4 d4 | b3 bb3"
    top_p = "f4 | c4 | d4 | bb3 a3"
    top_q = "e4 | f4 e4 | f4 | d4 e4"

    # 0-3: the harp of the house
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 a3 f3 c3 | bb2 f3 bb3 d4 f4 d4 bb3 f3 | f2 c3 f3 a3 c4 a3 f3 c3 | > [c3 g3 bb3 e4]!:2 r",
        0,
        level=0.46,
    )
    p("glockenspiel", "r:4 | r:4 | r:2 p f5:.5 a5 c6:1 | r:4", 0, level=0.13)

    # 4-19: branches from the snow
    feet("harp", 4, 20, 0.44)
    off("harp", 4, 20, 0.38)
    feet("cellos_pizz", 8, 20, 0.4)
    off("violas_pizz", 12, 20, 0.36)
    s.beat("triangle", "..o...o.", 12, 7, level=0.11)

    # 20-27: from the top of the chair
    feet("bassoon_short", 20, 28, 0.36)
    off("violas_pizz", 20, 28, 0.38)
    feet("cellos_pizz", 20, 28, 0.4)
    hold("violas", 20, mid_q)
    hold("violas", 24, mid_p)
    s.beat("triangle", "..o...o.", 20, 7, level=0.11)

    # 28-47: the candles
    feet("piano", 28, 48, 0.44)
    off("piano", 28, 48, 0.34)
    feet("basses_pizz", 28, 48, 0.4)
    for a in (32, 36, 40, 44):
        hold("violas", a, mid_p)
        hold("cellos", a, low_p)
    for a in (40, 44):
        hold("violins", a, top_p)
    p("glockenspiel", "r:4 | r:4 | r:4 | r:2 p f5:.5 a5 c6:1", 36, level=0.11)
    s.beat("tambourine", "..o...o.", 36, 11, level=0.11)

    # 48-60: fa la la
    feet("piano", 48, 59, 0.48, "mp")
    off("piano", 48, 59, 0.38, "mp")
    feet("basses_pizz", 48, 59, 0.46, "mp")
    for a, x in ((48, "q"), (52, "p"), (56, "p")):
        hold("violins", a, top_q if x == "q" else top_p, "pp", "mp")
        hold("violas", a, mid_q if x == "q" else mid_p, "pp", "mp")
        hold("cellos", a, low_q if x == "q" else low_p, "pp", "mp")
    hold("horn", 52, "a3 | a3 | bb3 g3 | g3 a3", "pp", "p")
    hold("horn", 56, "a3 | a3 | bb3 g3 | g3 a3", "pp", "p")
    p("piano", "mp [c3 g3 bb3]!:2 [f2 c3 f3 a3]!:2 | r:4", 59, level=0.46)
    s.beat("tambourine", "..o...o.", 48, 11, level=0.13)
    s.beat("triangle", "..o...o.", 48, 11, level=0.11)

    # 61-64: the one on the chair comes down
    p(
        "harp",
        "p bb2:.5 f3 bb3 d4 f4 d4 bb3 f3 | f2 c3 f3 a3 c4 a3 f3 c3 | > [c3 g3 bb3 e4]!:2 r | pp [f2 c3 f3 a3 c4]!:3.6 r:.4",
        61,
        level=0.42,
    )
    p("bassoon_short", "r:4 | r:4 | r:2 p c3:1. r | pp f2:1. r:3", 61, level=0.34)
    p("glockenspiel", "r:4 | r:4 | r:4 | r:1 p f5:.5 a5 c6:1.6 r:.4", 61, level=0.12)

    s.trim |= {"harp": -4, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (19, 1.1), (20, 1.05), (27, 1), (28, 0.88), (39, 0.8), (40, 0.76), (47, 0.74), (48, 0.64), (60, 0.64), (61, 1.05), (64, 1.05)])  # fmt: skip
