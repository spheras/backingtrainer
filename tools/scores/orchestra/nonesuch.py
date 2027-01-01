"""Nonesuch: from the first English book of dances, of 1651, when a book like that was nearly a crime. The shutters are closed, there are candles, and it is danced almost without feet, in case somebody goes by.

Who plays, and why. Guitar: the lute of the house. Harpsichord: the candles. Plucked strings: the feet, that hardly touch the floor. Oboe: a lady who looks between the shutters. Cellos and violas: the long curtains.
Violins and bassoon: the couples, who by now have forgotten to be careful. Frame drum: a finger on the table. Triangle: a glass."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -20
ROUND = (36, 4)
WHY = "It is a dance, and each couple needs the tune once more. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("a2 | a2 | a2 | a2", "c4 | a3 | c4 | a3", "e4 | e4 | e4 | e4"),
        "b": ("c3 | a2 | c3 | a2", "c4 | a3 | c4 | a3", "g4 | e4 | g4 | e4"),
        "c": ("g2 | a2 | e3 | a2", "b3 | a3 | b3 | a3", "d4 | e4 | e4 | c4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the shutters are closed
    p(
        "guitar",
        "p a2:.5 e3 a3 c4 e4 c4 a3 e3 | d3 a3 d4 f4 a3 f4 d4 a3 | a2 e3 a3 c4 e4 c4 a3 e3 | > [e3 g#3 b3 d4]!:3 r:1",
        0,
        level=0.44,
    )

    # 4-11: a lute
    feet("guitar", 4, 12, 0.44)
    off("guitar", 4, 12, 0.38)
    hold("cellos", 8, parts["b"][0])
    s.beat("frame_drum", "o.......", 8, 4, level=0.14)

    # 12-19: candles
    feet("harpsichord", 12, 20, 0.42)
    off("harpsichord", 12, 20, 0.36)
    feet("basses_pizz", 12, 20, 0.36)
    strings(12, "cc", ("violas",))
    p("oboe", "r:4 | r:4 | r:4 | r:3 p (e5:.5 > c5:.4) r:.1", 12, level=0.22)
    s.beat("frame_drum", "o..oo...", 12, 8, level=0.14)

    # 20-27: the feet
    feet("cellos_pizz", 20, 28, 0.44)
    off("violas_pizz", 20, 28, 0.38)
    off("harpsichord", 20, 28, 0.3)
    feet("basses_pizz", 20, 28, 0.38)
    hold("bassoon", 20, parts["a"][0], level=0.3)
    hold("bassoon", 24, parts["b"][0], level=0.3)
    s.beat("frame_drum", "o..oo.o.", 20, 8, level=0.16)
    s.beat("triangle", "....o...", 24, 4, level=0.1)

    # 28-35: nobody is careful any more
    feet("harpsichord", 28, 35, 0.44, "mp")
    off("harpsichord", 28, 35, 0.38, "mp")
    feet("basses_pizz", 28, 35, 0.44, "mp")
    off("violas_pizz", 28, 35, 0.34)
    strings(28, "cc", ("violins", "violas", "cellos"), "pp", "mp")
    hold("bassoon", 28, "g2 | a2 | e3 | a2 | g2 | a2 | e3 | a2", level=0.32)
    p("harpsichord", "mp [a2 e3 a3 c4]!:3 r:1", 35, level=0.42)
    s.beat("frame_drum", "x..oo.o.", 28, 7, level=0.18)
    s.beat("triangle", "....o...", 28, 7, level=0.11)

    # 36-39: the candles are blown out
    p(
        "guitar",
        "p d3:.5 a3 d4 f4 a3 f4 d4 a3 | a2 e3 a3 c4 e4 c4 a3 e3 | > [e3 g#3 b3 d4]!:3 r:1 | pp [a2 e3 a3 c4]!:3.6 r:.4",
        36,
        level=0.42,
    )
    p("oboe", "r:4 | r:1 p (e5:.5 c5 > a4:1.4) r:.6 | r:4 | r:4", 36, level=0.2)
    hold("cellos", 36, "d3 | c3 | b2 | a2")

    s.trim |= {"guitar": -10, "harpsichord": -8, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1), (12, 0.98), (19, 0.98), (20, 0.98), (27, 0.95), (28, 0.8), (35, 0.8), (36, 1), (39, 1)])  # fmt: skip
