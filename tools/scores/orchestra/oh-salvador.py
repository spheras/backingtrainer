"""O Saviour, rend the heavens wide: it was written in years of plague and war, and it does not ask politely. It knocks at the sky with the fist, and it wants it open from top to bottom, now.

Who plays, and why. Timpani: the fist. Trombones: those who have waited for too long. Plucked strings: rain. Bassoon: the one who keeps on asking in a low voice. Organ: the church where it was sung, with the doors shut.
Violins, violas, cellos and double basses: the sky, when it finally tears. Horns: what is behind it. Piano: the floor."""

from bt.patterns import patterns

HALL = 2.3
LOUDNESS = -19.5
ROUND = (52, 4)
WHY = "It is a hymn of six verses, and it asks the same thing in every one. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "Gm": ("g2", "d3", "[g3 bb3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "d3 | f3 | d3:1 a2:2 | d3 | a2:2 g2:1 | f2 | f2:1 c3:2 | f2 | c3 | f2 | g2 | c3 | d3 | f3 | c3:1 a2:2 | d3",
        "violas": "a3 | a3 | a3 | f3 | a3:2 b3:1 | a3 | a3:1 g3:2 | a3 | g3 | a3 | b3 | g3 | a3 | a3 | g3:1 a3:2 | f3",
        "violins": "d4 | d4 | d4:1 c4:2 | d4 | c4:2 d4:1 | c4 | c4 | c4 | e4 | c4 | d4 | e4 | d4 | d4 | c4 | d4",
    }

    def part(inst, second):
        return " | ".join(lines[inst].split(" | ")[8 * second : 8 * second + 8])

    # 0-3: the fist
    p("timpani", "mp d3:1 r a2 | g2:1 r d3 | d3:1 r a2 | > a2:1 r:2", 0, level=0.34)
    p(
        "trombone",
        "p [f3 a3]:2.6 r:.4 | [g3 bb3]:2.6 r:.4 | [f3 a3]:2.6 r:.4 | > [g3 c#4]:2 r:1",
        0,
        level=0.34,
    )

    # 4-11: rain
    feet("cellos_pizz", 4, 12, 0.44)
    off("violas_pizz", 4, 12, 0.38)

    # 12-19: the one who keeps on asking
    feet("cellos_pizz", 12, 20, 0.42)
    off("violas_pizz", 12, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    hold("bassoon", 12, part("cellos", 1), level=0.34)

    # 20-35: behind shut doors
    hold("organ", 20, part("violas", 0), level=0.3)
    feet("cellos_pizz", 20, 36, 0.4)
    feet("basses_pizz", 20, 36, 0.38)
    off("violas_pizz", 20, 36, 0.34)
    hold("trombone", 28, part("violas", 1), "pp", "p", 0.34)
    hold("bassoon", 28, part("cellos", 1), level=0.3)
    hold("violins", 28, part("violins", 1))

    # 36-51: from top to bottom
    feet("piano", 36, 51, 0.48, "mp")
    off("piano", 36, 51, 0.38, "mp")
    feet("basses_pizz", 36, 51, 0.46, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 36, lines[inst], "pp", "mp")
    hold("horn", 44, part("violas", 1), "pp", "mp")
    hold("trombone", 36, part("violas", 0), "pp", "p", 0.32)
    p(
        "timpani",
        "p c3:1 r:2 | r:3 | g2:1 r d3 | c3:1 r:2 | d3:1 r:2 | r:3 | c3:1 a2 a2 | d3:1 r:2",
        44,
        level=0.3,
    )
    p("piano", "mp [d3 a3 d4 f4]!:2.5 r:.5", 51, level=0.46)

    # 52-55: it keeps on raining
    p("cellos_pizz", "p g2:1. r:2 | d3:1. r:2 | > a2:1. r:2 | pp d3:1. r:2", 52, level=0.42)
    p(
        "violas_pizz",
        "p r:1 [g3 bb3 d4]:.5. r [g3 bb3 d4]. r | r:1 [f3 a3 d4]:.5. r [f3 a3 d4]. r | r:1 > [g3 a3 c#4]:.5. r [g3 a3 c#4]. r | r:3",
        52,
        level=0.36,
    )
    p("timpani", "p g2:1 r d3 | d3:1 r a2 | > a2:1 r:2 | pp d3:1 r:2", 52, level=0.24)
    hold("bassoon", 52, "bb2 | a2 | a2 | d3", level=0.3)

    s.trim |= {"trombone": -4, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "bassoon": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1), (4, 1.15), (11, 1.1), (12, 1), (19, 1), (20, 0.98), (35, 0.94), (36, 0.62), (51, 0.62), (52, 1.05), (55, 1.05)])  # fmt: skip
