"""The Rattling Bog: in the bog there is a tree, on the tree a branch, on the branch a nest, and each time everything has to be said again. So does this band: every eight bars somebody new comes in, and nobody who came in leaves.

Who plays, and why. Bassoon: the bog. Guitar: the tree that is in it. Plucked violas and cellos: the branches. Strumstick: the nest. Violas and cellos: the bird, that sits down. Clarinet: the chick, that talks when nobody asks it.
Violins: the feather on its wing. Horns: the valley, with everything inside. Frame drum and tambourine: those who sing it, who beat the table."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (69, 4)
WHY = "It is a song that grows at each verse, and has no end until somebody runs out of breath. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("f2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 f2 | c3 | g2 | a2 d3 | g2 b2 | c3 | g2 | d3 g2"
    low_b = "g2 d3 | g2 d3 | g2 | a2 d3 | g2 d3 | g2 d3 | g2 | d3 g2"
    mid_a = "b3 | g3 | b3 | g3 f#3 | b3 | g3 | g3 | f#3 g3"
    mid_b = "b3 c4 | b3 c4 | b3 | g3 f#3 | b3 c4 | b3 c4 | b3 | f#3 g3"
    top_a = "d4 f4 | e4 | d4 | c#4 c4 | d4 f4 | e4 | d4 | c4 b3"
    top_b = "d4 | d4 | d4 | c#4 c4 | d4 | d4 | d4 | c4 b3"

    # 0-3: the bog
    p(
        "bassoon_short",
        "p g2:1. d3. g2. d3. | c3. g2. c3. g2. | g2. d3. g2. d3. | > d3. a2. d3. r",
        0,
        level=0.42,
    )

    # 4-35: a tree, a branch, a nest, a bird
    feet("bassoon_short", 4, 52, 0.38)
    off("guitar", 4, 67, 0.38)
    feet("guitar", 4, 67, 0.42)
    off("violas_pizz", 12, 52, 0.36)
    feet("cellos_pizz", 12, 52, 0.4)
    off("strumstick", 20, 67, 0.26)
    s.beat("frame_drum", "o..oo.o.", 20, 47, level=0.18)
    feet("basses_pizz", 20, 67, 0.4)
    hold("violas", 28, mid_b)
    hold("cellos", 28, low_b)

    # 36-51: a chick
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    p("clarinet", "r:4 | r:4 | r:4 | r:2 p (d5:.5 c5 > a4:.7) r:.3", 36, level=0.28)
    p("clarinet", "r:4 | r:4 | r:4 | r:2 p (d5:.5 c5 > a4:.7) r:.3", 44, level=0.28)
    s.beat("tambourine", "..o...o.", 36, 31, level=0.12)
    hold("violins", 44, top_a)

    # 52-68: a feather, and the whole valley
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 52, "b3 a3 | b3 a3 | b3 | g3 a3 | b3 a3 | b3 a3 | b3 | a3 b3", "pp", "p")
    hold("horn", 60, "b3 a3 | b3 a3 | b3 | g3 a3 | b3 a3 | b3 a3 | b3 | a3 b3", "pp", "p")
    off("piano", 52, 67, 0.36, "mp")
    feet("piano", 52, 67, 0.46, "mp")
    p("piano", "mp [d3 a3 c4 f#4]!:1.5 r:.5 [g2 d3 g3 b3]!:2 | r:4", 67, level=0.46)
    p("guitar", "mp r:2 [g2 d3 g3 b3]!:2~ | > [g2 d3 g3 b3]:2.6 r:1.4", 67, level=0.42)

    # 69-72: and the bog, down in the valley
    p("bassoon_short", "p c3:1. g2. c3. g2. | g2. d3. g2. d3. | > d3. a2. d3. r | pp g2. r:3", 69, level=0.38)
    p("clarinet", "r:4 | r:4 | r:2 p (d5:.5 c5 > a4:.7) r:.3 | r:1 pp b4:.6. r:2.4", 69, level=0.26)
    p("guitar", "r:4 | r:4 | r:4 | r:1 p [g2 d3 g3 b3]!:2.5 r:.5", 69, level=0.4)

    s.trim |= {"guitar": -11, "strumstick": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (19, 1.05), (20, 0.9), (35, 0.85), (36, 0.8), (51, 0.74), (52, 0.62), (68, 0.62), (69, 1.1), (72, 1.1)])  # fmt: skip
