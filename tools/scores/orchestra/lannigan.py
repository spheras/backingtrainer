"""Lanigan’s Ball: Jeremy Lanigan inherits some money and gives a ball for all his relatives. It begins with good manners and ends in a fight, with the piper under a table. The band goes down the same road, one glass at a time.

Who plays, and why. Harpsichord: the manners, which last sixteen bars. Short bassoon: an uncle. Upright piano: the one of the house, once the harpsichord is shut. Violins, violas and cellos: aunts and cousins.
Clarinet: who tells the other’s secret. Short violins and trombone: the first push. Snare, tambourine and a crash: the furniture."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a song of many verses, and a ball does not finish with the first dance. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "e3 | e3 | d3 | d3 | e3 | b2 | g2 a2 | e3"
    low_b = "e3 | d3 | e3 | b2 | e3 | d3 | g2 a2 | e3"
    mid_a = "g3 | g3 | f#3 | f#3 | g3 | g3 | b3 c4 | b3"
    mid_b = "b3 | a3 | b3 | d4 | b3 | a3 | b3 c4 | b3"
    top_a = "e4 | e4 | d4 | d4 | e4 | e4 | d4 e4 | e4"
    top_b = "g4 | f#4 | g4 | f#4 | g4 | f#4 | d4 e4 | e4"

    # 0-3: good evening, good evening
    p(
        "harpsichord",
        "p e3:.5 g3 b3 e4 b3 g3 | a2 e3 a3 c4 a3 e3 | e3 g3 b3 e4 b3 g3 | > [b2 f#3 a3 d#4]!:1.5 r",
        0,
        level=0.4,
    )

    # 4-19: manners
    feet("harpsichord", 4, 20, 0.42)
    off("harpsichord", 4, 20, 0.36)
    feet("bassoon_short", 12, 20, 0.38)
    off("violas_pizz", 12, 20, 0.34)
    s.beat("triangle", "..o..o", 12, 7, level=0.12)

    # 20-35: the piano is opened
    feet("piano_upright", 20, 36, 0.42)
    off("piano_upright", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.4)
    hold("violas", 28, mid_b)
    hold("cellos", 28, low_b)
    p("clarinet", "r:3 | r:3 | r:3 | r:1.5 p (f#4:.5 b4 > d5:.4) r:.1", 20, level=0.28)
    s.beat("tambourine", "..o..o", 20, 15, level=0.13)

    # 36-51: somebody has said something
    feet("piano_upright", 36, 52, 0.42)
    off("piano_upright", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("snare_tap", "o.oo.o", 36, 15, level=0.1)

    # 52-67: the fight
    feet("piano_upright", 52, 67, 0.48, "mp")
    off("piano_upright", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    feet("trombone_short", 52, 60, 0.28)
    off("violins_short", 52, 60, 0.26)
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "b3 | a3 | b3 | b3 | b3 | a3 | b3 c4 | b3", "pp", "p")
    p("piano_upright", "mf [e3 g3 b3 e4]!:1.5. r", 67, level=0.5)
    s.beat("snare_tap", "x.oo.o", 52, 15, level=0.15)
    s.beat("tambourine", "..o..o", 52, 15, level=0.14)
    s.beat("crash", "x.....", 52, 1, level=0.12)

    # 68-71: the harpsichord, that was open all the time
    p(
        "harpsichord",
        "p e3:.5 g3 b3 e4 b3 g3 | a2 e3 a3 c4 a3 e3 | > [b2 f#3 a3 d#4]!:1.5 r | pp [e3 g3 b3 e4]!:2.5 r:.5",
        68,
        level=0.38,
    )
    p("bassoon_short", "r:3 | r:3 | r:1.5 p b2:1. r:.5 | pp e3:1. r:2", 68, level=0.34)

    s.trim |= {"harpsichord": -8, "piano_upright": -5, "violins": -2, "violins_short": -7, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "trombone_short": -4, "violas_pizz": 0, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (19, 1.05), (20, 1), (35, 0.88), (36, 0.86), (51, 0.78), (52, 0.68), (67, 0.66), (68, 1), (71, 1)])  # fmt: skip
