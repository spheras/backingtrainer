"""Drunken Sailor: it is early, there are forty metres of rope to haul and one is missing. Everybody has an idea of what to do with him: put him in the long boat, shave him with a rusty razor, put him in bed with the captain's daughter. The rope goes up by itself.

Who plays, and why. Plucked basses and cellos: the feet on the deck. Harmonica: the one who begins the verse. Frame drum: the heel. Guitar: the rope. Violins and violas: the sea, that pulls as well.
Trombones: the big ones, at the end of the rope. Horns, piano and timpani: up she rises. Cowbell: the bell of the watch."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -20
ROUND = (52, 4)
WHY = "The verses last for as long as there is rope, and somebody always knows one more. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Em": ("e3", "b2", "[g3 b3 e4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "B7": ("b2", "f#3", "[f#3 a3 b3]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "e3 | e3 | d3 | d3 | e3 | e3 | d3 | e3",
        "violas": "g3 | g3 | a3 | a3 | g3 | b3 | a3 | g3",
        "violins": "e4 | b3 | d4 | d4 | e4 | b3 | d4 | e4",
    }

    def strings(at, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, at, lines[inst], soft, loud)

    # 0-3: early in the morning
    s.beat("cowbell", "x.......", 0, 1, level=0.12)
    feet("basses_pizz", 0, 4, 0.44)
    feet("cellos_pizz", 0, 4, 0.4)
    s.beat("frame_drum", "x...x...", 2, 2, level=0.16)

    # 4-11: what shall we do with him
    feet("basses_pizz", 4, 12, 0.42)
    feet("cellos_pizz", 4, 12, 0.4)
    s.beat("frame_drum", "x...x...", 4, 8, level=0.16)
    hold("harmonica", 8, "e4 | e4 | d4 | e4", level=0.18)

    # 12-19: up she rises
    feet("guitar", 12, 20, 0.42)
    off("guitar", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.4)
    s.beat("frame_drum", "x.o.x.oo", 12, 8, level=0.18)
    strings(12, ("violas",))

    # 20-27: in the long boat
    feet("cellos_pizz", 20, 28, 0.42)
    off("violas_pizz", 20, 28, 0.38)
    feet("basses_pizz", 20, 28, 0.4)
    hold("trombone", 20, "e3 | e3 | d3 | d3 | e3 | e3 | d3 | e3", level=0.3)
    s.beat("frame_drum", "x...x...", 20, 8, level=0.16)

    # 28-35: and up again
    feet("guitar", 28, 36, 0.42)
    off("guitar", 28, 36, 0.38)
    feet("basses_pizz", 28, 36, 0.44)
    strings(28, ("violins", "violas", "cellos"), "pp", "p")
    s.beat("frame_drum", "x.o.x.oo", 28, 8, level=0.2)
    s.beat("tambourine", "..o...o.", 28, 8, level=0.12)

    # 36-43: with the rusty razor
    feet("basses_pizz", 36, 44, 0.42)
    off("violas_pizz", 36, 44, 0.4)
    feet("cellos_pizz", 36, 44, 0.42)
    hold("harmonica", 36, "e4 | e4 | d4 | d4 | e4 | e4 | d4 | e4", level=0.18)
    s.beat("frame_drum", "x...x...", 36, 8, level=0.16)
    s.beat("cowbell", "x.......", 36, 1, level=0.1)

    # 44-51: everybody at the rope
    feet("piano", 44, 51, 0.5, "mp")
    off("piano", 44, 51, 0.4, "mp")
    feet("basses_pizz", 44, 51, 0.48, "mp")
    strings(44, ("violins", "violas", "cellos"), "p", "mf")
    hold("horn", 44, lines["violas"], "pp", "mp")
    hold("trombone", 44, lines["cellos"], "pp", "p", 0.34)
    p("timpani", "mp e3:1. r b2:1. r | r:4 | d3:1. r a2:1. r | r:4 | e3:1. r b2:1. r | r:4 | r:2 b2:.5 b2 b2:1 | e3:1. r:3", 44, level=0.34)  # fmt: skip
    s.beat("frame_drum", "x.oox.oo", 44, 7, level=0.2)
    s.beat("tambourine", "..o...o.", 44, 7, level=0.13)
    p("piano", "mf [e2 b2 e3 g3]!:2 r:2", 51, level=0.52)

    # 52-55: he sleeps through all of it
    p("basses_pizz", "p e2:1. r b2:1. r | d2:1. r a2:1. r | > e2:1. r b2:1. r | pp e2:1. r:3", 52, level=0.42)
    p("harmonica", "pp < e4:4 | d4 | > e4~ | e4:3 r:1", 52, level=0.16)
    s.beat("frame_drum", "x...x...", 52, 3, level=0.14)

    s.trim |= {"guitar": -10, "harmonica": -8, "trombone": -3, "timpani": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.2), (4, 1.2), (11, 1.15), (12, 1), (19, 0.98), (20, 1), (27, 0.96), (28, 0.8), (35, 0.78), (36, 1), (43, 0.96), (44, 0.6), (51, 0.6), (52, 1.15), (55, 1.15)])  # fmt: skip
