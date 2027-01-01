"""Jig from the Water Music: the king goes up the Thames in a barge, and in another one beside it go fifty musicians, who have to play it all three times because he likes it. It is danced sitting down, so as not to capsize.

Who plays, and why. Harpsichord, cellos and short bassoon: the bass that Handel wrote under everything he wrote. Oboe: the ladies’ boat. Horns: those who played on the water for the first time in England. Plucked strings: the oars.
Violins, violas and double basses: the river, full of boats. Trumpet and timpani: the king. Tambourine: the sun on the water."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a dance, and on the first night the king had the whole work played three times. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "b2", "[g3 b3 d4]"),
    "C": ("c3", "e3", "[g3 c4 e4]"),
    "D": ("d3", "f#3", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "c3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 d3 | g2 d3 | g2 c3 | d3", "b3 a3 | b3 a3 | b3 g3 | a3", "d4 c4 | d4 c4 | d4 e4 | f#4"),
        "b": ("c3 d3 | g2 | c3 g2 | d3", "g3 a3 | b3 | g3 b3 | a3", "e4 c4 | d4 | e4 d4 | d4"),
        "c": ("a2 | a2 | a2 d3 | g2 d3", "c4 | c4 | c4 | b3 a3", "e4 | e4 | e4 f#4 | g4 d4"),
        "d": ("g2 c3 | a2 d3 | g2 d3 | g2", "b3 g3 | a3 | b3 a3 | g3", "d4 e4 | e4 f#4 | d4 c4 | b3"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    def bass(a, b, level, dyn="p"):
        """Long and short, as in a jig of his time"""

        def bar(h):
            x, y = V[h[0]], V[h[3]]
            return f"{x[0]}:1. {x[1]}:.5. {y[0]}:1. {y[1]}:.5."

        for inst, more in (("harpsichord", 0.42), ("cellos_short", level), ("bassoon_short", level * 0.8)):
            p(inst, f"{dyn} " + bars(bar(h) for h in song[a:b]), a, level=more)

    # 0-3: the barge is pushed off
    p(
        "horn",
        "p [g3 b3]:1. [g3 b3]:.5. [b3 d4]:1. [b3 d4]:.5. | [c4 e4]:1. [c4 e4]:.5. [c4 e4]:1.1 r:.4 | [b3 d4]:1. [b3 d4]:.5. [g3 b3]:1. [g3 b3]:.5. | > [a3 d4]:1.5 r",
        0,
        level=0.34,
    )
    p("harpsichord", "r:3 | r:3 | r:3 | p > [d3 a3 c4 f#4]!:1.5 r", 0, level=0.4)

    # 4-19: the musicians’ boat
    bass(4, 20, 0.36)
    off("harpsichord", 4, 20, 0.34)
    strings(12, "ab", ("violas",))

    # 20-35: the oars
    feet("cellos_pizz", 20, 36, 0.42)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.36)
    strings(28, "ab", ("violins",))
    p("oboe", "r:3 | r:3 | r:3 | r:1.5 p (f#4:.5 a4 > f#4:.4) r:.1", 20, level=0.24)
    s.beat("tambourine", "..o..o", 20, 15, level=0.11)

    # 36-51: the river, full of boats
    bass(36, 52, 0.34)
    off("harpsichord", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, "cdcd", ("violas", "violins"))
    hold("horn", 44, "a3 | a3 | a3 | b3 a3 | b3 c4 | c4 | b3 a3 | b3", level=0.32)

    # 52-67: the king wants it again
    bass(52, 67, 0.38, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("piano", 52, 67, 0.46, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, "cdcd", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 52, "a3 | a3 | a3 | b3 a3 | b3 c4 | c4 | b3 a3 | b3", "pp", "p")
    hold("horn", 60, "a3 | a3 | a3 | b3 a3 | b3 c4 | c4 | b3 a3 | b3", "pp", "p")
    p("trumpet", "r:1.5 p g4:.5. b4. g4. | d5:.7. r:2.3", 63, level=0.18)
    p("timpani", "p g2:1 r:.5 g2:1 r:.5 | r:3 | g2:1 r:.5 d2:1 r:.5 | g2:1 r:2", 64, level=0.26)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.46)
    s.beat("tambourine", "..o..o", 52, 15, level=0.13)

    # 68-71: round the bend of the river
    p(
        "horn",
        "p [c4 e4]:1. [c4 e4]:.5. [c4 e4]:1.1 r:.4 | [b3 d4]:1. [b3 d4]:.5. [g3 b3]:1.1 r:.4 | > [a3 d4]:1.5 r | pp [g3 b3]:2.5 r:.5",
        68,
        level=0.3,
    )
    p(
        "harpsichord",
        "p [c3 g3 c4 e4]!:3 | [g2 d3 g3 b3]!:3 | > [d3 a3 c4 f#4]!:1.5 r | pp [g2 d3 g3 b3]!:2.6 r:.4",
        68,
        level=0.38,
    )

    s.trim |= {"harpsichord": -8, "cellos_short": -3, "bassoon_short": -8, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trumpet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (19, 0.98), (20, 0.98), (35, 0.95), (36, 0.9), (51, 0.84), (52, 0.62), (67, 0.62), (68, 1), (71, 1)])  # fmt: skip
