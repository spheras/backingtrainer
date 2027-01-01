"""Scots Wha Hae: what a king says to those who are with him, in the dark, the night before the battle. He does not shout: he is asking who wants to go home. The sun comes up only in the second verse.

Who plays, and why. Drum and timpani, very soft: an army that waits. Cellos, violas and double basses: the men, close together. Bassoon: the oldest of them. Horns: the hills.
Harp: the bard who will tell it. Violins: the first light. Trombone: the answer, when it is given. Piano: the ground under everybody, in the second verse."""

from bt.patterns import patterns

HALL = 2.4
LOUDNESS = -20.5
ROUND = (68, 4)
WHY = "It is a song of several verses, and was sung standing as an anthem. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g3 | f#3 | g3 | g3 | g3 | g3 | g3 | e3"
    low_b = "g2 | b2 | e3 | b2 | e3 | c3 | g2 | d3"
    low_c = "g3 | g3 | g3 | g3 | d3 | a2 | d3 | d3"
    low_d = "g2 | b2 | e3:2 b2:1 | e3 | c3 | c3 | g2 | g2"
    mid_a = "b3 | a3 | b3 | b3 | c4 | c4 | c4 | c4"
    mid_b = "b3 | b3 | b3 | b3 | g3 | g3 | g3 | f#3"
    mid_c = "d4 | d4 | d4 | b3 | d4 | c#4 | d4 | c4"
    mid_d = "b3 | b3 | b3 | g3 | g3 | g3 | g3 | g3"
    top_b = "d4 | d#4 | e4 | d#4 | b3 | c4 | b3 | c4"
    top_c = "g4 | g4 | g4 | g4 | f#4 | e4 | f#4 | f#4"
    top_d = "d4 | d#4 | e4:2 d#4:1 | e4 | c4 | c4 | b3 | b3"
    root = "g2 | d2 | g2 | g2 | c3 | c3 | c3 | c3"

    # 0-3: they wait
    hold("cellos", 0, "g3 | g3 | g3 | f#3")
    hold("basses", 0, "g2 | c3 | g2 | d2")
    s.beat("bass_drum", "o.....", 0, 20, level=0.14)
    s.beat("snare_tap", "..o.oo", 12, 8, level=0.08)

    # 4-19: in the dark
    hold("cellos", 4, low_a)
    hold("violas", 4, mid_a)
    hold("basses", 4, root)
    hold("cellos", 12, low_b)
    hold("violas", 12, mid_b)
    hold("bassoon", 12, low_b, level=0.34)
    feet("basses_pizz", 12, 20, 0.36)

    # 20-35: the first light
    off("harp", 20, 36, 0.34)
    feet("harp", 20, 36, 0.4)
    hold("violins", 20, top_c)
    hold("violas", 20, mid_c)
    hold("cellos", 20, low_c)
    hold("horn", 28, mid_d)
    hold("violins", 28, top_d)
    hold("cellos", 28, low_d)
    feet("basses_pizz", 20, 36, 0.38)

    # 36-51: who goes home?
    off("piano", 36, 52, 0.3)
    feet("piano", 36, 52, 0.4)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violas", 44, mid_b)
    hold("cellos", 44, low_b)
    hold("violins", 44, top_b)
    hold("horn", 44, "b3 | b3 | b3 | b3 | g3 | g3 | g3 | a3", level=0.34)
    s.beat("snare_tap", "o.o.oo", 44, 8, level=0.1)

    # 52-67: nobody
    off("piano", 52, 66, 0.36, "mp")
    feet("piano", 52, 66, 0.46, "mp")
    feet("basses_pizz", 52, 67, 0.44, "mp")
    hold("violins", 52, top_c, "pp", "mp")
    hold("violas", 52, mid_c, "pp", "mp")
    hold("cellos", 52, low_c, "pp", "mp")
    hold("horn", 52, "d4 | d4 | d4 | b3 | a3 | a3 | a3 | c4", "pp", "p")
    hold("trombone", 60, low_d, "pp", "p", 0.36)
    hold("violins", 60, top_d, "pp", "mp")
    hold("violas", 60, mid_d, "pp", "mp")
    hold("cellos", 60, low_d, "pp", "mp")
    hold("horn", 60, "b3 | b3 | b3 | b3 | g3 | g3 | g3 | g3", "pp", "p")
    p("timpani", "p " + bars(f"{x}:1 r:2" for x in "g2 g2 g2 g2 d2 a2 d2 d2".split()), 52, level=0.24)
    s.beat("snare_tap", "o.o.oo", 52, 14, level=0.12)
    p("piano", "mp [g2 d3 g3 b3]!:3 | r:3", 66, level=0.44)

    # 68-71: the bard
    p(
        "harp",
        "p [c3 g3 c4 e4]!:3 | [g2 d3 g3 b3]!:3 | > [c3 g3 c4 e4]!:3 | pp [g2 d3 g3 b3 d4]!:3",
        68,
        level=0.44,
    )
    hold("cellos", 68, "g3 | g3 | g3 | g2")
    hold("horn", 68, "e4 | d4 | c4 | b3", level=0.3)
    s.beat("bass_drum", "o.....", 68, 3, level=0.12)

    s.trim |= {"harp": -4, "violins": -3, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "trombone": -3, "basses_pizz": -4, "basses": -2, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.15), (4, 1.2), (11, 1.15), (12, 1.05), (19, 1), (20, 0.84), (35, 0.76), (36, 0.84), (51, 0.74), (52, 0.64), (59, 0.62), (67, 0.54), (68, 0.95), (71, 1)])  # fmt: skip
