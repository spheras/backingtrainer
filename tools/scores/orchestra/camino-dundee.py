"""The Road to Dundee: it is dark and it is windy, and a girl asks him which is the way. He could point at it. He says that it is difficult to explain, offers his arm, and explains it for eleven miles.

Who plays, and why. Harp: the road, with its moon. Plucked cellos: two pairs of shoes that little by little go together. Clarinet: he, explaining. Violas and cellos: the wind, and the coat they share. Violins: the lights of the town, too soon.
Guitar: a window where somebody is singing. Horns, piano and plucked basses: the ring that she gave him at the door, and that he still has."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -20
ROUND = (68, 4)
WHY = "He has gone back along that road many times. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
}
NEXT = {
    "cellos": {"G": "g2", "C": "c3", "D7": "d3", "Am": "a2", "A7": "a2", "G7": "g2"},
    "violas": {"G": "b3", "C": "g3", "D7": "a3", "Am": "c4", "A7": "g3", "G7": "b3"},
    "violins": {"G": "d4", "C": "e4", "D7": "f#4", "Am": "e4", "A7": "c#4", "G7": "f4"},
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    def strings(a, b, who, soft="ppp", loud="pp"):
        for inst in who:
            line = NEXT["violas" if inst == "horn" else inst]
            hold(inst, a, " | ".join(line[h[0]] for h in song[a:b]), soft, loud)

    # 0-3: the moon
    wave("harp", 0, 3, 0.4)
    p("harp", "> [d3 a3 c4 f#4]!:2 r:1", 3, level=0.4)

    # 4-19: which is the way
    wave("harp", 4, 20, 0.4)
    feet("cellos_pizz", 12, 20, 0.4)
    strings(12, 20, ("violas",))

    # 20-35: he explains it
    feet("cellos_pizz", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    strings(28, 36, ("violas", "violins"))
    p("clarinet", "r:3 | pp < (f#4:1 a4:1 > f#4:.6) r:.4 | r:3 | pp < (e4:2 > a4:.6) r:.4 | r:3 | pp < (b4:2 > g4:.6) r:.4", 19, level=0.24)  # fmt: skip

    # 36-51: the coat
    wave("harp", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, 52, ("violins", "violas", "cellos"))

    # 52-67: the lights of the town
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.36, "mp")
    feet("basses_pizz", 52, 67, 0.46, "mp")
    strings(52, 68, ("violins", "violas", "cellos"), "pp", "mp")
    strings(52, 68, ("horn",), "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 67, level=0.46)

    # 68-71: at the door
    p("harp", "p c3:.5 g3 c4 e4 c4 g3 | g2:.5 d3 g3 b3 g3 d3 | > d3:.5 a3 c4 f#4:1.5 | pp [g2 d3 g3 b3]!:2.7 r:.3", 68, level=0.38)  # fmt: skip
    p("clarinet", "r:3 | pp < (b4:1 d4:1 > g4:.6) r:.4 | r:3 | r:3", 68, level=0.2)

    s.trim |= {"harp": -4, "guitar": -10, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.05), (12, 0.98), (19, 0.96), (20, 1), (27, 0.96), (28, 0.92), (35, 0.9), (36, 0.8), (51, 0.78), (52, 0.64), (67, 0.62), (68, 1.1), (71, 1.1)])  # fmt: skip
