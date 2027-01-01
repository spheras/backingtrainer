"""Hole in the Wall: Purcell wrote it for a play with a Moor, a queen and several corpses, and he died that same winter. The dancing masters took it out of there, gave it the name of a tavern, and ever since couples go through between other couples with it, as if they went through a wall.

Who plays, and why. Harpsichord and short cellos: the bass, which goes down step by step and is half of the piece. Oboe: the actress. Plucked strings: silk shoes. Bassoon: the same stairs, in the tavern.
Violas and violins: the long gowns, that arrive a moment after those who wear them. Horns, piano and double basses: both rows at once. Triangle: a glass, on the beat that nobody dances."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -19.5
ROUND = (35, 2)
WHY = "Each couple goes through the wall in its turn, and there is a whole row of them. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D7": ("d3", "a2", "[d3 a3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D/F#": ("f#2", "a2", "[a3 d4 f#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "Em/B": ("b2", "e3", "[g3 b3 e4]"),
    "Bm/D": ("d3", "b2", "[f#3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "G/B": ("b2", "d3", "[g3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B": ("b2", "f#3", "[f#3 b3 d#4]"),
    "B7": ("b2", "f#3", "[f#3 b3 f#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g3:4 f#3:2 | e3:4 d3:2 | c3:4 b2:2 | c3:2 d3:2 g2:2",
            "b3:4 a3:2 | g3:4 b3:2 | g3 | g3:2 a3:2 b3:2",
            "d4 | b3:4 d4:2 | e4:4 d4:2 | e4:2 c4:2 d4:2",
        ),
        "b": (
            "e3:4 a2:2 | b2 | e3:4 a2:2 | b2:4 e3:2",
            "g3:4 a3:2 | f#3 | g3:4 a3:2 | g3:2 f#3:2 g3:2",
            "b3:4 c4:2 | d#4 | b3:4 c4:2 | b3:2 a3:2 b3:2",
        ),
        "c": (
            "c3:4 d3:2 | e3:4 f#3:2 | g3:4 f#3:2 | e3:2 d3:2 g2:2",
            "g3:4 a3:2 | g3:4 a3:2 | b3:4 a3:2 | g3:2 a3:2 b3:2",
            "e4:4 d4:2 | b3:4 d4:2 | d4 | b3:4 d4:2",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-1: two rows, and a bow
    p("harpsichord", "p [g2 d3 g3 b3]!:4 [f#2 d3 a3]!:2 | > [d3 a3 c4 f#4]!:4 r:2", 0, level=0.42)

    # 2-9: the stairs go down
    feet("harpsichord", 2, 10, 0.44)
    off("harpsichord", 2, 10, 0.36)
    hold("cellos", 6, parts["a"][0])

    # 10-17: silk shoes
    feet("cellos_pizz", 10, 18, 0.44)
    off("violas_pizz", 10, 18, 0.38)
    off("harpsichord", 10, 18, 0.28)
    hold("bassoon", 10, parts["a"][0] + " | " + parts["a"][0], level=0.34)
    feet("basses_pizz", 10, 18, 0.34)
    s.beat("triangle", "....o.......", 14, 4, level=0.09)

    # 18-25: the long gowns
    feet("harpsichord", 18, 26, 0.42)
    off("harpsichord", 18, 26, 0.34)
    strings(18, "bc", ("violas", "violins"))
    feet("basses_pizz", 18, 26, 0.36)
    p("oboe", "r:6 | r:6 | r:6 | r:4 p (b4:.5 g4 > e4:.7) r:.3", 18, level=0.2)

    # 26-34: both rows at once
    feet("piano", 26, 33, 0.48, "mp")
    off("piano", 26, 33, 0.38, "mp")
    feet("basses_pizz", 26, 33, 0.46, "mp")
    strings(26, "bc", ("violins", "violas", "cellos"), "pp", "mp")
    for k, x in enumerate("bc"):
        hold("horn", 26 + 4 * k, parts[x][1], "pp", "p")
    p("piano", "mp [e3 g3 b3 e4]!:2 [d3 a3 d4]!:2 [g2 d3 g3 b3]!:2 | r:6", 33, level=0.44)
    s.beat("triangle", "....o.......", 26, 7, level=0.1)

    # 35-38: the wall is a wall again
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:4 [b2 g3 d4]!:2 | [a2 e3 a3 c4]!:4 r:2 | > [d3 a3 c4 f#4]!:4 r:2 | pp [g2 d3 g3 b3]!:5 r:1",
        35,
        level=0.38,
    )
    hold("cellos", 35, "c3:4 b2:2 | a2 | d3 | g2")

    s.trim |= {"harpsichord": -8, "bassoon": -5, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.05), (5, 1.05), (6, 1), (9, 1), (10, 0.95), (17, 0.94), (18, 0.9), (25, 0.86), (26, 0.65), (34, 0.65), (35, 1), (38, 1)])  # fmt: skip
