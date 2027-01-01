"""Red Haired Boy: he was called so on one side of the ocean, and on the other the little beggar boy; he plays in the street, and lives by making people stop. First nobody does.

Who plays, and why. Strumstick: the boy. Guitar: a friend who was passing. Cajon: the box where the coins fall. Clarinet: a girl who knows the tune. Plucked strings: shoes that slow down.
Violins, violas and cellos: the ring of people. Horns: the sun, when it gets to that side of the street. Piano: the bar on the corner, that opens its window."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a reel, and in the street one goes on while somebody is listening. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "g2 | b2 c3 | g2 | f2 | g2 | b2 c3 | g2 d3 | g2"
    low_b = "f2 | f2 c3 | g2 | f2 | g2 | b2 c3 | g2 d3 | g2"
    mid_a = "b3 | d4 e4 | b3 | a3 | b3 | d4 e4 | d4 c4 | b3"
    mid_b = "a3 | a3 g3 | b3 | a3 | b3 | d4 e4 | d4 c4 | b3"
    top_a = "d4 | g4 | d4 | c4 | d4 | g4 | g4 f#4 | d4"
    top_b = "f4 | f4 e4 | d4 | c4 | d4 | g4 | g4 f#4 | d4"

    # 0-3: nobody stops
    p(
        "strumstick",
        "p g3:.5. d4. g3. d4. g3. d4. g3. d4. | g3. e4. g3. e4. g3. e4. g3. e4. | g3. d4. g3. d4. g3. d4. g3. d4. | > [a3 d4]:2 r",
        0,
        level=0.3,
    )

    # 4-19: a friend was passing
    off("strumstick", 4, 20, 0.3)
    feet("guitar", 4, 20, 0.42)
    off("guitar", 12, 20, 0.38)
    s.beat("cajon", "o..oo.o.", 12, 7, level=0.2)
    feet("basses_pizz", 12, 20, 0.38)

    # 20-35: shoes that slow down
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.38)
    feet("cellos_pizz", 20, 36, 0.38)
    off("violas_pizz", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.38)
    p("clarinet", "r:4 | r:4 | r:4 | r:3 p (c5:.5 > a4:.4) r:.1", 20, level=0.24)
    s.beat("cajon", "o..oo.o.", 20, 15, level=0.2)

    # 36-51: the ring of people
    feet("guitar", 36, 52, 0.42)
    off("guitar", 36, 52, 0.38)
    off("strumstick", 36, 52, 0.26)
    feet("basses_pizz", 36, 52, 0.4)
    hold("violas", 36, mid_a)
    hold("cellos", 36, low_a)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("cajon", "o..oo.o.", 36, 15, level=0.2)
    s.beat("clap", "..x...x.", 44, 8, level=0.11)

    # 52-67: the sun
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    off("guitar", 52, 67, 0.34, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 52, "a3 | a3 g3 | b3 | a3 | b3 | b3 c4 | b3 a3 | g3", "pp", "p")
    hold("horn", 60, "a3 | a3 g3 | b3 | a3 | b3 | b3 c4 | b3 a3 | g3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 67, level=0.46)
    s.beat("cajon", "x..oo.o.", 52, 15, level=0.22)
    s.beat("clap", "..x...x.", 52, 15, level=0.12)

    # 68-71: one more coin
    p(
        "strumstick",
        "p g3:.5. e4. g3. e4. g3. e4. g3. e4. | g3. d4. g3. d4. g3. d4. g3. d4. | > [a3 c4]:2 r | pp [g3 b3 d4]:3 r:1",
        68,
        level=0.28,
    )
    p(
        "guitar",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:2 r | pp [g2 d3 g3 b3]!:3 r:1",
        68,
        level=0.42,
    )
    s.beat("cajon", "o.......", 71, 1, level=0.14)

    s.trim |= {"guitar": -11, "strumstick": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (19, 1.05), (20, 1.05), (35, 1), (36, 0.92), (51, 0.84), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
