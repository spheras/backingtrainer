"""In dulci jubilo: a monk said that the angels came for him one night, took him by the hand and danced with him to this, and that his sorrows were over. That is why it rocks. Whoever plays it standing quite still has not understood it.

Who plays, and why. Harp: the angels; who else. Cellos: the floor of the cell, that has begun to move. Plucked strings: the monk’s sandals. Oboe: the first of the angels, who pulls him. Bassoon: the monk, when he dares.
Violins, violas and horns: the whole ring. Trumpet: one call, from very far up. Piano and double basses: the cloister, turning. Triangle: stars."""

from bt.patterns import patterns

HALL = 2.2
LOUDNESS = -19.5
ROUND = (72, 4)
WHY = "It is a ring, and it was angels who led it. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "F": ("f2", "c3", "[f3 a3 c4]"),
    "F/A": ("a2", "f2", "[f3 a3 c4]"),
    "Bb": ("bb2", "f3", "[f3 bb3 d4]"),
    "C7": ("c3", "g2", "[g3 bb3 e4]"),
    "Dm": ("d3", "a2", "[f3 a3 d4]"),
    "A7": ("a2", "e3", "[g3 a3 c#4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "f2 | f2 c3 | f2 | f2 c3 | a2 | f2 d3 | f2 a2 | bb2 c3 | bb2 f2 | a2 | f2 d3 | bb2 c3 | bb2 f2 | d3 a2 | d3 c3 | f2 c3 | f2",
        "violas": "a3 | a3 g3 | a3 | a3 g3 | a3 | a3 | a3 | f3 g3 | f3 a3 | a3 | a3 | f3 g3 | f3 a3 | f3 e3 | f3 g3 | a3 g3 | a3",
        "violins": "c4 | c4 | c4 | c4 | c4 | c4 d4 | c4 | d4 c4 | d4 c4 | c4 | c4 d4 | d4 c4 | d4 c4 | a3 c#4 | d4 c4 | c4 bb3 | a3",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-3: they take him by the hand
    wave("harp", 0, 3, 0.44)
    p("harp", "p > [c3 g3 bb3 e4]!:2.5 r:.5", 3, level=0.42)
    s.beat("triangle", "o.....", 0, 3, level=0.1)

    # 4-20: a cell that has begun to move
    wave("harp", 4, 21, 0.42)
    hold("cellos", 12, part("cellos", 8, 17))

    # 21-37: the sandals
    feet("cellos_pizz", 21, 38, 0.44)
    off("violas_pizz", 21, 38, 0.38)
    feet("basses_pizz", 21, 38, 0.36)
    hold("violins", 29, part("violins", 8, 17))
    p("oboe", "r:2 p (c5:.5 > a4:.4) r:.1", 27, level=0.22)
    s.beat("triangle", "o.....", 29, 9, level=0.09)

    # 38-54: when he dares
    wave("harp", 38, 55, 0.36)
    hold("bassoon", 38, lines["cellos"], level=0.34)
    hold("violas", 38, lines["violas"])
    feet("basses_pizz", 38, 55, 0.36)
    hold("violins", 46, part("violins", 8, 17))

    # 55-71: the whole ring
    feet("piano", 55, 71, 0.46, "mp")
    off("piano", 55, 71, 0.38, "mp")
    wave("harp", 55, 71, 0.28)
    feet("basses_pizz", 55, 71, 0.46, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 55, lines[inst], "pp", "mp")
    hold("horn", 63, part("violas", 8, 17), "pp", "p")
    p("trumpet", "r:1.5 p (a4:1 > c5:.4) r:.1", 61, level=0.18)
    p("piano", "mp [f2 c3 f3 a3]!:2.5 r:.5", 71, level=0.46)
    s.beat("triangle", "o..o..", 55, 17, level=0.1)

    # 72-75: and they go, as they came
    p(
        "harp",
        "p bb2:.5 f3 bb3 d4 bb3 f3 | f2 c3 f3 a3 f3 c3 | > [c3 g3 bb3 e4]!:2.5 r:.5 | pp [f2 c3 f3 a3]!:2.6 r:.4",
        72,
        level=0.42,
    )
    hold("cellos", 72, "bb2 | a2 | g2 | f2")
    s.beat("triangle", "o.....", 72, 2, level=0.07)

    s.trim |= {"harp": -4, "oboe": -7, "trumpet": -5, "bassoon": -5, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (4, 1.1), (11, 1.1), (12, 1), (20, 1), (21, 0.98), (37, 0.95), (38, 0.9), (54, 0.86), (55, 0.49), (60, 0.5), (61, 0.58), (71, 0.58), (72, 1.05), (75, 1.05)])  # fmt: skip
