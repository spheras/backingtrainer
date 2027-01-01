"""Soldier’s Joy: what a soldier of 1760 was glad of was not written down, but it was danced to everywhere. Here it is pay day, in the yard of the barracks: first two of them, then whoever has coins in their pocket.

Who plays, and why. Guitar and strumstick: two who have got their pay. Short bassoon: the sergeant, who pretends that he does not see. Clap: those who are still in the queue. Clarinet: a girl from the village.
Piano, violins, violas and cellos: the whole village, which came in by the gate. Horns: the evening call, that nobody hears. Snare: the barracks."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a reel, and has been going round since 1760. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/A": ("a2", "d3", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A": ("a2", "e3", "[e3 a3 c#4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 | d3 g2 | d3 | e3 a2 | d3 | d3 g2 | a2 | d3"
    low_b = "d3 | a2 | d3 | g2 a2 | b2 | e3 a2 | d3 a2 | d3"
    mid_a = "a3 | d4 | a3 | b3 c#4 | a3 | d4 | d4 c#4 | a3"
    mid_b = "d4 | c#4 | d4 | b3 c#4 | d4 | e4 c#4 | d4 c#4 | d4"
    top_a = "d4 | f#4 g4 | d4 | e4 | d4 | f#4 g4 | f#4 g4 | f#4"
    top_b = "f#4 | e4 | f#4 | g4 e4 | f#4 | g4 | f#4 g4 | f#4"

    # 0-3: the coins are counted
    p(
        "strumstick",
        "p d3:.5. a3. d4. a3. d3. a3. d4. a3. | d3. g3. d4. g3. d3. g3. d4. g3. | d3. a3. d4. a3. d3. a3. d4. a3. | > [a3 e4]:2 r",
        0,
        level=0.3,
    )
    s.beat("clap", "..x...x.", 1, 2, level=0.12)

    # 4-19: two with their pay
    feet("guitar", 4, 20, 0.44)
    off("guitar", 4, 20, 0.38)
    off("strumstick", 12, 20, 0.28)
    feet("basses_pizz", 12, 20, 0.4)
    s.beat("clap", "..x...x.", 12, 7, level=0.12)

    # 20-35: the sergeant
    feet("bassoon_short", 20, 36, 0.38)
    off("guitar", 20, 36, 0.38)
    off("strumstick", 20, 36, 0.28)
    feet("basses_pizz", 20, 36, 0.4)
    hold("violas", 28, mid_b)
    s.beat("snare_tap", "o...o.oo", 20, 15, level=0.11)

    # 36-51: the gate is open
    feet("piano", 36, 52, 0.44)
    off("piano", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.42)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    p("clarinet", "r:4 | r:4 | r:4 | r:1 p (g4:.5 a4 > b4:.8) r:1.2", 36, level=0.28)
    s.beat("clap", "..x...x.", 36, 15, level=0.12)

    # 52-67: nobody hears the call
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    off("guitar", 52, 67, 0.36, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "a3 | a3 | a3 | b3 a3 | b3 | b3 a3 | a3 | a3", "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 67, level=0.46)
    s.beat("snare_tap", "x.ooo.oo", 52, 15, level=0.14)
    s.beat("clap", "..x...x.", 52, 15, level=0.13)

    # 68-71: the last coin
    p(
        "strumstick",
        "p d3:.5. g3. d4. g3. d3. g3. d4. g3. | d3. a3. d4. a3. d3. a3. d4. a3. | > [a3 e4]:2 r | pp [d3 a3 d4]:3 r:1",
        68,
        level=0.28,
    )
    p(
        "guitar",
        "p [g2 d3 g3 b3]!:4 | [d3 a3 d4 f#4]!:4 | > [a2 e3 g3 c#4]!:2 r | pp [d3 a3 d4 f#4]!:3 r:1",
        68,
        level=0.42,
    )
    p("bassoon_short", "r:4 | r:4 | r:2 p a2:1. r | pp d3:1. r:3", 68, level=0.34)

    s.trim |= {"guitar": -11, "strumstick": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "clarinet": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.05), (19, 1.05), (20, 1), (35, 0.92), (36, 0.84), (51, 0.76), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
