"""Cock o’ the North: a duke was called so, and his pipers played this when he rode past. Pipes have a note that never stops underneath: here it is given to those who can hold it, and the drums do the rest.

Who plays, and why. Bassoon and cellos: the drones. Snare and bass drum: the pipe band. Plucked strings: children, who know the tune with other words. Piano: the hall where it is danced.
Violins and violas: the kilts, when they turn. Horns and trumpet: the duke, who likes to be announced."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a jig, and a piper plays it for as long as there is road. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | g2 c3 | g2 | a2 d3 | g2 | g2 c3 | g2 d3 | g2"
    low_b = "b2 c3 | b2 c3 | g2 | a2 d3 | b2 c3 | b2 c3 | g2 d3 | g2"
    mid_a = "b3 | b3 c4 | b3 | c#4 c4 | b3 | b3 c4 | b3 a3 | g3"
    mid_b = "d4 e4 | d4 e4 | b3 | c4 | d4 e4 | d4 e4 | b3 a3 | g3"
    top_a = "d4 | d4 e4 | d4 | e4 d4 | d4 | d4 e4 | d4 c4 | b3"
    top_b = "g4 | g4 | d4 | e4 f#4 | g4 | g4 | d4 c4 | b3"

    # 0-3: the pipes fill with air
    hold("bassoon", 0, "g2 | g2 | g2 | d3", level=0.38)
    hold("cellos", 0, "d3 | d3 | d3 | a3")
    s.beat("snare_tap", "o.oo.oo.oo.o", 2, 1, level=0.12)
    s.beat("bass_drum", "o..o..", 2, 2, level=0.14)

    # 4-19: the pipers
    hold("bassoon", 4, "g2 | g2 | g2 | d3 | g2 | g2 | g2 | g2", level=0.36)
    hold("cellos", 4, "d3 | d3 | d3 | a2 | d3 | d3 | d3 | d3")
    hold("bassoon", 12, "g2 | g2 | g2 | d3 | g2 | g2 | g2 | g2", level=0.36)
    hold("cellos", 12, "d3 | d3 | d3 | a2 | d3 | d3 | d3 | d3")
    off("violas_pizz", 12, 20, 0.38)
    s.beat("snare_tap", "o.oo.o", 4, 15, level=0.11)
    s.beat("bass_drum", "o..o..", 4, 15, level=0.14)

    # 20-35: the children
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.4)
    hold("violas", 28, mid_b)
    hold("horn", 28, "b3 c4 | b3 c4 | b3 | c4 | b3 c4 | b3 c4 | b3 a3 | g3", level=0.32)
    s.beat("tambourine", "..o..o", 20, 15, level=0.12)

    # 36-51: the hall
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("snare_tap", "o.oo.o", 44, 8, level=0.1)

    # 52-67: the duke goes past
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "b3 c4 | b3 c4 | b3 | c4 | b3 c4 | b3 c4 | b3 a3 | g3", "pp", "p")
    p("trumpet", "r:1.5 p g4:.5. b4. g4. | d5:.7. r:2.3", 59, level=0.18)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.46)
    s.beat("snare_tap", "x.oo.o", 52, 15, level=0.15)
    s.beat("bass_drum", "x..o..", 52, 15, level=0.17)

    # 68-71: the pipes lose their air
    hold("bassoon", 68, "g2 | g2 | d3 | g2", level=0.36)
    hold("cellos", 68, "d3 | d3 | a2 | d3")
    p(
        "violas_pizz",
        "p r:1 [g3 c4 e4]:.5. r:1 [g3 c4 e4]:.5. | r:1 [g3 b3 d4]:.5. r:1 [g3 b3 d4]:.5. | r:3 | pp [g3 b3]:1. r:2",
        68,
        level=0.36,
    )
    s.beat("bass_drum", "o..o..", 68, 2, level=0.1)
    s.beat("snare_tap", "o.oo.o", 68, 2, level=0.07)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "trumpet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.6), (11, 1.6), (12, 1.15), (19, 1.1), (20, 1.1), (35, 0.95), (36, 0.82), (51, 0.74), (52, 0.64), (67, 0.64), (68, 1), (71, 1)])  # fmt: skip
