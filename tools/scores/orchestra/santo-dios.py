"""Holy God, We Praise Thy Name: an empress asked for a book of songs that all of her people could sing, and this is the one that stayed. It has hardly any notes, and all of them are big. One breathes, and there is the whole nave.

Who plays, and why. Organ: the house of this hymn; it opens and it closes, and leaves the middle to the others. Cellos, violas and violins: the benches, one row after another. Bassoon: the sacristan, who has sung it all his life. Harp: the coloured glass, when the sun gets round to it.
Horns and trombones: the gallery. Timpani: the big door. Double basses: the stone. Bells: outside."""

from bt.patterns import patterns

HALL = 2.5
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a hymn with many verses. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    parts = {
        "a": (
            "g2 | b2:1 d3:1 g2:1 | d3 | g2 | g2 | b2:1 d3:1 g2:1 | d3:2 g2:1 | g2:1 d3:2",
            "b3 | b3:1 a3:1 b3:1 | a3 | b3 | b3 | b3:1 a3:1 b3:1 | a3:2 b3:1 | b3:1 a3:2",
            "d4 | d4 | f#4 | d4 | d4 | d4 | f#4:2 g4:1 | g4:1 f#4:2",
        ),
        "b": (
            "d3 | d3 | g2 | b2 | c3 | d3:2 g2:1 | d3:1 g2:1 d3:1 | g2",
            "a3 | a3 | b3 | b3 | g3 | a3:2 b3:1 | a3:1 b3:1 a3:1 | b3",
            "f#4 | f#4 | g4 | g4 | e4 | f#4:2 g4:1 | f#4:1 g4:1 f#4:1 | d4",
        ),
    }

    def strings(a, kind, who, soft="ppp", loud="pp"):
        for inst in who:
            hold(inst, a, parts[kind][("cellos", "violas", "violins").index(inst)], soft, loud)

    # 0-3: one breathes
    p(
        "organ",
        "p [g2 d3 b3 d4]:3 | [c3 g3 c4 e4]:3 | [b2 g3 b3 d4]:3 | > [d3 f#3 a3 c4]:2.5 r:.5",
        0,
        level=0.34,
    )

    # 4-11: the first rows
    strings(4, "a", ("cellos", "violas"), "pp", "p")
    hold("bassoon", 4, parts["a"][0], level=0.3)
    feet("basses_pizz", 4, 12, 0.34)

    # 12-19: and those behind
    strings(12, "a", ("cellos", "violas", "violins"))
    feet("basses_pizz", 12, 20, 0.36)
    feet("harp", 12, 20, 0.36)
    off("harp", 12, 20, 0.3)

    # 20-27: the coloured glass
    wave("harp", 20, 27, 0.4)
    strings(20, "b", ("violins",))
    hold("bassoon", 20, parts["b"][0], level=0.3)
    feet("basses_pizz", 20, 28, 0.36)
    p("harp", "p [g2 d3 g3 b3]!:2.5 r:.5", 27, level=0.38)

    # 28-35: the gallery, softly
    hold("horn", 28, parts["a"][1], "pp", "p", 0.4)
    hold(
        "trombone",
        28,
        "g3 | g3:1 f#3:1 g3:1 | f#3 | g3 | g3 | g3:1 f#3:1 g3:1 | f#3:2 g3:1 | g3:1 f#3:2",
        "pp",
        "p",
        0.34,
    )
    feet("cellos_pizz", 28, 36, 0.4)
    feet("basses_pizz", 28, 36, 0.38)

    # 36-51: the whole nave
    for a, b, kind in ((36, 44, "a"), (44, 51, "b")):
        feet("piano", a, b, 0.48, "mp")
        off("piano", a, b, 0.34, "mp")
        feet("basses_pizz", a, b, 0.46, "mp")
        strings(a, kind, ("cellos", "violas", "violins"), "pp", "mp")
        hold("horn", a, parts[kind][1], "pp", "p")
    hold("trombone", 44, "f#3 | f#3 | g3 | g3 | g3 | f#3:2 g3:1 | f#3:1 g3:1 f#3:1 | g3", "pp", "p", 0.34)
    p("timpani", "p d3:1 r:2 | r:3 | g2:1 r:2 | r:3 | r:3 | d3:1 r:2 | r:2 d3:1 | g2:1 r:2", 44, level=0.28)
    p("bells", "p g4:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | r:3 | g4:3", 36, level=0.13)
    p("piano", "mp [g2 d3 g3 b3]!:2.5 r:.5", 51, level=0.46)

    # 52-55: and it stays up there a little
    p(
        "organ",
        "p [c3 g3 c4 e4]:3 | [b2 g3 b3 d4]:3 | > [d3 f#3 a3 c4]:2.5 r:.5 | pp [g2 d3 g3 b3]:2.5 r:.5",
        52,
        level=0.32,
    )
    p("bells", "p g4:3 | r:3 | r:3 | r:3", 53, level=0.1)

    s.trim |= {"harp": -4, "bells": -8, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "bassoon": -5, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.05), (11, 1.05), (12, 0.88), (19, 0.88), (20, 0.95), (27, 0.95), (28, 1.22), (35, 1.18), (36, 0.64), (51, 0.64), (52, 1), (55, 1)])  # fmt: skip
