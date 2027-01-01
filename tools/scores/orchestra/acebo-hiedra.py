"""The Holly and the Ivy: two plants that are still green when nothing else is, and have been arguing for centuries about which is better. The holly has thorns, and the berries; the ivy holds on and climbs.

Who plays, and why. Harp: the ivy, which climbs. Plucked strings: the holly, which pricks. Clarinet: a robin that eats the berries without taking sides. Horns: the deer of the chorus.
Violins, violas and cellos: the wood. Piano: the church porch, hung with both. Glockenspiel: the berries."""

from bt.band import legato
from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -20
ROUND = (38, 4)
WHY = "It is a carol of several verses with a refrain, and the two go on arguing. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "Fm": ("f2", "c3", "[ab3 c4 f4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = (
        ("c3 | e3 | g2 | c3", "g3 | c4 | d4 | c4", "e4 | g4 | f4 | e4"),
        ("c3 | e3 | d3 | g2", "e4 | e4 | c4 | d4", "g4 | g4 | f#4 | f4"),
        ("g2 | c3 | e3 | f3", "d4 | e4 | bb3 | c4", "f4 | g4 | g4 | a4"),
        ("f3 | g2 | g2 | c3", "c4 | e4 | d4 | c4", "ab4 | g4 | f4 | e4"),
        ("c3", "c4", "e4"),
    )

    def strings(a, which, who, soft="ppp", loud="pp"):
        for k in which:
            for inst in who:
                hold(inst, a + 4 * k, parts[k][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the ivy climbs
    p(
        "harp",
        "p c3:.5 g3 c4 e4 c4 g3 | f2 c3 f3 a3 c4 a3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5",
        0,
        level=0.46,
    )
    p("glockenspiel", "r:3 | r:3 | r:1 p g5:.5 c6 e6:1 | r:3", 0, level=0.12)

    # 4-20: the holly pricks
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    off("harp", 12, 20, 0.34)
    p("horn", legato("ppp < f4:3 | pp e4 | > c4:3~ | c4:2.6") + " r:.4", 12, level=0.3)
    p("harp", "p [c3 g3 c4 e4]!:3", 20, level=0.4)
    p("clarinet", "r:1 p (e5:.5 c5 > g4:.8) r:.2", 20, level=0.22)

    # 21-37: the porch, hung with both
    wave("harp", 21, 29, 0.36)
    feet("piano", 21, 36, 0.48, "mp")
    off("piano", 21, 36, 0.36, "mp")
    feet("basses_pizz", 21, 36, 0.44, "mp")
    strings(21, (0, 1, 2, 3, 4), ("violas", "cellos"), "pp", "p")
    strings(21, (1, 2, 3, 4), ("violins",), "pp", "mp")
    hold("horn", 29, "d4 | c4 | bb3 | c4 | c4 | c4 | b3 | c4 | c4", "ppp", "p")
    p("glockenspiel", "r:3 | r:1 p g5:.5 c6 e6:1", 24, level=0.1)
    p("piano", "mp [c3 g3 c4 e4]!:3 | r:3", 36, level=0.46)
    s.beat("triangle", "..o...", 29, 7, level=0.11)

    # 38-41: neither has won
    p(
        "harp",
        "p f2:.5 c3 f3 a3 c4 a3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5 | pp [c3 g3 c4 e4]!:3",
        38,
        level=0.44,
    )
    p("violas_pizz", "r:3 | r:3 | r:1 p [f3 b3]:.5. r [f3 b3]. r | pp [e3 c4]. r:2.5", 38, level=0.36)
    p("clarinet", "r:3 | r:1 p (g4:.5 c5 > e5:.8) r:.2 | r:3 | r:3", 38, level=0.22)

    s.trim |= {"harp": -4, "glockenspiel": -8, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -4, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.15), (11, 1.1), (12, 0.95), (20, 0.95), (21, 0.72), (28, 0.68), (29, 0.64), (37, 0.64), (38, 1.05), (41, 1.05)])  # fmt: skip
