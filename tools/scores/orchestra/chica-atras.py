"""The Girl I Left Behind Me: it was what the fifes played on the morning when a regiment left a town for good. So it is heard from a window: they form up below, they pass, and the street stays empty.

Who plays, and why. Snare and bass drum: the company, that carries the step from the first bar. Plucked strings: the curtains, and she behind them. Clarinet: a pupil of the band who waves.
Short bassoon and tuba: the boots. Violins, violas and cellos: she who runs down to the street. Horns and trumpet: the band, when it goes past the door."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a march to leave a town with, and was repeated until the last house. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "c3:2 g2:2 | c3:2 d3:2 | g2 | g2 | c3:2 g2:2 | a2 | d3 | g2"
    low_b = "g2 | b2 | g2 | b2:2 d3:2 | c3:2 g2:2 | a2 | d3 | g2"
    mid_a = "e4:2 d4:2 | c4:2 a3:2 | b3 | b3 | e4:2 d4:2 | a3 | a3 | g3"
    mid_b = "b3 | d4 | b3 | d4:2 c4:2 | e4:2 d4:2 | a3 | a3 | g3"
    top_a = "g4 | e4:2 c4:2 | d4 | d4 | g4 | c4 | c4 | b3"
    top_b = "d4 | g4 | d4 | g4:2 f#4:2 | g4 | c4 | c4 | b3"

    # 0-3: they form up
    s.beat("snare_tap", "o...o...o.o.oooo", 0, 1, level=0.12)
    s.beat("snare_tap", "o.ooo.ooo.ooo.o.", 2, 1, level=0.12)
    s.beat("bass_drum", "o...o...", 0, 20, level=0.14)
    p(
        "bassoon_short",
        "p g2:1. d3. g2. d3. | c3. g2. c3. g2. | g2. d3. g2. d3. | > d3. a2. d3. r",
        0,
        level=0.4,
    )

    # 4-19: from the window
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.38)
    s.beat("snare_tap", "o.ooo.oo", 4, 15, level=0.1)

    # 20-35: she runs down
    feet("piano", 20, 36, 0.44)
    off("piano", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.42)
    hold("violas", 20, mid_a)
    hold("cellos", 20, low_a)
    hold("violas", 28, mid_b)
    hold("cellos", 28, low_b)
    hold("violins", 28, top_b)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:3 p (b4:.5 > d5:.3) r:.2", 20, level=0.26)
    s.beat("snare_tap", "o...o.oo", 20, 15, level=0.11)

    # 36-51: the band goes past the door
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.38, "mp")
    feet("basses_pizz", 36, 51, 0.44, "mp")
    feet("tuba", 44, 51, 0.34, "p")
    hold("violins", 36, top_a, "pp", "mp")
    hold("violas", 36, mid_a, "pp", "mp")
    hold("cellos", 36, low_a, "pp", "mp")
    hold("violins", 44, top_b, "pp", "mp")
    hold("violas", 44, mid_b, "pp", "mp")
    hold("cellos", 44, low_b, "pp", "mp")
    hold("horn", 44, "b3 | b3 | b3 | b3:2 a3:2 | c4:2 b3:2 | a3 | a3 | g3", "pp", "p")
    p("trumpet", "r:3 p g4:.5. b4. | d5:.7. r:3.3", 43, level=0.18)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 51, level=0.46)
    s.beat("bass_drum", "x...o...", 36, 15, level=0.18)
    s.beat("snare_tap", "x.ooo.oo", 36, 15, level=0.15)

    # 52-55: the street stays empty
    p("cellos_pizz", "p c3:1. r g3. r | g2. r d3. r | > d3. r a2. r | pp g2. r:3", 52, level=0.42)
    p("clarinet", "r:4 | r:1 p (d5:.5 b4 > g4:1.6) r:.4 | r:4 | r:4", 52, level=0.28)
    p("violas_pizz", "r:4 | r:4 | r:4 | pp [g3 b3]:1. r:3", 52, level=0.38)
    s.beat("bass_drum", "o...o...", 52, 2, level=0.1)
    s.beat("snare_tap", "o...o.oo", 52, 2, level=0.07)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "trumpet": -5, "tuba": -4, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (19, 1.1), (20, 0.84), (35, 0.76), (36, 0.66), (51, 0.64), (52, 1.1), (55, 1.1)])  # fmt: skip
