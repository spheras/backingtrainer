"""Better to change: he wrote it for a play that was given in the house of a duke, and in the play a girl has to be talked into falling in love. The song does the work: pleasure for pain, it says, and that whoever does not love is not really alive.

Who plays, and why. Guitar: the vihuela of the duke’s house. Plucked strings: the shoes of those who sit in the front row. Bassoon: the one who has loved, and sings the bass. Oboe: the girl, who does not say yes yet.
Violas, violins and cellos: the viols, that came in when there was something to celebrate. Horn: the gallery. Piano and double basses: everybody on the stage, for the last verse. Frame drum: the shepherds of the play."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (58, 4)
WHY = "It is a villancico of his time: the refrain comes back after each verse, and it had several. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    refrain = {
        "cellos": "c3 | e3 | f3 | f2 | bb2 | c3 | d3 | d3:1 a2:2 | d3",
        "violas": "g3 | g3 | a3 | a3 | f3 | g3 | a3 | f3:1 e3:2 | f3",
        "violins": "c4 | c4 | c4 | c4 | d4 | c4 | d4 | d4:1 c#4:2 | d4",
    }
    verse = {
        "cellos": "d3 | g2 | bb2 | f2 | f2 | g2 | bb2 | f2",
        "violas": "a3 | bb3 | f3 | a3 | a3 | bb3 | f3 | a3",
        "violins": "f4 | d4 | d4 | c4 | c4 | d4 | d4 | c4",
    }

    # 0-3: the vihuela
    p(
        "guitar",
        "p d3:.5 a3 d4 f4 d4 a3 | g2 d3 g3 bb3 g3 d3 | d3 a3 d4 f4 d4 a3 | > [a2 e3 g3 c#4]!:2 r:1",
        0,
        level=0.46,
    )

    # 4-13: whoever sings it
    feet("guitar", 4, 14, 0.46)
    off("guitar", 4, 14, 0.4)

    # 14-21: the front row
    feet("cellos_pizz", 14, 22, 0.44)
    off("violas_pizz", 14, 22, 0.38)
    hold("violins", 14, verse["violins"])

    # 22-30: the viols
    feet("guitar", 22, 31, 0.42)
    off("guitar", 22, 31, 0.36)
    feet("basses_pizz", 22, 31, 0.36)
    hold("violas", 22, refrain["violas"])
    hold("bassoon", 22, refrain["cellos"], level=0.32)
    s.beat("frame_drum", "o...o.", 22, 9, level=0.15)

    # 31-48: the girl, who does not say yes yet
    feet("cellos_pizz", 31, 49, 0.42)
    off("violas_pizz", 31, 49, 0.36)
    off("guitar", 31, 41, 0.32)
    feet("basses_pizz", 31, 49, 0.38)
    hold("violins", 31, refrain["violins"])
    p("oboe", "r:1 p (f4:.5 e4 > d4:.7) r:.3", 39, level=0.24)
    p("oboe", "r:1 p (f4:.5 g4 > a4:.7) r:.3", 40, level=0.24)
    hold("horn", 41, verse["violas"], level=0.34)
    hold("violins", 41, verse["violins"])
    s.beat("frame_drum", "o...o.", 31, 18, level=0.16)

    # 49-57: everybody on the stage
    feet("piano", 49, 57, 0.48, "mp")
    off("piano", 49, 57, 0.4, "mp")
    feet("basses_pizz", 49, 57, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 49, refrain[inst], "pp", "mp")
    hold("horn", 49, refrain["violas"], "pp", "p")
    p("piano", "mp [d3 a3 d4 f4]!:2.5 r:.5", 57, level=0.46)
    s.beat("frame_drum", "x...o.", 49, 8, level=0.19)

    # 58-61: the stage, empty
    p(
        "guitar",
        "p bb2:.5 f3 bb3 d4 bb3 f3 | d3 a3 d4 f4 d4 a3 | > [a2 e3 a3 c#4]!:2 r:1 | pp [d3 a3 d4]!:2.6 r:.4",
        58,
        level=0.42,
    )
    hold("bassoon", 58, "bb2 | a2 | a2 | d3", level=0.3)

    s.trim |= {"guitar": -10, "oboe": -7, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (13, 1.05), (14, 1), (21, 1), (22, 0.96), (30, 0.95), (31, 0.94), (48, 0.9), (49, 0.62), (57, 0.62), (58, 1.05), (61, 1.05)])  # fmt: skip
