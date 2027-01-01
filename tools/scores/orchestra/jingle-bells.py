"""Jingle Bells: it does not speak of Christmas; it speaks of a sledge with one horse, of going too fast to impress a girl, and of ending up in the snow. The bells were the law, because a sledge makes no noise and one had to be heard coming.

Who plays, and why. Sleigh bells: the harness, and they never stop. Piano of the house: the horse, at a trot. Plucked strings: the runners on the snow. Clarinet: the girl, who is laughing. Trombone: the ditch.
Violins, violas and cellos: the big white field of the refrain. Horns and double basses: the other sledges. Snare drum: the whip, which only cracks in the air. Glockenspiel: snowflakes."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (53, 4)
WHY = "The song has four verses, and the sledge goes round the field with each one. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    verse = {
        "cellos": "g2 | b2 | g2 | c3 | c3 | d3 | d3 | g2 | g2 | b2 | g2 | c3 | a2 | d3 | d3 | g2",
        "violas": "b3 | b3 | b3 | g3 | g3 | a3 | a3 | b3 | b3 | b3 | b3 | g3 | a3 | a3 | a3 | b3",
        "violins": "d4 | d4 | d4 | e4 | e4 | f#4 | f#4 | d4 | d4 | d4 | d4 | e4 | e4 | f#4 | f#4 | d4",
    }
    refrain = {
        "cellos": "g2 | b2 | g2 | b2 | c3 | b2 | a2 | d3 | g2 | b2 | g2 | b2 | c3 | b2 | d3 | g2",
        "violas": "b3 | b3 | b3 | b3 | g3 | b3 | a3 | a3 | b3 | b3 | b3 | b3 | g3 | b3 | a3 | g3",
        "violins": "d4 | d4 | d4 | d4 | e4 | d4 | c#4 | c4 | d4 | d4 | d4 | d4 | e4 | d4 | c4 | b3",
    }

    def half(line, second):
        return " | ".join(line.split(" | ")[8 * second : 8 * second + 8])

    # 0-3: the harness
    s.beat("sleigh_bells", "o.o.o.o.", 0, 20, level=0.1)
    feet("piano_upright", 1, 3, 0.48, "mp")
    off("piano_upright", 1, 3, 0.42, "mp")
    p("piano_upright", "mp d3:1. d3. a2. > d3.", 3, level=0.46)

    # 4-11: at a trot
    feet("piano_upright", 4, 12, 0.46)
    off("piano_upright", 4, 12, 0.4)

    # 12-19: the runners
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.36)
    off("piano_upright", 12, 20, 0.32)
    feet("basses_pizz", 12, 20, 0.36)
    hold("violas", 12, half(verse["violas"], 1))
    p("trombone", "r:2 p (d4:.5 c4 b3 a3) | g3:1. r:3", 18, level=0.3)

    # 20-35: the white field
    feet("piano_upright", 20, 36, 0.42)
    off("piano_upright", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.4)
    hold("violins", 20, refrain["violins"])
    hold("violas", 20, refrain["violas"])
    hold("cellos", 28, half(refrain["cellos"], 1))
    p("clarinet", "r:2 p (d5:.5 b4 > g4:.7) r:.3", 23, level=0.24)
    p("clarinet", "r:2 p (d5:.5 b4 > g4:.7) r:.3", 31, level=0.24)
    s.beat("sleigh_bells", "o.o.o.o.", 20, 33, level=0.1)
    s.beat("snare_tap", "..o...o.", 20, 16, level=0.1)

    # 36-52: all the sledges
    feet("piano", 36, 52, 0.48, "mp")
    off("piano", 36, 52, 0.4, "mp")
    feet("basses_pizz", 36, 52, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, refrain[inst], "pp", "mp")
    hold("horn", 36, refrain["violas"], "pp", "p")
    p(
        "glockenspiel",
        "r:2 p d6:.5 b5 g5 r | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:2 d6:.5 b5 g5 r",
        39,
        level=0.13,
    )
    p("piano", "mp [g2 d3 g3 b3]!:1. [g2 d3 g3 b3 g4]!:1. r:2", 52, level=0.46)
    s.beat("snare_tap", "..o...oo", 36, 16, level=0.13)

    # 53-56: in the ditch
    s.beat("sleigh_bells", "o.o.o.o.", 53, 3, level=0.07)
    p(
        "piano_upright",
        "p g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > d3:1. [f#3 a3 c4]:.5. r a2:1. r | pp [g2 d3 g3 b3]!:3 r:1",
        53,
        level=0.42,
    )
    p("trombone", "r:4 | r:4 | r:2 p (d4:.5 c4 b3 a3) | > g3:1.5 r:2.5", 53, level=0.28)

    s.trim |= {"piano_upright": -5, "clarinet": -5, "glockenspiel": -8, "trombone": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1.05), (12, 0.92), (19, 0.92), (20, 0.82), (35, 0.8), (36, 0.6), (52, 0.62), (53, 1), (56, 1)])  # fmt: skip
