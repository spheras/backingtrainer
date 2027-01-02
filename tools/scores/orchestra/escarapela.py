"""The White Cockade: a prince who has never seen Scotland picks a wild rose at the side of the road and pins it on his cap. By the afternoon everybody has one. The war went badly; the fashion, and the reel, are still worn.

Who plays, and why. Plucked violas and cellos: the roses, picked one by one. Guitar: the road. Bassoon, with long notes: the pipes, one field away. Violins: ribbons. Snare drum, with its edge: an army that has not learnt to march.
Trumpet, with its short notes: the prince, on a horse. Horns, piano and plucked basses: everybody with a flower on the cap."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20
ROUND = (69, 4)
WHY = "It is a reel, and whoever stops first loses their partner. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    a = {
        "cellos": "g2 | g2 | g2 | a2 d3 | g2 d3 | g2 e3 | g2 d3 | e3 g2",
        "violas": "b3 | b3 | b3 | c4 a3 | b3 a3 | b3 g3 | b3 a3 | g3 b3",
        "violins": "d4 | d4 | d4 | e4 f#4 | d4 f#4 | d4 e4 | d4 f#4 | e4 d4",
    }
    b = {
        "cellos": "g2 | g2 | g2 | a2 d3 | g2 d3 | g2 e3 | g2 d3 | e3 g2",
        "violas": "b3 | b3 | b3 | g3 a3 | b3 a3 | b3 g3 | b3 a3 | g3 b3",
        "violins": "g4 | g4 | d4 | c#4 c4 | d4 f#4 | d4 e4 | d4 f#4 | e4 d4",
    }

    def strings(at, x, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, x[inst], soft, loud)

    # 0-3: the road
    feet("guitar", 0, 3, 0.44)
    off("guitar", 0, 3, 0.38)
    p("guitar", "> [d3 a3 c4 f#4]!:2.5 r:1.5", 3, level=0.44)

    # 4-19: one by one
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    hold("bassoon", 12, "g3 | g3 | g3 | a3 d3 | g3 d3 | g3 e3 | g3 d3 | e3 g3", level=0.28)

    # 20-35: an army that has not learnt to march
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.4)
    strings(28, b, ("violins", "violas"))
    s.beat("snare_tap", "x..xx.x.", 20, 16, level=0.13)

    # 36-51: ribbons
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.36)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, a, ("violins",))
    strings(44, a, ("violins", "violas", "cellos"))

    # 52-68: everybody with a flower
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.38, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, b, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, b, ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 60, b["violas"], "pp", "p")
    p("trumpet_short", "mp g4:1. r d5:1. r | d5:.5. d5. d5:1. r:2 | r:4 | r:4", 60, level=0.22)
    s.beat("snare_tap", "x.xxx.x.", 52, 15, level=0.16)
    p("piano", "mp [e2 b2 e3 g3]!:1. r [g2 d3 g3 b3]!:2 | r:4", 67, level=0.5)

    # 69-72: the fashion stays
    p("guitar", "p c3:1. [g3 c4 e4]:.5. r g2:1. [g3 c4 e4]:.5. r | g2:1. [g3 b3 d4]:.5. r d3:1. [g3 b3 d4]:.5. r | > d3:1. [f#3 a3 c4]:.5. r a2:1. [f#3 a3 c4]:.5. r | pp [g2 d3 g3 b3]!:3.5 r:.5", 69, level=0.42)  # fmt: skip
    s.beat("snare_tap", "x..xx.x.", 69, 3, level=0.1)

    s.trim |= {"guitar": -10, "bassoon": -5, "trumpet_short": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 1.02), (19, 1), (20, 1), (27, 0.96), (28, 0.9), (35, 0.88), (36, 0.94), (51, 0.82), (52, 0.66), (67, 0.62), (68, 0.48), (69, 1.1), (72, 1.1)])  # fmt: skip
