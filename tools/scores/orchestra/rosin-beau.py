"""Rosin the Beau: an old fiddler puts rosin on his bow for the last time, and leaves orders: no long faces at his funeral, six good friends, and a full glass on his stone. Nobody obeys as gladly as this band.

Who plays, and why. Upright piano: the tavern. Bassoon: old Rosin himself, who gives the orders. Solo violin, at the end: his, in the hands of somebody else. Guitar: the one who sings.
Violins, violas and cellos: the six friends. Horn: the hill where they take him. Triangle: the glasses. Tambourine: the table."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -20
ROUND = (68, 4)
WHY = "It has had dozens of words, and one verse calls for another glass. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | b2 c3 | g2 | e3 d3 | g2 | b2 c3 | g2 d3 | g2"
    low_b = "g2 | c3 | b2 | e3 d3 | g2 | b2 c3 | g2 d3 | g2"
    mid_a = "b3 | b3 c4 | b3 | g3 f#3 | b3 | b3 c4 | b3 a3 | g3"
    mid_b = "b3 | c4 | b3 | g3 f#3 | b3 | b3 c4 | b3 a3 | g3"
    top_a = "d4 | d4 e4 | d4 | b3 c4 | d4 | g4 | d4 c4 | b3"
    top_b = "g4 | g4 | d4 | b3 c4 | d4 | g4 | d4 c4 | b3"
    orders = "r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1.5 p (d3:.5 b2 > g2:.45) r:.05"

    # 0-3: he orders a glass
    p(
        "piano_upright",
        "p g2:1. r:.5 [g3 b3 d4]:1. r:.5 | c3:1. r:.5 [g3 c4 e4]:1. r:.5 | g2:1. r:.5 [g3 b3 d4]:1. r:.5 | > [d3 a3 c4 f#4]!:1.5 r",
        0,
        level=0.42,
    )
    p("bassoon", "r:3 | r:3 | p (g3:.5 d3 b2 > g2:1) r:.5 | r:3", 0, level=0.34)

    # 4-19: the tavern
    feet("piano_upright", 4, 20, 0.42)
    off("piano_upright", 4, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.38)
    p("bassoon", orders, 4, level=0.34)
    s.beat("triangle", "...o..", 12, 7, level=0.12)

    # 20-35: who sings
    feet("guitar", 20, 36, 0.44)
    off("guitar", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.4)
    hold("violas", 20, mid_b)
    hold("cellos", 28, low_b)
    hold("violas", 28, mid_b)
    s.beat("tambourine", "..o..o", 28, 7, level=0.12)

    # 36-51: the hill
    feet("piano", 36, 52, 0.42)
    off("piano", 36, 52, 0.32)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("horn", 44, "b3 | b3 c4 | b3 | b3 a3 | b3 | b3 c4 | b3 a3 | g3", level=0.34)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    hold("violins", 44, top_a)
    feet("basses_pizz", 36, 52, 0.38)

    # 52-67: a full glass
    feet("piano", 52, 67, 0.46, "mp")
    off("piano", 52, 67, 0.36, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "b3 | c4 | b3 | b3 a3 | b3 | b3 c4 | b3 a3 | g3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.44)
    s.beat("tambourine", "..o..o", 52, 15, level=0.13)
    s.beat("triangle", "...o..", 52, 15, level=0.12)

    # 68-71: somebody else has the fiddle now
    p(
        "violin",
        legato("p c5:1.5 e5:1.5 | d5:1.5 b4:1.5 | > c5:1.5 a4:1.5 | pp g4:2.6") + " r:.4",
        68,
        level=0.3,
    )
    p(
        "piano_upright",
        "p c3:1. r:.5 [g3 c4 e4]:1. r:.5 | g2:1. r:.5 [g3 b3 d4]:1. r:.5 | > [d3 a3 c4 f#4]!:1.5 r | pp [g2 d3 b3]!:2.6 r:.4",
        68,
        level=0.38,
    )
    s.beat("triangle", "...o..", 71, 1, level=0.12)

    s.trim |= {"guitar": -11, "piano_upright": -5, "violin": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (19, 1.05), (20, 0.95), (35, 0.9), (36, 0.86), (51, 0.76), (52, 0.66), (67, 0.66), (68, 1.05), (71, 1.05)])  # fmt: skip
