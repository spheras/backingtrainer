"""Marlborough goes to war: his enemies sang it to bury him, and he was alive and in good health. A queen heard it from a nurse and sang it to her son; half of Europe learnt it from her, and an Emperor whistled it when he got on his horse. Nobody has remembered the battle.

Who plays, and why. Field drum: the war, that one does not see. Short bassoon: Marlborough’s horse. Plucked strings: the page, who comes running with the news. Clarinet: the page, out of breath.
Violins, violas and cellos: the tower, where his lady waits. Horns and trumpet: the funeral, which is the most cheerful that was ever seen. Piano and double basses: the children, who have invited themselves to it."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19
ROUND = (64, 4)
WHY = "It is a song with twenty verses, and he does not come back until the last one. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    eight = {
        "cellos": "g2 d3 | c3 g2 | d3 | g2 | g2 d3 | c3 g2 | g2 d3 | g2",
        "violas": "b3 a3 | g3 b3 | a3 | b3 | b3 a3 | g3 b3 | b3 a3 | b3",
        "violins": "d4 c4 | e4 d4 | c4 | d4 | d4 c4 | e4 d4 | d4 c4 | d4",
    }
    four = {
        "cellos": "g2 c3 | b2 | g2 c3 | b2",
        "violas": "b3 g3 | b3 | b3 g3 | b3",
        "violins": "d4 e4 | d4 | d4 e4 | d4",
    }

    # 0-3: the war, that one does not see
    s.beat("snare_tap", "o.ooo.", 0, 12, level=0.11)
    p(
        "bassoon_short",
        "p g2:1. r:.5 d3:1. r:.5 | c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:2",
        0,
        level=0.4,
    )

    # 4-15: his horse
    feet("bassoon_short", 4, 16, 0.38)
    off("violas_pizz", 4, 16, 0.38)
    s.beat("snare_tap", "o.ooo.", 12, 12, level=0.1)

    # 16-23: the page, running
    feet("cellos_pizz", 16, 24, 0.44)
    off("violas_pizz", 16, 24, 0.38)
    feet("basses_pizz", 16, 24, 0.36)
    p("clarinet", "r:2 p (b4:.25 c5 > d5:.3) r:.2", 23, level=0.22)

    # 24-43: the tower
    feet("cellos_pizz", 24, 44, 0.42)
    off("violas_pizz", 24, 44, 0.36)
    feet("basses_pizz", 24, 44, 0.38)
    hold("violins", 24, eight["violins"])
    for inst in ("violins", "violas"):
        hold(inst, 32, four[inst])
        hold(inst, 36, eight[inst])
    s.beat("triangle", "o..o..", 32, 12, level=0.09)

    # 44-63: a cheerful funeral
    feet("piano", 44, 63, 0.48, "mp")
    off("piano", 44, 63, 0.4, "mp")
    feet("basses_pizz", 44, 63, 0.48, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 44, eight[inst], "pp", "mp")
        hold(inst, 52, four[inst], "pp", "mp")
        hold(inst, 56, eight[inst], "pp", "mp")
    hold("horn", 52, four["violas"], "pp", "p")
    hold("horn", 56, eight["violas"], "pp", "p")
    p("trumpet", "r:2 p g4:.25. a4. b4:.3. r:.2", 55, level=0.16)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 63, level=0.46)
    s.beat("snare_tap", "x.ooo.", 44, 19, level=0.13)
    s.beat("bass_drum", "x..o..", 44, 19, level=0.15)

    # 64-67: will he come back at Easter?
    s.beat("snare_tap", "o.ooo.", 64, 3, level=0.06)
    p(
        "bassoon_short",
        "p c3:1. r:.5 g2:1. r:.5 | g2:1. r:.5 d3:1. r:.5 | > d3:1. r:2 | pp g2:1. r:2",
        64,
        level=0.34,
    )
    p(
        "violas_pizz",
        "p r:1 [g3 c4 e4]:.5. r:1 [g3 c4 e4]:.5. | r:1 [g3 b3 d4]:.5. r:1 [g3 b3 d4]:.5. | r:1 > [f#3 a3 c4]:.5. r:1.5 | pp [g3 b3 d4]:1. r:2",
        64,
        level=0.34,
    )

    s.trim |= {"bassoon_short": -7, "clarinet": -5, "trumpet": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.15), (4, 1.2), (15, 1.15), (16, 0.98), (23, 0.98), (24, 0.95), (43, 0.9), (44, 0.62), (63, 0.62), (64, 1.15), (67, 1.15)])  # fmt: skip
