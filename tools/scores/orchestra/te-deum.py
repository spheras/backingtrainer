"""Prelude to the Te Deum: it was written for a victory, with the gunpowder still in the air, and it is thought that it was played in church with the soldiers’ own trumpets and drums. Three hundred years later it was heard in half of Europe before a song contest, and nobody had to be told who was coming in.

Who plays, and why. Timpani: they were taken from the enemy, and he let them open. Trumpets: the soldiers; they answer at the ends of the phrases, because the tune is for the flute. Harpsichord, short cellos and short bassoon: the bass of the musicians of the king.
Oboe: the chapel. Violins, violas and cellos: the nave, with all the candles lit. Horns, piano and double basses: the gates wide open. Cymbal: once, when they come in."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -19
ROUND = (34, 2)
WHY = "It is a rondeau: in the work itself this refrain comes back again and again. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | b2 | c3 g2 | d3 | g2 | b2 | c3:1 g2:1 d3:2 | g2",
        "violas": "b3 | b3 | g3 b3 | a3 | b3 | b3 | g3:1 b3:1 a3:2 | b3",
        "violins": "d4 | d4 | e4 d4 | f#4 | d4 | d4 | e4:1 d4:1 f#4:2 | d4",
    }

    def bass(a, b, level, dyn="p"):
        """Four steps in each bar, as the basses of his time walked"""

        def bar(h):
            x, y = V[h[0]], V[h[2]]
            return f"{x[0]}:1. {x[1]}. {y[0]}. {y[1]}."

        for inst, more in (("harpsichord", 0.42), ("cellos_short", level), ("bassoon_short", level * 0.8)):
            p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=more)

    # 0-1: the drums of the other side
    p("timpani", "mp g2:1 g2:.5 g2 g2:1 d2 | g2:1 d2:.5 d2 > g2:1 r", 0, level=0.34)

    # 2-9: the musicians of the king
    bass(2, 10, 0.36)
    off("harpsichord", 2, 10, 0.34)
    p("trumpet", "r:4 | r:4 | r:4 | r:3 p d5:.4. r:.6", 2, level=0.16)

    # 10-17: the chapel
    bass(10, 18, 0.34)
    off("harpsichord", 10, 18, 0.34)
    hold("oboe", 10, lines["violins"], level=0.24)
    hold("violas", 10, lines["violas"])
    feet("basses_pizz", 10, 18, 0.36)

    # 18-25: the candles
    bass(18, 26, 0.34)
    off("harpsichord", 18, 26, 0.32)
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, lines[inst])
    feet("basses_pizz", 18, 26, 0.38)
    p(
        "timpani",
        "p g2:1 r:3 | g2:1 r:3 | r:4 | d2:1 r d2 r | g2:1 r:3 | g2:1 r:3 | r:2 d2:1 d2 | g2:1 d2 g2 r",
        18,
        level=0.28,
    )

    # 26-33: the gates
    feet("piano", 26, 33, 0.48, "mp")
    off("piano", 26, 33, 0.4, "mp")
    off("harpsichord", 26, 33, 0.3)
    feet("basses_pizz", 26, 33, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 26, lines[inst], "pp", "mf")
    hold("horn", 26, lines["violas"], "pp", "mp")
    p(
        "trumpet",
        "p g4:1. g4:.5. g4. g4:1. r | g4:2 r | r:4 | r:2 d4:.5. d4. f#4:1. | g4:1. g4:.5. g4. g4:1. r | g4:2 r | r:2 d4:1.6 r:.4 | g4:1. d4:.5. d4. g4:1. r",
        26,
        level=0.2,
    )
    p(
        "timpani",
        "mp g2:1 g2:.5 g2 g2:1 r | g2:1 r:3 | r:2 g2:1 r | d2:1 d2:.5 d2 d2:1 r | g2:1 g2:.5 g2 g2:1 r | g2:1 r:3 | r:2 d2:1 d2 | g2:1 d2:.5 d2 g2:1 r",
        26,
        level=0.32,
    )
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 33, level=0.46)
    s.beat("crash", "x.......", 26, 1, level=0.11)

    # 34-37: the square, when everybody is inside
    p("timpani", "p g2:1 g2:.5 g2 g2:1 d2 | g2:1 r d2 r | > d2:1 r:3 | pp g2:1 r:3", 34, level=0.24)
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:4 | [g2 d3 g3 b3]!:4 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 b3]!:3.5 r:.5",
        34,
        level=0.38,
    )
    hold("cellos", 34, "c3 | b2 | a2 | g2")

    s.trim |= {"harpsichord": -8, "cellos_short": -3, "bassoon_short": -8, "trumpet": -5, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (2, 1), (9, 1), (10, 0.95), (17, 0.95), (18, 0.84), (25, 0.82), (26, 0.58), (33, 0.58), (34, 1), (37, 1)])  # fmt: skip
