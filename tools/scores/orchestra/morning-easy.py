"""Morning Mood, easy version: everybody thinks of a fiord, and it is a desert: Peer has been robbed, he is alone, he has slept up in a tree, and the sun does not care in the least. It comes up as if it were for him. Each time it has gone up a little the harmony changes, and with it the light.

Who plays, and why. Harp: the warm air. Cellos: the sand, still cold. Oboe: in the work itself it answers the flute, and here it has the last notes of each group. Violas and violins: the light, as it comes down the trunk. Bassoon: Peer, who stretches.
Horns: the sun, when all of it is out. Double basses: the day."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -20
ROUND = (52, 4)
WHY = "The sun comes up every day. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "E": ("e3", "b2", "[g#3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "c3 | c3 | c3 a2 | c3 | c3 | c3 | c3 a2 | e3 | e3 | e3 | e3 | e3 | e3 | e3 | e3 a2 | g2 | g2 | g2 | b2 | g2 | c3 | c3 | c3 a2 | c3",
        "violas": "g3 | g3 | g3 a3 | g3 | g3 | g3 | g3 a3 | g#3 | g#3 | g#3 | g#3 | g#3 | g#3 | g#3 | g#3 a3 | b3 | b3 | b3 | b3 | f3 | g3 | g3 | g3 a3 | g3",
        "violins": "c4 | c4 | c4 | c4 | c4 | c4 | c4 | b3 | b3 | b3 | b3 | b3 | b3 | b3 | b3 c4 | d4 | d4 | d4 | d4 | d4 | c4 | c4 | c4 | c4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-3: nobody is awake
    wave("harp", 0, 3, 0.42)
    p("harp", "p > [g2 d3 f3 b3]!:2.5 r:.5", 3, level=0.42)
    hold("cellos", 0, "c3 | c3 | c3 | b2")

    # 4-11: the warm air
    wave("harp", 4, 12, 0.42)
    hold("cellos", 4, part("cellos", 0, 8))

    # 12-19: down the trunk
    wave("harp", 12, 20, 0.38)
    hold("cellos", 12, part("cellos", 8, 16))
    hold("violas", 12, part("violas", 8, 16))
    feet("basses_pizz", 12, 20, 0.34)
    p("oboe", "r:1.5 p (d5:.5 b4 > g4:.4) r:.1", 19, level=0.2)

    # 20-27: Peer stretches
    wave("harp", 20, 28, 0.36)
    for inst in ("cellos", "violas", "violins"):
        hold(inst, 20, part(inst, 16, 24))
    hold("bassoon", 20, part("cellos", 16, 24), level=0.28)
    feet("basses_pizz", 20, 28, 0.36)
    p("oboe", "r:1.5 p (g4:.5 e4 > c4:.4) r:.1", 27, level=0.2)

    # 28-35: it does not care in the least
    feet("cellos_pizz", 28, 36, 0.42)
    off("harp", 28, 36, 0.38)
    feet("basses_pizz", 28, 36, 0.34)
    hold("violins", 28, part("violins", 0, 8))

    # 36-51: all of it is out
    wave("harp", 36, 51, 0.32)
    feet("piano", 36, 51, 0.42, "mp")
    off("piano", 36, 51, 0.32, "mp")
    feet("basses_pizz", 36, 51, 0.42, "mp")
    for inst in ("cellos", "violas", "violins"):
        hold(inst, 36, part(inst, 8, 24), "pp", "mp")
    hold("horn", 44, part("violas", 16, 24), "pp", "p")
    p("piano", "mp [c3 g3 c4 e4]!:2.5 r:.5", 51, level=0.44)

    # 52-55: and it is only six in the morning
    p(
        "harp",
        "p f2:.5 c3 f3 a3 f3 c3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5 | pp [c3 g3 c4 e4]!:2.6 r:.4",
        52,
        level=0.42,
    )
    p("oboe", "r:3 | p (g4:.5 e4 > c4:1) r | r:3 | r:3", 52, level=0.2)
    hold("cellos", 52, "f2 | e3 | d3 | c3")

    s.trim |= {"harp": -4, "oboe": -7, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.2), (11, 1.15), (12, 0.94), (19, 0.92), (20, 0.84), (27, 0.84), (28, 0.96), (35, 0.94), (36, 0.68), (51, 0.68), (52, 1.05), (55, 1.05)])  # fmt: skip
