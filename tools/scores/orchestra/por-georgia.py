"""Marching Through Georgia: a song of the end of a war, that bands all over the world took for their own and played in places where nobody knew what Georgia was. So here it is a town band, on a Sunday, and the war is far away.

Who plays, and why. Snare and bass drum, tuba, horns, trombones and trumpet: the town band. Short bassoon: who has learnt only the easy part. Plucked strings: the children who go beside it. Clarinet: who runs because of being late.
Violins, violas and cellos: the balconies. Piano: the café with the door open. Cymbal: the one who waits the whole march for it."""

from bt.patterns import patterns

HALL = 1.6
LOUDNESS = -19.5
ROUND = (68, 4)
WHY = "It is a march with verses and a chorus, and a band goes round the square more than once. The four bars after the last note are for the last time only."
CODA = "ours"

V = {
    "C": ("c3", "g2", "[g3 c4 e4]"),
    "F": ("f2", "c3", "[a3 c4 f4]"),
    "D7": ("d3", "a2", "[f#3 a3 c4]"),
    "G7": ("g2", "d3", "[f3 b3 d4]"),
    "E7": ("e3", "b2", "[g#3 b3 d4]"),
    "Am": ("a2", "e3", "[a3 c4 e4]"),
}


def write(s, piece):
    p, bars, song, low, feet, off, wave, hold = patterns(s, piece, V)

    low_b = "c3 | f2 | g2 g#2 | a2 | d3 | g2 | c3 | g2"
    low_c = "c3 | e3 | f3 | c3 | c3 | e3 | d3 | g2"
    low_d = "c3 | f2 | g2 g#2 | a2 | d3 | g2 | c3 | c3"
    mid_a = "c4 | c4 | c4 | g3 | c4 | c4 | c4 | b3"
    mid_b = "c4 | c4 | c4 b3 | c4 | c4 | b3 | c4 | b3"
    mid_c = "e4 | e4 | c4 | e4 | e4 | e4 | c4 | b3"
    mid_d = "c4 | c4 | c4 b3 | c4 | c4 | b3 | c4 | c4"
    top_c = "g4 | g4 | f4 | g4 | g4 | g4 | f#4 | f4"
    top_d = "e4 | f4 | e4 | e4 | f#4 | d4 | e4 | e4"

    # 0-3: round the corner
    s.beat("snare_tap", "o...o...o.o.oooo", 0, 1, level=0.12)
    s.beat("snare_tap", "o.ooo.oo", 2, 2, level=0.12)
    s.beat("bass_drum", "o...o...", 0, 20, level=0.15)
    p(
        "bassoon_short",
        "p c3:1. g2. c3. g2. | f2. c3. f2. c3. | c3. g2. c3. g2. | > g2. d3. g2. r",
        0,
        level=0.4,
    )

    # 4-19: the easy part
    feet("bassoon_short", 4, 20, 0.36)
    feet("cellos_pizz", 4, 20, 0.42)
    off("violas_pizz", 4, 20, 0.38)
    feet("basses_pizz", 12, 20, 0.38)
    s.beat("snare_tap", "o.ooo.oo", 4, 15, level=0.1)

    # 20-35: the balconies
    feet("piano", 20, 36, 0.44)
    off("piano", 20, 36, 0.34)
    feet("basses_pizz", 20, 36, 0.42)
    hold("violas", 20, mid_c)
    hold("cellos", 20, low_c)
    hold("violins", 28, top_d)
    hold("violas", 28, mid_d)
    hold("cellos", 28, low_d)
    p("clarinet", "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:1 p (g4:.5 b4 > d5:.8) r:1.2", 20, level=0.26)
    s.beat("bass_drum", "o...o...", 20, 15, level=0.14)

    # 36-51: the whole band, from behind
    feet("tuba", 36, 52, 0.34)
    off("violas_pizz", 36, 52, 0.38)
    feet("cellos_pizz", 36, 52, 0.4)
    hold("horn", 36, mid_a)
    hold("horn", 44, mid_b)
    hold("bassoon", 44, low_b, level=0.32)
    s.beat("bass_drum", "o...o...", 36, 15, level=0.15)
    s.beat("snare_tap", "o.ooo.oo", 36, 15, level=0.11)

    # 52-67: round the square
    feet("piano", 52, 66, 0.48, "mp")
    off("piano", 52, 66, 0.38, "mp")
    feet("basses_pizz", 52, 66, 0.44, "mp")
    feet("tuba", 52, 66, 0.3)
    hold("violins", 52, top_c, "pp", "mp")
    hold("violas", 52, mid_c, "pp", "mp")
    hold("cellos", 52, low_c, "pp", "mp")
    hold("violins", 60, top_d, "pp", "mp")
    hold("violas", 60, mid_d, "pp", "mp")
    hold("cellos", 60, low_d, "pp", "mp")
    hold("trombone", 52, "g3 | g3 | a3 | g3 | g3 | g3 | a3 | g3", level=0.32)
    hold("horn", 60, mid_d, "pp", "p")
    p(
        "trumpet",
        "r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:4 | r:1 p g4:.5. g4. b4:.5. d5:.7. r:.8",
        52,
        level=0.18,
    )
    p("piano", "mp [c3 g3 c4 e4]!:3 r:1 | r:4", 66, level=0.46)
    s.beat("bass_drum", "x...o...", 52, 14, level=0.17)
    s.beat("snare_tap", "x.ooo.oo", 52, 14, level=0.15)
    s.beat("crash", "x.......", 52, 1, level=0.12)
    s.beat("crash", "x.......", 66, 1, level=0.1)

    # 68-71: it turns the other corner
    p("bassoon_short", "p f2:1. c3. f2. c3. | c3. g2. c3. g2. | > g2. d3. g2. r | pp c3. r:3", 68, level=0.36)
    p("clarinet", "r:4 | r:1 p (e4:.5 g4 > c5:1.4) r:.6 | r:4 | r:4", 68, level=0.26)
    s.beat("bass_drum", "o...o...", 68, 2, level=0.11)
    s.beat("snare_tap", "o...o.oo", 68, 2, level=0.07)

    s.trim |= {"violins": -2, "violas": 0, "cellos": 2, "horn": -3, "trombone": -4, "trumpet": -5, "tuba": -4, "bassoon": -5, "bassoon_short": -7, "clarinet": -5, "violas_pizz": 0, "cellos_pizz": -1, "basses_pizz": -4, "piano": 0}  # fmt: skip
    s.dynamics([(0, 1.1), (4, 1.15), (11, 1.1), (12, 0.88), (19, 0.88), (20, 0.84), (35, 0.78), (36, 1), (51, 0.95), (52, 0.62), (67, 0.64), (68, 1.1), (71, 1.1)])  # fmt: skip
