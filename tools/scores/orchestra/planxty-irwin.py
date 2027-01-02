"""Planxty Irwin: a harper who cannot see arrives on horseback at a house where they have been waiting for him for three days. He asks who is there, touches the hand of each one, and pays for the supper with a tune for the colonel, who is ninety and remembers every battle. He has it made before the soup.

Who plays, and why. Folk harp: the one who wrote it. Cellos, plucked and bowed: the horse, and then the house. Violas: the fire. Violins: the granddaughters, who begin to dance. Clarinet: the colonel, who remembers.
Guitar: a guest with an instrument. Horns, piano and plucked basses: the supper."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -20
ROUND = (68, 4)
WHY = "It was made to drink somebody's health, and nobody does that only once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "g2 | c3 | d3 | g2 | d3 | g2 | d3 | d3 | g2 | c3 | d3 | g2 | a2 | e3 | a2:2 d3:1 | g2",
        "violas": "b3 | g3 | a3 | b3 | a3 | b3 | a3 | a3 | b3 | g3 | a3 | b3 | a3 | g3 | c4 | b3",
        "violins": "d4 | e4 | f#4 | d4 | f#4 | d4 | d4 | f#4 | d4 | e4 | f#4 | d4 | e4 | e4 | e4:2 d4:1 | d4",
    }
    b = {
        "cellos": "g2 | g3 | a2 | d3 | g3 | d3 | a2 | d3",
        "violas": "b3 | b3 | c4 | a3 | b3 | a3 | g3 | a3",
        "violins": "d4 | d4 | e4 | f#4 | g4 | f#4 | e4 | f#4",
    }
    c = {
        "cellos": "g2 | c3 | d3 | g2 | d3 | g2 | d3 | g2",
        "violas": "b3 | g3 | a3 | b3 | a3 | b3 | a3 | b3",
        "violins": "d4 | e4 | f#4 | d4 | f#4 | d4 | c4 | b3",
    }

    def strings(a_, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, a_, x[inst], soft, loud)

    # 0-3: on horseback
    wave("folk_harp", 0, 3, 0.42)
    p("folk_harp", "> [d3 a3 c4 f#4]!:2 r:1", 3, level=0.42)

    # 4-19: he asks who is there
    wave("folk_harp", 4, 20, 0.42)
    feet("cellos_pizz", 12, 20, 0.4)
    strings(12, {k: " | ".join(v.split(" | ")[8:]) for k, v in a.items()}, ("violas",))

    # 20-27: the granddaughters
    feet("cellos_pizz", 20, 28, 0.44)
    off("violas_pizz", 20, 28, 0.38)
    strings(20, b, ("violins",))

    # 28-35: the soup
    feet("guitar", 28, 36, 0.42)
    off("guitar", 28, 36, 0.36)
    strings(28, c, ("cellos", "violas"))

    # 36-51: the colonel remembers
    wave("folk_harp", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, a, ("violins", "violas", "cellos"))
    p("clarinet", "r:3 | r:3 | pp < (a4:2 f#4:1 | p > d4:2.4) r:.6 | r:3 | r:3 | pp < (d4:1 f#4 a4 | p > f#4:2.4) r:.6", 36, level=0.26)  # fmt: skip

    # 52-67: the supper
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.36, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, b, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, c, ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 52, b["violas"] + " | " + c["violas"], "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.46)

    # 68-71: and he rides away
    p("folk_harp", "p c3:.5 g3 c4 e4 c4 g3 | g2:.5 d3 g3 b3 g3 d3 | > d3:.5 a3 c4 f#4:1.5 | pp [g2 d3 g3 b3]!:2.7 r:.3", 68, level=0.4)  # fmt: skip
    p("cellos_pizz", "p c3:1. r:2 | g2:1. r:2 | d3:1. r:2 | pp g2:1. r:2", 68, level=0.36)

    s.trim |= {"folk_harp": -4, "guitar": -10, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.05), (12, 0.94), (19, 0.88), (20, 0.95), (35, 0.92), (36, 0.82), (51, 0.8), (52, 0.64), (67, 0.62), (68, 1.1), (71, 1.1)])  # fmt: skip
