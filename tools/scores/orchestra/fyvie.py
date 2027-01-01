"""The Bonnie Lass o’ Fyvie: a troop of dragoons stops in a village, and the captain loses his heart to a girl who does not want to be an officer’s wife. The troop is in a good mood; the captain, less and less.

Who plays, and why. Guitar: who sings it, in any kitchen. Snare drum and short bassoon: the troop. Clarinet: the girl, who says no with great politeness. Piano: the inn where they sleep.
Violins, violas and cellos: what the captain feels. Horns and trumpet: the order to go on, which has to be obeyed."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a song that tells a story, and one verse is not enough for it. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
    "C/G": ("g2", "c3", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "c3:2 f3:2 | e3:2 g3:2 | c3:2 f3:2 | c3 | c3 | e3 | d3 | g2"
    low_b = "c3 | e3 | f3 | f3 | g3 | g2 | c3:2 f3:2 | c3"
    mid_a = "c4 | c4:2 b3:2 | c4 | c4 | c4 | e4 | d4 | d4"
    mid_b = "c4 | bb3 | a3 | a3 | c4 | b3 | c4 | c4"
    top_a = "e4:2 f4:2 | e4:2 d4:2 | e4:2 f4:2 | e4 | g4 | g4 | f4 | f4"
    top_b = "g4 | g4 | f4 | c4 | e4 | f4 | e4:2 f4:2 | e4"
    says_no = "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:2 p (b4:.5 d5 > g4:.7) r:.3 | r:4"

    # 0-3: a troop comes into the village
    p(
        "bassoon_short",
        "p c3:1. g2. c3. g2. | f2. c3. f2. c3. | c3. g2. c3. g2. | > g2. d3. g2. r",
        0,
        level=0.4,
    )
    p("guitar", "r:4 | r:4 | p [c3 g3 c4 e4]!:2 [c3 g3 c4 e4]! | > [g2 d3 g3 b3]!:3 r:1", 0, level=0.42)
    s.beat("snare_tap", "o...o.oo", 0, 3, level=0.12)

    # 4-19: who sings it
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.38)
    s.beat("snare_tap", "....o.oo", 12, 7, level=0.1)

    # 20-35: the girl
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.38)
    p("clarinet", says_no, 20, level=0.28)
    hold("violas", 20, mid_a)
    hold("cellos", 28, low_b)
    hold("violas", 28, mid_b)

    # 36-51: the inn
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.4)
    p("clarinet", says_no, 36, level=0.28)
    hold("violins", 44, top_b)
    hold("violas", 44, mid_b)
    hold("cellos", 44, low_b)
    s.beat("snare_tap", "..o...o.", 36, 15, level=0.1)

    # 52-67: the order to go on
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_a, "pp", "mp")
    hold("violas", 52, mid_a, "pp", "mp")
    hold("cellos", 52, low_a, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "c4 | bb3 | a3 | a3 | g3 | g3 | c4 | c4", "pp", "p")
    p("trumpet", "r:2 p g4:.5. g4. c5:.7. r:.3", 59, level=0.18)
    p("piano", "mp [c3 g3 c4 e4]!:3 r:1", 67, level=0.44)
    s.beat("snare_tap", "x.ooo.oo", 52, 15, level=0.14)

    # 68-71: they have gone
    p("bassoon_short", "p f2:1. c3. f2. c3. | c3. g2. c3. g2. | > g2. d3. g2. r | pp c3. r:3", 68, level=0.36)
    p("guitar", "r:4 | r:4 | p > [g2 d3 f3 b3]!:3 r:1 | pp [c3 g3 c4 e4]!:3.6 r:.4", 68, level=0.42)
    p("clarinet", "r:4 | r:1 p (g4:.5 c5 > e5:1.6) r:.4 | r:4 | r:4", 68, level=0.26)
    s.beat("snare_tap", "o...o.oo", 68, 2, level=0.09)

    s.trim |= {"guitar": -11, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "trumpet": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (19, 1.05), (20, 0.95), (35, 0.9), (36, 0.85), (51, 0.76), (52, 0.66), (67, 0.64), (68, 1.05), (71, 1.05)])  # fmt: skip
