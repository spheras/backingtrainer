"""Bonnie Dundee: a viscount leaves Edinburgh on horseback, in a temper, with all those who wear a bonnet behind him. So nobody here walks: the three beats are a gallop, and it is heard coming from far away.

Who plays, and why. Plucked violas, cellos and basses: the hoofs. Horns: the hunt, and the gate of the city that opens. Snare drum: the harness. Piano: the street of stones.
Violins, violas and cellos: the cloaks in the wind. Bassoon: the councillors, who watch them go. Trumpet, twice: he who rides in front. Timpani: the gate that shuts."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It has eleven verses and a chorus, and there is a lot of road left. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "G/D": ("d3", "g2", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D7/A": ("a2", "d3", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | b2 | c3 | b2:2 d3:1 | g2 | g2 | a2 | d3"
    low_c = "g2 | g2 | d3 | d3 | d3 | d3 | g2 | b2"
    low_d = "g2 | a2 | b2 | c3 | d3 | d3 | g2:2 c3:1 | g2"
    mid_c = "b3 | b3 | a3 | a3 | c4 | c4 | b3 | b3"
    mid_d = "b3 | c4 | d4 | e4 | b3 | c4 | b3:2 c4:1 | b3"
    top_c = "d4 | d4 | c4 | c4 | f#4 | f#4 | d4 | d4"
    top_d = "d4 | f#4 | g4 | g4 | d4 | f#4 | d4:2 e4:1 | d4"

    # 0-3: they are heard coming
    p(
        "cellos_pizz",
        "p g2:1. d3:.5. g3. d3:1. | c3. g3:.5. c4. g3:1. | g2. d3:.5. g3. d3:1. | > d3. a2:.5. d3. r:1",
        0,
        level=0.44,
    )
    p("horn", "r:3 | r:3 | p [g3 d4]:1. [g3 d4]:.5. [g3 d4]. [b3 d4]:1. | > [a3 d4]:1.6 r:1.4", 0, level=0.32)
    s.beat("snare_tap", "o.ooo.", 0, 3, level=0.1)

    # 4-19: the hoofs
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    hold("horn", 12, "b3 | d4 | e4 | d4:2 c4:1 | b3 | a3 | b3:2 c4:1 | b3", level=0.32)
    s.beat("snare_tap", "o.ooo.", 4, 15, level=0.1)

    # 20-35: the street of stones
    feet("piano", 20, 36, 0.44)
    off("piano", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.42)
    feet("bassoon", 20, 28, 0.4)
    hold("violins", 28, top_d)
    hold("violas", 20, mid_c)
    hold("violas", 28, mid_d)
    hold("cellos", 28, low_d)
    s.beat("snare_tap", "o...o.", 20, 15, level=0.1)

    # 36-51: on the open road
    off("violins_pizz", 36, 52, 0.3)
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.38)
    hold("bassoon", 36, low_a, level=0.34)
    hold("horn", 44, "b3 | d4 | e4 | d4:2 c4:1 | b3 | a3 | b3:2 c4:1 | b3", level=0.34)
    p("trumpet", "r:3 | r:3 | r:3 | r:1 p (g4:.5 b4) > d5:.6. r:.4", 48, level=0.2)
    s.beat("snare_tap", "o.ooo.", 36, 15, level=0.11)

    # 52-67: all the bonnets
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_c, "pp", "mp")
    hold("violas", 52, mid_c, "pp", "mp")
    hold("cellos", 52, low_c, "pp", "mp")
    hold("violins", 60, top_d, "pp", "mp")
    hold("violas", 60, mid_d, "pp", "mp")
    hold("cellos", 60, low_d, "pp", "mp")
    hold("horn", 60, "b3 | a3 | b3 | c4 | b3 | a3 | b3:2 c4:1 | b3", "pp", "p")
    p("timpani", "p " + bars(f"{x}:1 r:2" for x in "g2 d2 g2 g2 d2 d2 g2 g2".split()), 60, level=0.26)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.44)
    s.beat("snare_tap", "o.ooo.", 52, 15, level=0.14)

    # 68-71: far away
    p(
        "cellos_pizz",
        "p c3:1. g3:.5. c4. g3:1. | g2. d3:.5. g3. d3:1. | > d3. a2:.5. d3. r:1 | pp [g2 d3]:1. r:2",
        68,
        level=0.44,
    )
    p(
        "horn",
        "r:3 | p [g3 d4]:1. [g3 d4]:.5. [g3 d4]. [b3 d4]:1. | > [a3 c4]:1.6 r:1.4 | pp [g3 b3]:2.5 r:.5",
        68,
        level=0.3,
    )
    p("timpani", "r:3 | r:3 | r:3 | p g2:1 r:2", 68, level=0.2)
    s.beat("snare_tap", "o.ooo.", 68, 2, level=0.08)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "trumpet": -5, "violins_pizz": -2, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (19, 1.1), (20, 0.85), (35, 0.76), (36, 1.1), (51, 1.05), (52, 0.66), (67, 0.64), (68, 1.1), (71, 1.1)])  # fmt: skip
