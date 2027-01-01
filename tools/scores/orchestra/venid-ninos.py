"""O come, little children: a schoolmaster wrote it for his pupils, and it is understood that nobody will walk in step. They come in from the snow, one pushes another, and at the door they all go quiet.

Who plays, and why. Plucked strings: the children. Short bassoon: the schoolmaster, who counts them. Harp and glockenspiel: the stable, seen from outside. Piano: the school, where it was learnt.
Violins, violas and cellos: what is inside. Horn: the evening. Triangle: the one who has brought a bell."""

from bt.patterns import patterns

HALL = 2
LOUDNESS = -20
ROUND = (52, 4)
WHY = "It is a carol of several verses, and there are always more children. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": ("g2 | b2 | d3 | g2", "b3 | b3 | a3 | b3", "d4 | d4 | c4 | d4"),
        "b": ("d3 | d3 | g2 | c3", "a3 | c4 | b3 | c4", "c4 | f#4 | d4 | e4"),
        "c": ("b2 | g2 | d3 | g2", "b3 | d4 | a3 | g3", "d4 | g4 | c4 | b3"),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 4 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: in from the snow
    p("cellos_pizz", "p g2:.5. r d3. r | c3. r g2. r | g2. r d3. r | > d3. r d3. r", 0, level=0.44)
    p("glockenspiel", "r:2 | r:2 | p d6:.5 b5 g5:1 | r:2", 0, level=0.14)

    # 4-19: the schoolmaster counts them
    feet("cellos_pizz", 4, 20, 0.44)
    off("violas_pizz", 4, 20, 0.38)
    feet("bassoon_short", 12, 20, 0.34)
    s.beat("triangle", "..o.", 12, 7, level=0.11)

    # 20-35: seen from outside
    wave("harp", 20, 36, 0.42)
    feet("basses_pizz", 20, 36, 0.36)
    strings(20, "aabc", ("violas",))
    strings(28, "bc", ("cellos",))
    p("glockenspiel", "r:2 | r:2 | r:2 | p d6:.5 b5 g5:1", 20, level=0.12)

    # 36-51: and inside
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.38, "mp")
    feet("basses_pizz", 36, 51, 0.42, "mp")
    strings(36, "aabc", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, "a3 | a3 | b3 | c4 | b3 | b3 | a3 | b3", "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:1.6 r:.4", 51, level=0.46)

    # 52-55: they all go quiet
    p(
        "harp",
        "p c3:.5 g3 c4 e4 | g2 d3 g3 b3 | > [d3 a3 c4 f#4]!:1.5 r:.5 | pp [g2 d3 g3 b3 d4]!:2",
        52,
        level=0.42,
    )
    p("glockenspiel", "r:2 | r:2 | r:2 | pp d6:.5 b5 g5:1", 52, level=0.12)
    hold("cellos", 52, "c3 | b2 | a2 | g2")

    s.trim |= {"harp": -4, "glockenspiel": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon_short": -7, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (19, 1.1), (20, 0.95), (31, 0.92), (32, 1.15), (35, 1.15), (36, 0.52), (43, 0.52), (44, 0.64), (51, 0.64), (52, 1), (55, 1)])  # fmt: skip
