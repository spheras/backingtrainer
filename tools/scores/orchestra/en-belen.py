"""Born in Bethlehem: in Cologne they took the tune of a French love song, of those that are not sung before one’s mother, and put other words to it. Nobody noticed; or everybody did and nobody said a word, because it was so beautiful.

Who plays, and why. Guitar: what the love song had before. Cellos and violas: the cloak round the cradle. Oboe: a shepherd who knew the other words. Harp: the straw, that shines. Plucked strings: small steps, so as not to wake him.
Violins: the breath of everybody, held. Horn: Joseph. Piano and double basses: the whole choir loft, at the end, and softly."""

from bt.patterns import patterns

HALL = 2.1
LOUDNESS = -20
ROUND = (26, 2)
WHY = "It is a lullaby with many verses. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "G": ("g2", "d3", "[g3 b3 d4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "D": ("d3", "a2", "[f#3 a3 d4]"),
    "C": ("c3", "g2", "[g3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    lines = {
        "cellos": "g2 | g2:2 d3:1 g2:1 | d3:2 g2:1 d3:1 | g2 | b2 | c3 | b2 | d3 | g2 d3 | g2 d3 | g2:3 d3:1 | g2",
        "violas": "b3 | b3:2 a3:1 b3:1 | a3:2 b3:1 a3:1 | b3 | b3 | g3 | b3 | a3 | b3 a3 | b3 a3 | b3:3 a3:1 | b3",
        "violins": "d4 | d4 | f#4:2 g4:1 f#4:1 | d4 | d4 | e4 | d4 | f#4 | d4 f#4 | d4 c4 | d4:3 c4:1 | d4",
    }

    def part(inst, a, b):
        return " | ".join(lines[inst].split(" | ")[a:b])

    # 0-1: the other words
    p("guitar", "p g2:.5 d3 g3 b3 d4 b3 g3 d3 | > [d3 a3 c4 f#4]!:2.5 r:1.5", 0, level=0.46)

    # 2-5: a guitar by the cradle
    wave("guitar", 2, 6, 0.44)

    # 6-13: the cloak
    wave("guitar", 6, 14, 0.42)
    hold("cellos", 6, part("cellos", 4, 12))
    hold("violas", 10, part("violas", 8, 12))
    p("oboe", "r:2 p (b4:.5 d5 > b4:.7) r:.3", 13, level=0.22)

    # 14-17: small steps
    feet("cellos_pizz", 14, 18, 0.44)
    off("violas_pizz", 14, 18, 0.38)
    feet("basses_pizz", 14, 18, 0.36)
    hold("horn", 14, part("violas", 0, 4), level=0.32)

    # 18-25: everybody, and softly
    wave("harp", 18, 25, 0.38)
    feet("piano", 18, 25, 0.42, "mp")
    off("piano", 18, 25, 0.3, "mp")
    feet("basses_pizz", 18, 25, 0.42, "mp")
    for inst in ("violins", "violas", "cellos"):
        hold(inst, 18, part(inst, 4, 12), "pp", "mp")
    hold("horn", 22, part("violas", 8, 12), "pp", "p")
    p("piano", "mp [g2 d3 g3 b3]!:3 r:1", 25, level=0.42)

    # 26-29: he sleeps
    p(
        "guitar",
        "p c3:.5 g3 c4 e4 c4 g3 e3 g3 | g2 d3 g3 b3 d4 b3 g3 d3 | > [d3 a3 c4 f#4]!:3 r:1 | pp [g2 d3 g3 b3]!:3.5 r:.5",
        26,
        level=0.42,
    )
    hold("cellos", 26, "c3 | b2 | a2 | g2")

    s.trim |= {"guitar": -10, "harp": -4, "oboe": -7, "violins": -2, "violas": 0, "cellos": 2, "horn": -3, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.05), (2, 1.05), (5, 1.05), (6, 0.95), (13, 0.94), (14, 0.98), (17, 0.95), (18, 0.68), (25, 0.68), (26, 1.05), (29, 1.05)])  # fmt: skip
