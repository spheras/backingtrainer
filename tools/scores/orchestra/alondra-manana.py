"""The Lark in the Morning: two fiddlers bet about which of them played better, and asked a third man to judge. He said that neither: a lark did, in the field outside. They went to hear it, and this is what they brought back. Four parts, because the bird did not know how to stop either.

Who plays, and why. Guitar: the two who bet. Plucked strings: the grass, wet. Clarinet: the other bird. Marimba: the gate of the field. Violins, violas and cellos: the sun, that comes up with each part. Frame drum: boots.
Horns, piano and plucked basses: full day."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20
ROUND = (68, 4)
WHY = "Its fourth part leads to the first, as the lark does. The last note, where it comes to rest, and the four bars after it are of this arrangement and for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "Bm": ("b2", "f#3", "[f#3 b3 d4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    top = {"D": "d4", "G": "d4", "Bm": "d4", "Em": "e4"}
    mid = {"D": "a3", "G": "b3", "Bm": "b3", "Em": "g3"}
    down = {"D": "d3", "G": "g2", "Bm": "b2", "Em": "e3"}

    def strings(a, b, who, soft="ppp", loud="pp"):
        """The chord of each bar, or of each half of it, as long as it lasts"""
        for inst in who:
            notes = {"violins": top, "violas": mid, "cellos": down, "horn": mid}[inst]
            out = [notes[h[0]] + (f" {notes[h[3]]}" if h[3] != h[0] else "") for h in song[a:b]]
            hold(inst, a, " | ".join(out), soft, loud)

    # 0-3: the bet
    feet("guitar", 0, 3, 0.44)
    off("guitar", 0, 3, 0.38)
    p("guitar", "> [a2 e3 g3 c#4]!:2.5 r:.5", 3, level=0.44)

    # 4-19: wet grass
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    strings(12, 20, ("violas",))

    # 20-35: the gate
    feet("guitar", 20, 36, 0.42)
    off("marimba", 20, 36, 0.3)
    strings(28, 36, ("cellos", "violas"))
    s.beat("frame_drum", "x....o", 28, 8, level=0.16)

    # 36-51: the sun
    feet("cellos_pizz", 36, 52, 0.42)
    off("guitar", 36, 52, 0.34)
    feet("basses_pizz", 36, 52, 0.38)
    strings(36, 52, ("violins",))
    strings(44, 52, ("violas",))
    p("clarinet", "r:3 | r:3 | r:3 | pp < (g4:1 b4:.5 > g4:1) r:.5 | r:3 | r:3 | r:3 | pp < (g4:1 b4:.5 > g4:1) r:.5", 36, level=0.24)  # fmt: skip
    s.beat("frame_drum", "x..x.o", 36, 16, level=0.16)

    # 52-68: full day
    feet("piano", 52, 68, 0.48, "mp")
    off("piano", 52, 68, 0.38, "mp")
    feet("basses_pizz", 52, 68, 0.46, "mp")
    strings(52, 68, ("violins", "violas", "cellos"), "pp", "mp")
    strings(60, 68, ("horn",), "pp", "p")
    s.beat("frame_drum", "x.ox.o", 52, 16, level=0.2)
    s.beat("tambourine", "..o..o", 60, 8, level=0.12)
    p("piano", "mf [d2 a2 d3 f#3]!:2.5 r:.5", 68, level=0.5)
    p("violins", "mp d4:2.4 r:.6", 68)

    # 69-72: the bird goes on
    p("guitar", "p g2:1. r:.5 d3:1. r:.5 | d3:1. r:.5 a2:1. r:.5 | > a2:1. r:.5 e3:1. r:.5 | pp [d3 a3 d4 f#4]!:2.5 r:.5", 69, level=0.42)  # fmt: skip
    p("clarinet", "r:3 | r:3 | pp < (e4:1 g4:.5 > e4:1) r:.5 | r:3", 69, level=0.2)

    s.trim |= {"guitar": -10, "marimba": -5, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 1.02), (19, 1), (20, 1.05), (27, 1), (28, 0.9), (35, 0.88), (36, 0.9), (51, 0.82), (52, 0.6), (67, 0.58), (68, 0.56), (69, 1.1), (72, 1.1)])  # fmt: skip
