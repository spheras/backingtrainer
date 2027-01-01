"""We wish you a merry Christmas: they begin with good manners and the best wishes, and in the next verse they say that they are not going until they get some pudding. It is the most cheerful threat that is sung, and each time there are more of them at the door.

Who plays, and why. Piano of the house: two or three who sing well. Plucked strings: those who stamp their feet because of the cold. Tuba: the one who insists with the pudding. Clarinet: the smell that comes from the kitchen.
Violins, violas and cellos: the door opens. Horns: the whole street, asking. Snare drum and triangle: fists and bell. Glockenspiel: the sixpence that is hidden in the pudding."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (52, 4)
WHY = "They will not go until they get some, and they say so. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "B7": ("b2", "f#3", "[f#3 a3 d#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | c3 | a2 | d3 | b2 | e3 | c3:1 d3:2 | g2",
            "b3 | g3 | a3 | a3 | a3 | g3 | g3:1 a3:2 | g3",
            "d4 | e4 | c#4 | d4 | d#4 | b3 | c4 | b3",
        ),
        "b": (
            "g2 | d3 | e3:2 a2:1 | d3 | g2 | d3 | c3:1 d3:2 | g2",
            "b3 | a3 | g3 | f#3 | b3 | a3 | g3:1 a3:2 | g3",
            "d4 | d4 | b3:2 c#4:1 | d4 | d4 | c4 | c4 | b3",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: somebody is at the door
    feet("piano_upright", 0, 3, 0.48, "mp")
    off("piano_upright", 0, 3, 0.42, "mp")
    p("piano_upright", "mp > [d3 a3 c4 f#4]!:1.5 r", 3, level=0.46)
    s.beat("triangle", "o.....", 0, 3, level=0.12)

    # 4-11: two or three who sing well
    feet("piano_upright", 4, 12, 0.46)
    off("piano_upright", 4, 12, 0.4)

    # 12-19: cold feet
    feet("cellos_pizz", 12, 20, 0.44)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.36)
    off("piano_upright", 12, 20, 0.28)
    p("clarinet", "r:3 | r:1 p (b4:.5 d5 > b4:.8) r:.2", 18, level=0.24)

    # 20-35: the pudding
    feet("tuba", 20, 36, 0.36)
    off("violas_pizz", 20, 36, 0.38)
    off("piano_upright", 20, 36, 0.32)
    strings(20, "ab", ("violas",))
    strings(28, "b", ("violins",))
    p("clarinet", "r:3 | r:1 p (b4:.5 d5 > b4:.8) r:.2", 26, level=0.24)
    s.beat("snare_tap", "o.o.oo", 20, 16, level=0.09)
    s.beat("triangle", "o.....", 28, 8, level=0.1)

    # 36-51: the whole street at the door
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.48, "mp")
    strings(36, "ab", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 36, parts["a"][1], "pp", "p")
    hold("horn", 44, parts["b"][1], "pp", "p")
    p(
        "glockenspiel",
        "p g5:.5 r b5 r d6 r | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:1 d6:.5 b5 g5 r",
        44,
        level=0.13,
    )
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("snare_tap", "x.o.oo", 36, 15, level=0.12)
    s.beat("triangle", "o.....", 36, 15, level=0.11)

    # 52-55: with their mouths full
    p("tuba", "p c3:1. r:2 | g2:1. r:2 | > d2:1. r:2 | pp g2:1. r:2", 52, level=0.36)
    p(
        "piano_upright",
        "p r:1 [g3 c4 e4]:.5. r [g3 c4 e4]. r | r:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r | r:1 > [f#3 a3 c4]:.5. r [f#3 a3 c4]. r | pp r:1 [g3 b3 d4]:1.6 r:.4",
        52,
        level=0.38,
    )
    p("clarinet", "r:3 | r:1 p (b4:.5 d5 > b4:.8) r:.2 | r:3 | r:3", 52, level=0.24)

    s.trim |= {"piano_upright": -5, "clarinet": -5, "glockenspiel": -8, "tuba": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1), (11, 1), (12, 0.95), (19, 0.95), (20, 0.98), (35, 0.94), (36, 0.62), (51, 0.62), (52, 1.05), (55, 1.05)])  # fmt: skip
