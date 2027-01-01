"""Off She Goes: it was shouted in the shipyards, when the last wedge was knocked away and a ship slid down into the water for the first time. This one is seen from the quay, with a flag in one’s hand.

Who plays, and why. Plucked strings and frame drum: the mallets that knock the wedges. Guitar: the sailors. Clarinet: a gull. Piano: the slipway, and the run down it.
Violins, violas and cellos: the sea, that opens. Horns: her own voice, which nobody had heard yet. Tambourine: the flags."""

from bt.patterns import patterns

HALL = 1.7
LOUDNESS = -19.5
ROUND = (69, 4)
WHY = "It is a jig, and is danced until the musicians are tired. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 g2 | a2 d3 | d3 g2 | d3 a2 | d3 g2 | a2 d3 | b2 e3 | a2 d3"
    low_b = "d3 | e3 a2 | d3 | a2 | d3 | e3 a2 | b2 e3 | a2 d3"
    mid_a = "a3 b3 | c#4 d4 | a3 b3 | a3 c#4 | a3 b3 | c#4 d4 | d4 b3 | c#4 a3"
    mid_b = "d4 | e4 c#4 | d4 | c#4 | d4 | e4 c#4 | d4 b3 | c#4 a3"
    top_a = "d4 | e4 f#4 | d4 | d4 e4 | d4 | e4 f#4 | f#4 g4 | e4 f#4"
    top_b = "f#4 | g4 | f#4 | e4 | f#4 | g4 | f#4 g4 | e4 f#4"
    gull = "r:3 | r:3 | r:3 | r:1.5 p (a4:.25 c#5 > e5:.8) r:.2"

    # 0-3: the mallets
    p(
        "cellos_pizz",
        "p d3:1. r:.5 a2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | > a2:1. r:.5 a2:1. r:.5",
        0,
        level=0.44,
    )
    p("violas_pizz", "p r:1 [f#3 a3]:.5. r:1 [f#3 a3]:.5. | r:1 [g3 b3]:.5. r:1 [g3 b3]:.5. | r:1 [f#3 a3]:.5. r:1 [f#3 a3]:.5. | r:1 [g3 c#4]:.5. r:1.5", 0, level=0.36)  # fmt: skip
    s.beat("frame_drum", "o..o..", 0, 3, level=0.2)

    # 4-19: the sailors
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.4)
    off("violas_pizz", 12, 20, 0.34)
    s.beat("frame_drum", "o..o.o", 4, 15, level=0.2)

    # 20-35: a gull
    feet("guitar", 20, 36, 0.44)
    off("guitar", 20, 36, 0.38)
    feet("cellos_pizz", 20, 36, 0.4)
    feet("basses_pizz", 20, 36, 0.38)
    p("clarinet", gull, 20, level=0.28)
    hold("violas", 28, mid_b)
    s.beat("tambourine", "..o..o", 20, 15, level=0.13)

    # 36-51: she begins to move
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("cellos", 36, low_a)
    hold("violas", 36, mid_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("frame_drum", "o..o.o", 36, 15, level=0.2)

    # 52-68: the sea opens
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "a3 | b3 a3 | a3 | a3 | a3 | b3 a3 | b3 | a3", "pp", "p")
    p("piano", "mp [a2 e3 g3 c#4]!:1.5 [d3 a3 d4 f#4]!:1.5 | r:3", 67, level=0.46)
    s.beat("frame_drum", "x..o.o", 52, 15, level=0.22)
    s.beat("tambourine", "..o..o", 52, 15, level=0.14)

    # 69-72: the quay is empty
    p(
        "guitar",
        "p g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | > [a2 e3 g3 c#4]!:1.5 r | pp [d3 a3 d4 f#4]!:2.6 r:.4",
        69,
        level=0.42,
    )
    p("clarinet", "r:3 | r:1.5 p (a4:.25 d5 > f#5:.8) r:.2 | r:3 | r:3", 69, level=0.24)
    p("horn", "r:3 | r:3 | r:3 | ppp < a3:1 pp > a3:1.6 r:.4", 69, level=0.28)
    s.beat("frame_drum", "o..o..", 69, 2, level=0.16)

    s.trim |= {"guitar": -11, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.05), (11, 1), (12, 0.82), (19, 0.82), (20, 1), (35, 0.92), (36, 0.84), (51, 0.74), (52, 0.64), (68, 0.64), (69, 1.05), (72, 1.05)])  # fmt: skip
