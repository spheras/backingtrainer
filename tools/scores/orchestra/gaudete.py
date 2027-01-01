"""Gaudete: the pupils of the schools of the North had it in their book, in Latin, and it is so cheerful that one suspects that they did not have to be told to sing it. The refrain is for everybody, with the feet; in the verse one of them tells the story, and the rest hold their breath.

Who plays, and why. Frame drum: the benches of the school. Short bassoon and plucked strings: the refrain, which jumps. Bassoon and cellos: the verse, one floor lower and nearly still. Oboe: the master, who pretends to conduct.
Trombones: the big boys. Violins, violas and horns: the town, which has come to listen. Piano and double basses: everybody, with the feet. Tambourine: the one who was told not to bring it."""

from bt.patterns import patterns

HALL = 1.9
LOUDNESS = -19
ROUND = (47, 4)
WHY = "The refrain comes back after every verse, and the book has four. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    refrain = {
        "cellos": "a2 g2 | a2 c3 | c3:1 g2:2 a2:1 | g2 | c3 f2 | g2:3 a2:1 | g2:2 f2:1 g2:1 | g2:1 f2:1 g2:2 | a2",
        "violas": "a3 b3 | a3 g3 | g3:1 b3:2 a3:1 | b3 | g3 a3 | b3:3 a3:1 | b3:2 a3:1 b3:1 | b3:1 a3:1 b3:2 | a3",
        "violins": "c4 d4 | c4 e4 | e4:1 d4:2 c4:1 | d4 | e4 c4 | d4:3 c4:1 | d4:2 c4:1 d4:1 | d4:1 c4:1 d4:2 | c4",
    }
    verse = {
        "cellos": "a2 | c3:1 g2:1 a2:2 | f2:2 c3:1 f2:1 | d3 | d3 | f2:1 c3:1 f2:2 | a2:2 g2:1 c3:1 | a2",
        "violas": "a3 | g3:1 b3:1 a3:2 | a3:2 g3:1 a3:1 | a3 | a3 | a3:1 g3:1 a3:2 | a3:2 b3:1 g3:1 | a3",
    }

    def steps(inst, a, level, dyn="p"):
        """The refrain changes its chord in odd places: the bass follows it, short"""
        f = low if "basses" in inst else str
        text = []
        for h in song[4:13]:
            text.append(" ".join(f"{f(V[x][0])}:.5. r" for x in h))
        p(inst, f"{dyn} " + bars(text), a, level=level)

    # 0-3: the benches
    s.beat("frame_drum", "x..xx.x.", 0, 3, level=0.21)
    p(
        "bassoon_short",
        "r:4 | p d3:1. d3:.5. d3. a2:1. d3. | a2:1. a2:.5. a2. e3:1. a2. | > e3:1. b2. e3. r",
        0,
        level=0.4,
    )

    # 4-12: with the feet
    steps("cellos_pizz", 4, 0.42)
    steps("bassoon_short", 4, 0.34)
    off("violas_pizz", 4, 13, 0.36)
    s.beat("frame_drum", "x..oo.o.", 4, 9, level=0.18)

    # 13-20: one of them tells it
    hold("bassoon", 13, verse["cellos"], level=0.36)
    hold("cellos", 13, verse["cellos"])
    hold("violas", 17, " | ".join(verse["violas"].split(" | ")[4:]))

    # 21-29: everybody
    steps("cellos_pizz", 21, 0.42)
    steps("basses_pizz", 21, 0.4)
    off("violas_pizz", 21, 30, 0.36)
    hold("oboe", 21, refrain["violins"], level=0.22)
    hold("trombone", 21, refrain["violas"], level=0.34)
    s.beat("frame_drum", "x..oo.o.", 21, 9, level=0.19)
    s.beat("tambourine", "..o...o.", 21, 9, level=0.12)

    # 30-37: the rest hold their breath
    hold("organ", 30, verse["violas"], level=0.3)
    hold("cellos", 30, verse["cellos"])
    hold("bassoon", 34, " | ".join(verse["cellos"].split(" | ")[4:]), level=0.34)

    # 38-46: the town
    steps("piano", 38, 0.46, "mp")
    off("piano", 38, 46, 0.4, "mp")
    steps("basses_pizz", 38, 0.46, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 38, refrain[inst], "pp", "mf")
    hold("horn", 38, refrain["violas"], "pp", "mp")
    s.beat("frame_drum", "x..oo.o.", 38, 8, level=0.21)
    s.beat("tambourine", "..o...o.", 38, 8, level=0.14)

    # 47-50: the benches again, empty
    s.beat("frame_drum", "o..oo.o.", 47, 3, level=0.13)
    p(
        "bassoon_short",
        "p d3:1. d3:.5. d3. a2:1. d3. | a2:1. a2:.5. a2. e3:1. a2. | > e3:1. b2. e3. r | pp a2:1. r:3",
        47,
        level=0.34,
    )

    s.trim |= {"oboe": -7, "bassoon": -5, "bassoon_short": -7, "trombone": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 0.85), (12, 0.95), (13, 1.6), (20, 1.5), (21, 0.95), (29, 0.95), (30, 1.8), (37, 1.7), (38, 0.5), (46, 0.52), (47, 1.1), (50, 1.1)])  # fmt: skip
