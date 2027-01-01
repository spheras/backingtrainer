"""Petronella: in this dance one turns to the right and moves one place on, four times, until each is where they began. So the music here turns as well: at each corner other people take it, and at the end all the corners play at once.

Who plays, and why. Harpsichord: the first corner. Plucked strings: the second. Short bassoon with oboe: the third. Piano: the floor in the middle. Violins, violas and cellos: the wide skirts, when they turn.
Horns: the four corners together. Triangle and tambourine: the clap that is given in the turn."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a dance that ends where it began, so that it can begin again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_a = "d3 a2 | d3 | g2 e3 | a2 | d3 a2 | d3 | g2 a2 | d3"
    low_b = "d3 | e3 | a2 | d3 a2 | d3 | e3 | a2 | d3"
    mid_a = "a3 c#4 | a3 | g3 g#3 | c#4 | a3 c#4 | a3 | b3 c#4 | a3"
    mid_b = "d4 | b3 | c#4 | d4 c#4 | d4 | b3 | c#4 | d4"
    top_a = "d4 e4 | d4 | b3 d4 | e4 | d4 e4 | d4 | g4 | f#4"
    top_b = "f#4 | g4 | e4 | f#4 e4 | f#4 | g4 | e4 | f#4"

    # 0-3: to your places
    p("harpsichord", "p [d3 a3 d4 f#4]!:1. d3:.5. f#3. a3. d4. f#4:1. | [g2 d3 g3 b3]!:1. g3:.5. b3. d4. b3. g3:1. | [d3 a3 d4 f#4]!:1. d3:.5. f#3. a3. d4. f#4:1. | > [a2 e3 g3 c#4]!:2 r", 0, level=0.4)  # fmt: skip

    # 4-19: the first corner
    feet("harpsichord", 4, 20, 0.42)
    off("harpsichord", 4, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.36)
    s.beat("triangle", "..o...o.", 12, 7, level=0.11)

    # 20-35: the second
    feet("cellos_pizz", 20, 36, 0.44)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    hold("violas", 28, mid_b)
    s.beat("tambourine", "..o...o.", 20, 15, level=0.12)

    # 36-51: the third
    feet("bassoon_short", 36, 52, 0.38)
    off("violas_pizz", 36, 52, 0.38)
    feet("basses_pizz", 36, 52, 0.4)
    p("oboe", "r:4 | r:4 | r:4 | r:3 p (c#5:.5 > e5:.4) r:.1", 36, level=0.24)
    hold("violins", 44, top_a)
    hold("violas", 44, mid_a)
    hold("cellos", 44, low_a)
    s.beat("triangle", "..o...o.", 36, 15, level=0.11)

    # 52-67: all four
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    off("harpsichord", 52, 67, 0.28, "p")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    hold("violins", 52, top_b, "pp", "mp")
    hold("violas", 52, mid_b, "pp", "mp")
    hold("cellos", 52, low_b, "pp", "mp")
    hold("violins", 60, top_b, "pp", "mp")
    hold("violas", 60, mid_b, "pp", "mp")
    hold("cellos", 60, low_b, "pp", "mp")
    hold("horn", 60, "a3 | b3 | a3 | a3 | a3 | b3 | a3 | a3", "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 67, level=0.46)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.14)
    s.beat("triangle", "..o...o.", 52, 15, level=0.12)

    # 68-71: each where they began
    p("harpsichord", "p [g2 d3 g3 b3]!:1. g3:.5. b3. d4. b3. g3:1. | [d3 a3 d4 f#4]!:1. d3:.5. f#3. a3. d4. f#4:1. | > [a2 e3 g3 c#4]!:2 r | pp [d3 a3 d4 f#4]!:3 r:1", 68, level=0.38)  # fmt: skip
    p("bassoon_short", "r:4 | r:4 | r:2 p a2:1. r | pp d3:1. r:3", 68, level=0.34)

    s.trim |= {"harpsichord": -8, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (19, 1.05), (20, 1.1), (35, 1), (36, 1.05), (51, 0.95), (52, 0.62), (67, 0.62), (68, 1), (71, 1)])  # fmt: skip
