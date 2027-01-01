"""The Sailor’s Hornpipe: captains had it danced on deck so that the crew did not fall ill on long voyages: pulling a rope that is not there, climbing a ladder that is not there, looking for a land that is not there either.

Who plays, and why. Short bassoon and plucked basses: the boots on the planks. Claves: the planks. Guitar: the one who plays on a barrel. Clarinet: the cabin boy, always late. Violins, violas and cellos: the wind, when it gets up.
Piano: the whole crew. Horns and trombone: a ship that goes by and greets. Cymbal: a wave, one only."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It was danced for as long as the captain wanted, and captains had time. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | b2 | a2 | d3 | g2 c3 | a2 d3 | c3 | g2"
    low_b = "g2 | c3 | a2 | d3 | c3 | a2 d3 | c3 | g2"
    mid_a = "b3 | d4 | c#4 | c4 | d4 e4 | a3 | g3 | g3"
    mid_b = "b3 | c4 | c#4 | a3 | g3 | a3 | g3 | g3"
    top_a = "d4 | g4 | e4 | f#4 | g4 | c4 | c4 | b3"
    top_b = "d4 | e4 | e4 | f#4 | e4 | c4 | c4 | b3"

    # 0-3: everybody on deck
    p(
        "bassoon_short",
        "p g2:1. d3. g2. d3. | c3. g2. c3. g2. | g2. d3. g2. d3. | > d3:.5. d3. d3:1. d3. r",
        0,
        level=0.4,
    )
    s.beat("claves", "o...o...", 0, 3, level=0.12)
    s.beat("claves", "o.o.o...", 3, 1, level=0.12)

    # 4-19: on a barrel
    feet("bassoon_short", 4, 20, 0.36)
    off("guitar", 4, 20, 0.4)
    feet("basses_pizz", 12, 20, 0.4)
    s.beat("claves", "..o...o.", 12, 7, level=0.11)

    # 20-35: the ladder that is not there
    feet("guitar", 20, 36, 0.44)
    off("guitar", 20, 36, 0.38)
    feet("cellos_pizz", 20, 36, 0.4)
    off("violas_pizz", 28, 36, 0.34)
    p("clarinet", "r:4 | r:4 | r:4 | r:2 p (d5:.5 a4 > f#4:.7) r:.3", 20, level=0.28)
    p("clarinet", "r:4 | r:4 | r:4 | r:2 p (d5:.5 a4 > f#4:.7) r:.3", 28, level=0.28)
    s.beat("tambourine", "..o...o.", 20, 15, level=0.12)

    # 36-51: the wind gets up
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("claves", "..o...o.", 36, 15, level=0.11)

    # 52-67: a ship goes by
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 52, "b3 | c4 | c#4 | a3 | g3 | a3 | g3 | g3", "pp", "p")
    hold("horn", 60, "b3 | c4 | c#4 | a3 | g3 | a3 | g3 | g3", "pp", "p")
    hold("trombone", 60, "g2 | c3 | a2 | d3 | c3 | a2 d3 | c3 | g2", level=0.3)
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("crash", "x.......", 52, 1, level=0.1)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.14)
    s.beat("snare_tap", "o...o.oo", 52, 15, level=0.12)

    # 68-71: the cabin boy still does not know that it is over
    p("bassoon_short", "p c3:1. g2. c3. g2. | g2. d3. g2. d3. | > d3. a2. d3. r | pp g2. r:3", 68, level=0.36)
    p("clarinet", "r:4 | r:4 | r:2 p (d5:.5 a4 > f#4:.7) r:.3 | r:1 pp g4:.6. r:2.4", 68, level=0.26)
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:2 r | r:2 pp [g2 d3 g3 b3]!:1.6 r:.4",
        68,
        level=0.4,
    )
    s.beat("claves", "o...o...", 68, 2, level=0.1)

    s.trim |= {"guitar": -11, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (19, 1.1), (20, 1.05), (35, 1), (36, 0.84), (51, 0.76), (52, 0.64), (67, 0.64), (68, 1.1), (71, 1.1)])  # fmt: skip
