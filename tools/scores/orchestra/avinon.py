"""On the bridge at Avignon: nobody ever danced on it, for it is narrow and the wind takes one’s hat; they danced under it, on the island. But it sounds better like that. Of that bridge four arches are left, and people still come from all over the world to dance on them.

Who plays, and why. Frame drum and oboe: the man with the pipe and the drum, who plays both of them at once in that country. Plucked strings: the ring. Short bassoon: the gentlemen, when they bow. Clarinet: the ladies, when they do.
Violins, violas and cellos: the river. Horns, piano and double basses: the four arches. Tambourine: the wind."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (65, 4)
WHY = "They all dance there in a ring, it says, and after the gentlemen come the ladies, and the soldiers, and the musicians. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    ring = {
        "cellos": "g2 | d3 | b2 | d3 | g2 | d3 | b2 | d3 g2",
        "violas": "b3 | a3 | b3 | a3 | b3 | a3 | b3 | a3 b3",
        "violins": "d4 | c4 | d4 | c4 | d4 | c4 | d4 | c4 d4",
    }
    bow = {
        "cellos": "g2 | d3 g2 | g2 | d3 g2",
        "violas": "b3 | a3 b3 | b3 | a3 b3",
        "violins": "d4 | c4 d4 | d4 | c4 d4",
    }

    # 0-3: pipe and drum
    s.beat("frame_drum", "o.oo", 0, 12, level=0.18)
    p("oboe", "r:2 | r:2 | p (g4:.25 a4 b4 c5) d5:.5. d5. | > d5:1 r", 0, level=0.24)
    p("cellos_pizz", "r:2 | p c3:.5. r g2. r | g2. r d3. r | > d3:1. r", 0, level=0.42)

    # 4-15: the ring, and the gentlemen
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)
    feet("bassoon_short", 12, 16, 0.4)
    off("violas_pizz", 12, 16, 0.34)

    # 16-35: the river
    feet("cellos_pizz", 16, 36, 0.42)
    off("violas_pizz", 16, 36, 0.38)
    feet("basses_pizz", 16, 36, 0.38)
    hold("violins", 24, ring["violins"])
    hold("violins", 32, bow["violins"])
    hold("clarinet", 32, "b4 | a4 b4 | b4 | a4 b4", "pp", "p", 0.2)
    s.beat("frame_drum", "o.oo", 16, 16, level=0.16)
    s.beat("tambourine", "..o.", 24, 8, level=0.1)

    # 36-43: who comes now?
    feet("bassoon_short", 36, 44, 0.36)
    off("violas_pizz", 36, 44, 0.36)
    feet("basses_pizz", 36, 44, 0.36)
    hold("violas", 36, ring["violas"])
    hold("violins", 36, ring["violins"])
    s.beat("tambourine", "..o.", 36, 8, level=0.1)

    # 44-64: the four arches
    feet("piano", 44, 63, 0.48, "mp")
    off("piano", 44, 63, 0.4, "mp")
    feet("basses_pizz", 44, 63, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 44, ring[inst], "pp", "mp")
        hold(inst, 52, bow[inst], "pp", "mp")
        hold(inst, 56, ring[inst], "pp", "mp")
    hold("horn", 56, ring["violas"], "pp", "p")
    p("piano", "mp [d3 a3 c4 f#4]!:1. [g2 d3 g3 b3]!:1 | r:2", 63, level=0.46)
    s.beat("frame_drum", "x.oo", 44, 20, level=0.19)
    s.beat("tambourine", "..o.", 44, 20, level=0.13)

    # 65-68: under the bridge, which is where it was
    s.beat("frame_drum", "o.oo", 65, 3, level=0.11)
    p("oboe", "r:2 | p (g4:.25 a4 b4 c5) d5:.5. > b4. | r:2 | r:2", 65, level=0.2)
    p("cellos_pizz", "p c3:.5. r g2. r | g2. r d3. r | > d3. r a2. r | pp g2:1. r", 65, level=0.4)

    s.trim |= {"oboe": -7, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (15, 1.1), (16, 0.98), (23, 0.98), (24, 0.95), (35, 0.94), (36, 0.94), (43, 0.9), (44, 0.62), (64, 0.62), (65, 1.1), (68, 1.1)])  # fmt: skip
