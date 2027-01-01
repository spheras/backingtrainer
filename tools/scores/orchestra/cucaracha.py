"""La cucaracha: she cannot walk any more, since she has lost her two back legs, and the whole Revolution sang it, each side about the other one’s general. It is the only insect with an army; and it limps, as is heard in the three notes that always come too early.

Who plays, and why. Guitar: the soldier who is always sitting down. Short bassoon: the cockroach. Claves: the legs that she has left. Plucked double basses: the guitarrón. Trumpet: the cavalry, which comes to the wrong place.
Violins, violas and cellos: the women who follow the army, and who are the ones that win the battles. Clarinet: a boy with a pan on his head. Piano, horns and tambourine: the camp, at night."""

from bt.patterns import patterns

HALL = 1.5
LOUDNESS = -19
ROUND = (52, 4)
WHY = "It has as many verses as enemies. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | b2 | g2:1 c3:2 | d3 | d3 | a2 | d3 | g2",
            "b3 | b3 | b3:1 g3:2 | a3 | a3 | a3 | a3 | b3",
            "d4 | d4 | d4:1 e4:2 | c4 | c4 | c4 | c4 | d4",
        ),
        "b": (
            "g2 | b2 | g2 | d3 | d3 | a2 | d3 | g2",
            "b3 | b3 | b3 | a3 | a3 | a3 | a3 | g3",
            "d4 | d4 | d4 | c4 | c4 | c4 | c4 | b3",
        ),
    }

    def strings(a, kinds, who, soft="ppp", loud="pp"):
        for k, x in enumerate(kinds):
            for inst in who:
                hold(inst, a + 8 * k, parts[x][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: the legs that she has left
    s.beat("claves", "o..oo.", 0, 20, level=0.09)
    p(
        "bassoon_short",
        "p g2:.5. r d3. r g2. r | c3. r g2. r c3. r | g2. r d3. r g2. r | > d3:1. r:2",
        0,
        level=0.42,
    )

    # 4-11: always sitting down
    feet("guitar", 4, 12, 0.46)
    off("guitar", 4, 12, 0.4)
    feet("bassoon_short", 8, 12, 0.36)

    # 12-19: the cockroach
    feet("bassoon_short", 12, 20, 0.38)
    off("guitar", 12, 20, 0.38)
    off("violas_pizz", 12, 20, 0.34)
    feet("basses_pizz", 12, 20, 0.36)

    # 20-35: those who win the battles
    feet("guitar", 20, 36, 0.42)
    off("guitar", 20, 36, 0.36)
    feet("basses_pizz", 20, 36, 0.38)
    off("violas_pizz", 28, 36, 0.32)
    strings(20, "aa", ("violins",))
    strings(28, "a", ("violas",))
    p("trumpet", "r:.5 p d4:.25. d4. > g4:.4 r:1.6", 27, level=0.16)
    s.beat("claves", "o..oo.", 20, 8, level=0.08)
    s.beat("tambourine", "..o.o.", 28, 8, level=0.11)

    # 36-51: the camp, at night
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.4, "mp")
    feet("basses_pizz", 36, 51, 0.48, "mp")
    strings(36, "ba", ("violins", "violas", "cellos"), "pp", "mp")
    hold("horn", 44, parts["a"][1], "pp", "p")
    p("clarinet", "r:1 p (d5:.25 b4 > g4:.3) r:1.2", 43, level=0.2)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)
    s.beat("claves", "o..oo.", 36, 15, level=0.1)
    s.beat("tambourine", "..o.o.", 36, 15, level=0.13)

    # 52-55: she goes, as she can
    s.beat("claves", "o..oo.", 52, 3, level=0.06)
    p(
        "bassoon_short",
        "p c3:.5. r g2. r c3. r | g2. r d3. r g2. r | > d3:1. r a2. | pp g2:1. r:2",
        52,
        level=0.38,
    )
    p(
        "guitar",
        "p r:1 [g3 c4 e4]:.5. r [g3 c4 e4]. r | r:1 [g3 b3 d4]:.5. r [g3 b3 d4]. r | r:1 > [f#3 a3 c4]:.5. r [f#3 a3 c4]. r | pp [g3 b3 d4]!:2.6 r:.4",
        52,
        level=0.38,
    )

    s.trim |= {"guitar": -10, "bassoon_short": -7, "trumpet": -5, "clarinet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.1), (11, 1.05), (12, 1.05), (19, 1.05), (20, 0.95), (35, 0.9), (36, 0.62), (51, 0.62), (52, 1.1), (55, 1.1)])  # fmt: skip
