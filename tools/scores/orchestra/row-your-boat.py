"""Row, Row, Row Your Boat: one rows, and gently, and down the stream, so that in fact one would get there without rowing. Philosophers have needed thick books to say the last line of it. It is a round: whoever gets in two bars later does not catch the other one up, and there is no need to.

Who plays, and why. Guitar: the one who sits behind and does not row. Bassoon: the second boat, that comes two bars later with the same tune. Plucked strings: the oars. Harp: the water.
Violas, violins and cellos: the trees on the bank. Horn: a cow. Piano and double basses: the whole river, on a Sunday. Triangle: the sun, on the water."""

from bt.band import legato
from bt.patterns import patterns

HALL = 1.8
LOUDNESS = -19.5
ROUND = (36, 4)
WHY = "It is a round, and that is its name. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "c3 | e3 | c3 | e3 | c3 | c3 | g2 | c3",
        "violas": "g3 | g3 | g3 | g3 | g3 | g3 | f3 | g3",
        "violins": "c4 | c4 | c4 | c4 | c4 | c4 | b3 | c4",
    }

    # 0-3: he does not row
    wave("guitar", 0, 3, 0.46)
    p("guitar", "p > [g2 d3 f3 b3]!:2.5 r:.5", 3, level=0.44)

    # 4-11: gently
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)

    # 12-19: the oars
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    hold("violins", 12, lines["violins"])
    s.beat("triangle", "..o..o", 16, 4, level=0.08)

    # 20-27: the second boat. Under a round there is one chord only, and the water goes on
    p("harp", "p " + bars(["c3:.5 g3 c4 e4 c4 g3"] * 8), 20, level=0.4)
    p("basses_pizz", "p " + bars(["c2:1. r:.5 g2:1. r:.5"] * 8), 20, level=0.36)
    p(
        "bassoon",
        legato(
            "p (c3:1.5 c3) | (c3:1 d3:.5 e3:1.5) | (e3:1 d3:.5 e3:1 f3:.5) | g3:2.7 r:.3 | c4:.5. c4. c4. g3. g3. g3. | e3. e3. e3. c3. c3. c3."
        ),
        22,
        level=0.4,
    )

    # 28-35: a Sunday
    feet("piano", 28, 35, 0.48, "mp")
    off("piano", 28, 35, 0.4, "mp")
    feet("basses_pizz", 28, 35, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 28, lines[inst], "pp", "mp")
    hold("horn", 28, lines["violas"], "pp", "p")
    p("piano", "mp [c3 g3 c4 e4]!:2.5 r:.5", 35, level=0.46)
    s.beat("triangle", "..o..o", 28, 7, level=0.1)

    # 36-39: life is but a dream
    p(
        "guitar",
        "p f2:.5 c3 f3 a3 f3 c3 | c3 g3 c4 e4 c4 g3 | > [g2 d3 f3 b3]!:2.5 r:.5 | pp [c3 g3 c4 e4]!:2.6 r:.4",
        36,
        level=0.42,
    )

    s.trim |= {"guitar": -10, "harp": -4, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.05), (11, 1.05), (12, 0.95), (19, 0.95), (20, 0.98), (27, 0.96), (28, 0.62), (35, 0.62), (36, 1.05), (39, 1.05)])  # fmt: skip
