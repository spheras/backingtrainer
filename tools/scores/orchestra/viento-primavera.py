"""The wind of spring: when the ice breaks in the mountains, the rivers come out of their beds; and every bird looks for another. In the song somebody asks whom to choose, and nobody tells them.

Who plays, and why. Harp: the water, which begins as a thread. Solo cello line and violas: the fields, still wet. Clarinet: the bird that asks. Oboe: the one that could answer. Violins: the wind.
Double basses and horn: the river, by then very wide. Bells, one stroke: a village on the other bank."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -21
ROUND = (26, 2)
WHY = "It is a song of several verses, and the question is asked again in each. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Dm": ("d3", "a2", "[a3 d4 f4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def low_note(k):
        return low(V[k][0])

    def stream(a, b, level, dyn="p"):
        """The chord in quavers, four for each half of the bar"""

        def four(k):
            x = V[k][2][1:-1].split()
            return f"{V[k][0]}:.5 {x[0]} {x[1]} {x[2]}"

        p("harp", f"{dyn} " + bars(f"{four(h[0])} {four(h[2])}" for h in song[a:b]), a, level=level)

    deep = "c3 | g2 c3 | c3 g2 | c3 | c3 | g2 a2 | d3 e3 | a2"
    mid = "c4 | b3 c4 | c4 b3 | c4 | c4 | b3 a3 | a3 g#3 | a3"
    top = "e4 | d4 e4 | e4 d4 | e4 | e4 | d4 c4 | d4 | c4"

    # 0-1: a thread of water
    p("harp", "p a2:.5 e3 a3 c4 e4 c4 a3 e3 | > [e3 g#3 b3 d4]!:3 r:1", 0, level=0.46)

    # 2-9: the fields
    stream(2, 10, 0.42)
    hold("cellos", 6, "c3 | g2 a2 | d3 e3 | a2")

    # 10-17: the bird that asks
    stream(10, 18, 0.42)
    hold("cellos", 10, deep)
    hold("violas", 10, mid)
    p(
        "clarinet",
        "r:4 | r:4 | r:4 | r:1 p (e4:.5 g4 > c5:1.4) r:.6 | r:4 | r:4 | r:4 | r:1 p (c5:.5 b4 > a4:1.4) r:.6",
        10,
        level=0.26,
    )
    p("basses_pizz", "p " + bars(f"{low_note(h[0])}:1. r:3" for h in song[10:18]), 10, level=0.36)

    # 18-25: the river
    stream(18, 25, 0.44, "mp")
    hold("violins", 18, top, "pp", "mp")
    hold("violas", 18, mid, "pp", "mp")
    hold("cellos", 18, deep, "pp", "mp")
    hold("horn", 18, "c4 | b3 c4 | c4 b3 | c4 | c4 | b3 a3 | a3 b3 | a3", "ppp", "p")
    feet("basses_pizz", 18, 25, 0.42, "mp")
    p("harp", "p [a2 e3 a3 c4]!:3 r:1", 25, level=0.42)
    p("bells", "p c4:3 r:1", 18, level=0.13)

    # 26-29: the one that could answer
    p(
        "harp",
        "p d3:.5 a3 d4 f4 a3 f4 d4 a3 | a2 e3 a3 c4 e4 c4 a3 e3 | > [e3 g#3 b3 d4]!:3 r:1 | pp [a2 e3 a3 c4 e4]!:3.6 r:.4",
        26,
        level=0.42,
    )
    p("clarinet", "r:4 | r:1 p (c5:.5 b4 > a4:1.4) r:.6 | r:4 | r:4", 26, level=0.24)
    p("oboe", "r:4 | r:4 | r:1 p (g#4:.5 b4 > d5:1.4) r:.6 | r:4", 26, level=0.24)
    hold("cellos", 26, "d3 | c3 | b2 | a2")

    s.trim |= {"harp": -4, "oboe": -7, "clarinet": -5, "bells": -8, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (2, 1.05), (9, 1), (10, 0.88), (17, 0.84), (18, 0.68), (25, 0.68), (26, 1), (29, 1)])  # fmt: skip
