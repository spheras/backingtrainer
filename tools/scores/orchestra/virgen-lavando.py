"""Mary is washing: she washes, she hangs the clothes on the rosemary, and the river goes by laughing. Nothing else happens, and it is enough. The birds only speak when she is silent.

Who plays, and why. Guitar: the one who sings, in a yard. Harp: the river. Oboe and clarinet: the birds, in the long notes of the tune. Cellos and violas: the shade. Violins: the clothes, when the wind gets into them.
Horn: the afternoon. Double basses, plucked: the stone on which she washes."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -21
ROUND = (34, 4)
WHY = "It is a carol of several verses, and there are still clothes. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("e3 | e3:1 b2:2 | b2 | e3", "g3 | g3:1 f#3:2 | a3 | g3", "b3 | b3:1 d#4:2 | d#4 | b3"),
        "b": (
            "g2 | g2:1 d3:2 | a2:2 d3:1 | d3:1 e3:2",
            "b3 | b3:1 a3:2 | a3 | a3:1 g3:2",
            "d4 | d4 | c4 | d4:1 b3:2",
        ),
        "c": ("e3 | e3 | d3 | e3:2 b2:1", "g3 | g3 | a3 | g3:2 f#3:1", "e4 | e4 | d4 | b3:2 d#4:1"),
        "d": ("e3 | e3 | e3", "g3 | g3 | g3", "b3 | b3 | b3"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the river
    p(
        "harp",
        "p e3:.5 g3 b3 e4 b3 g3 | a2 e3 a3 c4 a3 e3 | e3 g3 b3 e4 b3 g3 | > [b2 f#3 a3 d#4]!:2.5 r:.5",
        0,
        level=0.44,
    )

    # 4-18: in a yard
    wave("guitar", 4, 17, 0.42)
    p("guitar", "p e3:.5 g3 b3 e4 b3 g3 | > [e3 g3 b3 e4]!:2.5 r:.5", 17, level=0.4)
    strings(8, "bcd", ("cellos",))
    p("oboe", "r:1 p (b4:.25 c5 b4 a4 > g4:.8) r:.2", 17, level=0.24)

    # 19-33: the wind gets into the clothes
    wave("harp", 19, 32, 0.42)
    off("guitar", 23, 31, 0.32)
    strings(19, "abcd", ("violins", "violas", "cellos"), "ppp", "p")
    hold("horn", 27, "b3 | b3 | a3 | b3:2 a3:1", level=0.32)
    feet("basses_pizz", 19, 31, 0.34)
    p("harp", "p e3:.5 g3 b3 e4 b3 g3 | > [e3 g3 b3 e4]!:2.5 r:.5", 32, level=0.4)
    p("clarinet", "r:1 p (b4:.25 c5 b4 a4 > g4:.8) r:.2", 32, level=0.22)

    # 34-37: it goes on laughing
    p(
        "harp",
        "p a2:.5 e3 a3 c4 a3 e3 | e3 g3 b3 e4 b3 g3 | > [b2 f#3 a3 d#4]!:2.5 r:.5 | pp [e3 g3 b3 e4]!:3",
        34,
        level=0.42,
    )
    p("oboe", "r:3 | r:1 p (e5:.25 f#5 e5 d5 > b4:.8) r:.2 | r:3 | r:3", 34, level=0.22)
    hold("cellos", 34, "c3 | b2 | b2 | e3")

    s.trim |= {"guitar": -10, "harp": -4, "oboe": -7, "clarinet": -5, "violins": -3, "violas": 0, "cellos": 2, "horn": -4, "basses_pizz": -4}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (18, 0.95), (19, 0.78), (33, 0.76), (34, 1), (37, 1)])  # fmt: skip
