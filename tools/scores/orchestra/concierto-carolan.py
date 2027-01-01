"""O’Carolan’s Concerto: they say that a famous Italian violinist played something difficult before him to see him fail, and that the blind harper played it back at once, and then this, made there and then, so that he should see how it is done in Ireland.

Who plays, and why. Harp: he, and he starts alone. Harpsichord and short cellos: the Italian’s people, who take up the bet. Plucked strings: the tables, that are being pushed back. Oboe: a lady who already takes sides.
Violins, violas and cellos: the concerto of the title. Horns, piano and double basses: the whole house, that has forgotten who was against whom. Frame drum: the landlord, on a barrel."""

from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19
ROUND = (68, 4)
WHY = "It has two parts with their repeats, as the dances have, and in a house it was not played only once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/F#": ("f#3", "a2", "[a3 d4 f#4]"),
    "D/A": ("a2", "d3", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A7/E": ("e3", "a2", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    first = {
        "cellos": "d3 g2 | d3 | a2 d3 | g2 a2 | d3 | a2 d3 | g2 d3 | e3 a2 | g2 | d3 | g2 e3 | a2 | d3 e3 | f#3 g3 | a3 a2 | d3",
        "violas": "a3 b3 | a3 | g3 f#3 | b3 a3 | a3 | a3 | b3 a3 | g3 a3 | b3 | a3 | b3 g#3 | a3 | a3 g3 | a3 b3 | a3 g3 | f#3",
        "violins": "d4 | d4 | c#4 d4 | d4 c#4 | d4 | c#4 d4 | d4 | b3 c#4 | d4 | d4 | d4 b3 | c#4 | d4 c#4 | d4 | d4 c#4 | d4",
    }
    second = {
        "cellos": "d3 | d3 a2 | g2 a2 | a2 d3 | a2 | g2 d3 | d3 a2 | g2 | d3 e3 | e3 | d3 | e3 a2 | d3 | e3 a2 | a2 | d3",
        "violas": "a3 | f#3 a3 | b3 g3 | g3 a3 | a3 | b3 a3 | a3 | b3 | a3 g3 | g3 | a3 | g3 | a3 | g3 | f#3 g3 | f#3",
        "violins": "d4 | d4 c#4 | d4 c#4 | c#4 d4 | c#4 | d4 | d4 c#4 | d4 | d4 b3 | b3 | d4 | b3 c#4 | d4 | b3 c#4 | d4 c#4 | d4",
    }

    # 0-3: he tunes, and smiles
    p(
        "harp",
        "p d3:.5 a3 d4 f#4 d4 a3 f#3 a3 | g2 d3 g3 b3 d4 b3 g3 d3 | d3 a3 d4 f#4 d4 a3 f#3 a3 | > [a2 e3 g3 c#4]!:2.5 r:1.5",
        0,
        level=0.44,
    )

    # 4-11: alone
    feet("harp", 4, 12, 0.46)
    off("harp", 4, 12, 0.4)

    # 12-19: the bet is taken up
    for inst, level in (("harpsichord", 0.42), ("cellos_short", 0.36)):
        feet(inst, 12, 20, level)
    off("harpsichord", 12, 20, 0.36)
    off("harp", 12, 20, 0.3)

    # 20-35: the concerto
    for inst, level in (("harpsichord", 0.4), ("cellos_short", 0.36)):
        feet(inst, 20, 36, level)
    off("harpsichord", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.38)
    hold("violas", 20, first["violas"])
    hold("violins", 28, " | ".join(first["violins"].split(" | ")[8:]))
    s.beat("frame_drum", "o...o...", 20, 16, level=0.14)

    # 36-51: tables against the wall
    feet("cellos_pizz", 36, 52, 0.44)
    off("violas_pizz", 36, 52, 0.38)
    off("harp", 36, 52, 0.32)
    feet("basses_pizz", 36, 52, 0.38)
    hold("violins", 44, " | ".join(second["violins"].split(" | ")[8:]))
    p("oboe", "r:3 p (f#5:.25 e5 > d5:.3) r:.2", 51, level=0.2)
    s.beat("frame_drum", "o..oo.o.", 36, 16, level=0.16)

    # 52-67: who was against whom?
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.4, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 52, second[inst], "pp", "mp")
    hold("horn", 60, " | ".join(second["violas"].split(" | ")[8:]), "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 67, level=0.46)
    s.beat("frame_drum", "x..oo.o.", 52, 15, level=0.19)

    # 68-71: he has the last word
    p(
        "harp",
        "p g2:.5 d3 g3 b3 d4 b3 g3 d3 | d3 a3 d4 f#4 d4 a3 f#3 a3 | > [a2 e3 g3 c#4]!:2.5 r:1.5 | pp [d3 a3 d4 f#4]!:3.5 r:.5",
        68,
        level=0.42,
    )

    s.trim |= {"harp": -4, "harpsichord": -8, "cellos_short": -3, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 1), (19, 1), (20, 0.92), (35, 0.9), (36, 0.94), (51, 0.9), (52, 0.62), (67, 0.62), (68, 1.05), (71, 1.05)])  # fmt: skip
