"""Harvest Home: the last cart comes in with a girl sitting on top of the sheaves, and from then on nobody in the village has to get up at four. They have a table, a barrel and a fiddler, and enough legs for the three of them.

Who plays, and why. Strumstick: the one who has brought his own instrument. Plucked strings: boots on the boards of the barn. Short bassoon: the farmer, who pays, and dances. Snare drum: the flails, which have no more work today.
Clarinet: the girl of the cart. Violins, violas and cellos: the sheaves, up to the roof. Piano, horns and double basses: the village, when it gives up sitting down. Tambourine: the harness of the horse."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (68, 4)
WHY = "It is a hornpipe, and there are as many rounds as people who can still stand. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "A": ("a2", "e3", "[a3 c#4 e4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
    "A7/C#": ("c#3", "a2", "[g3 a3 c#4]"),
    "A7/E": ("e3", "a2", "[g3 a3 c#4]"),
    "Em": ("e3", "b2", "[g3 b3 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "d3 | f#3 | a2 | e3 a2 | d3 | f#3 | a2 | d3",
            "a3 | a3 | a3 | g3 | a3 | a3 | g3 | f#3",
            "d4 | d4 | c#4 | b3 c#4 | d4 | d4 | c#4 | d4",
        ),
        "b": (
            "c#3 d3 | e3 d3 | a2 | e3 a2 | d3 | f#3 | a2 | d3",
            "g3 a3 | g3 a3 | a3 | g3 | a3 | a3 | g3 | f#3",
            "c#4 d4 | c#4 d4 | c#4 | b3 c#4 | d4 | d4 | c#4 | d4",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: a table and a barrel
    p(
        "strumstick",
        "p d4:.5. f#4. a4. f#4. d4. f#4. a4. f#4. | d4. g4. b4. g4. d4. g4. b4. g4. | d4. f#4. a4. f#4. d4. f#4. a4. f#4. | > e4:1. r:3",
        0,
        level=0.32,
    )
    s.beat("snare_tap", "o.oo", 1, 2, level=0.1)

    # 4-19: his own instrument
    off("strumstick", 4, 20, 0.32)
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 12, 20, 0.36)
    s.beat("snare_tap", "..o...o.", 12, 8, level=0.1)

    # 20-35: the farmer, who pays
    feet("bassoon_short", 20, 36, 0.38)
    off("violas_pizz", 20, 36, 0.38)
    feet("basses_pizz", 20, 36, 0.38)
    strings(28, "b", ("violins",))
    s.beat("snare_tap", "..o...oo", 20, 16, level=0.11)

    # 36-51: up to the roof
    feet("cellos_pizz", 36, 52, 0.42)
    off("violas_pizz", 36, 52, 0.36)
    off("strumstick", 36, 52, 0.26)
    feet("basses_pizz", 36, 52, 0.38)
    strings(44, "a", ("violins", "violas"))
    p("clarinet", "r:3 p (c#5:.25 d5 > e5:.3) r:.2", 43, level=0.22)
    s.beat("tambourine", "..o...o.", 36, 16, level=0.12)

    # 52-67: the village
    feet("piano", 52, 67, 0.48, "mp")
    off("piano", 52, 67, 0.4, "mp")
    feet("basses_pizz", 52, 67, 0.48, "mp")
    strings(52, "bb", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 60, parts["b"][1], "pp", "p")
    p("piano", "mp [d3 a3 d4 f#4]!:3 r:1", 67, level=0.46)
    s.beat("snare_tap", "x.o.x.oo", 52, 15, level=0.13)
    s.beat("tambourine", "..o...o.", 52, 15, level=0.13)

    # 68-71: the barrel is empty
    p(
        "strumstick",
        "p d4:.5. g4. b4. g4. d4. g4. b4. g4. | d4. f#4. a4. f#4. d4. f#4. a4. f#4. | > e4:1. r:3 | pp d4:1. r:3",
        68,
        level=0.28,
    )
    p("cellos_pizz", "p g2:1. r d3. r | d3. r a2. r | > a2. r e3. r | pp d3. r:3", 68, level=0.4)

    s.trim |= {"strumstick": -8, "bassoon_short": -7, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.1), (12, 1), (19, 1), (20, 0.98), (35, 0.95), (36, 0.96), (51, 0.9), (52, 0.62), (67, 0.62), (68, 1.1), (71, 1.1)])  # fmt: skip
