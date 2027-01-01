"""The Boar’s Head Carol: doors open, torches, trumpets, and in comes the dish carried by four people, with an apple in its mouth and rosemary all round. Behind it the cooks; behind them, everybody who is hungry.

Who plays, and why. Trumpet and horns: the fanfare at the door. Timpani: the floor of the great hall. Guitar: the lute player, who is never listened to. Bassoon: the boar. Trombones: the old men at the high table.
Harpsichord: the silver. Violins, violas, cellos and piano: everybody, on their feet. Triangle: a knife on a glass."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -19.5
ROUND = (41, 4)
WHY = "It is a carol with verses, and the hall is long. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("c3 | g2 c3 | f2 d3 | g2 c3", "g3 | b3 c4 | a3 | b3 c4", "e4 | d4 e4 | c4 d4 | d4 e4"),
        "b": ("c3 g2 | a2 e3 | f2 d3 | g2 c3", "e4 d4 | c4 b3 | a3 | b3 c4", "g4 | e4 | c4 d4 | d4 e4"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the doors
    p("trumpet", "p g4:1. g4:.5. g4. c5:1.6 r:.4 | r:4 | p c5:1. g4:.5. c5. e5:1.6 r:.4 | r:4", 0, level=0.2)
    p("horn", "p [e3 c4]:3 r:1 | [f3 c4]:3 r:1 | [e3 c4]:3 r:1 | > [f3 b3]:3 r:1", 0, level=0.34)
    p("timpani", "r:4 | r:2 p c3:.5 c3 c3:1 | r:4 | r:2 p g2:.5 g2 g2:1", 0, level=0.22)

    # 4-15: the lute player
    feet("guitar", 4, 16, 0.44)
    off("guitar", 4, 16, 0.38)
    hold("bassoon", 8, "c3 | g2 c3 | f2 d3 | g2 c3", level=0.34)
    hold("bassoon", 12, "c3 g2 | a2 e3 | f2 d3 | g2 c3", level=0.34)
    feet("basses_pizz", 12, 16, 0.36)

    # 16-27: the high table
    feet("harpsichord", 16, 28, 0.42)
    off("harpsichord", 16, 28, 0.34)
    feet("basses_pizz", 16, 28, 0.38)
    for a, top in (
        (16, "g3 | b3 c4 | a3 | b3 c4"),
        (20, "g3 | b3 c4 | a3 | b3 c4"),
        (24, "c4 b3 | c4 b3 | a3 | b3 c4"),
    ):
        hold("trombone", a, top, level=0.34)
    strings(16, "aab", ("cellos",))
    s.beat("triangle", "....o...", 16, 11, level=0.11)

    # 28-40: on their feet
    feet("piano", 28, 39, 0.48, "mp")
    off("piano", 28, 39, 0.38, "mp")
    off("guitar", 28, 39, 0.34, "mp")
    feet("basses_pizz", 28, 39, 0.46, "mp")
    strings(28, "aab", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 32, "g3 | b3 c4 | a3 | b3 c4 | c4 b3 | c4 b3 | a3 | b3 c4", "pp", "p")
    p("timpani", "p c3:1 r g2 r | r:4 | r:4 | g2:1 r c3 r", 36, level=0.24)
    p("trumpet", "r:2 p g4:.5. g4. c5:.7. r:.3", 35, level=0.18)
    p("piano", "mp [g2 d3 g3 b3]!:2 [c3 g3 c4 e4]!:2 | r:4", 39, level=0.46)
    s.beat("tambourine", "..o...o.", 28, 11, level=0.12)

    # 41-44: sit down, please
    p(
        "guitar",
        "p [f2 c3 f3 a3]!:4 | [c3 g3 c4 e4]!:4 | > [g2 d3 f3 b3]!:2 r | pp [c3 g3 c4 e4]!:3.6 r:.4",
        41,
        level=0.42,
    )
    p("bassoon", "r:4 | r:4 | r:2 p > g2:1.4 r:.6 | pp c3:3 r:1", 41, level=0.32)
    s.beat("triangle", "o.......", 44, 1, level=0.11)

    s.trim |= {"guitar": -11, "harpsichord": -8, "trumpet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon": -5, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 0.95), (4, 1.1), (15, 1.05), (16, 0.95), (27, 0.92), (28, 0.62), (40, 0.62), (41, 1.05), (44, 1.05)])  # fmt: skip
