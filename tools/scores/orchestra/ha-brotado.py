"""Lo, How a Rose E'er Blooming: it has snowed all night, and in the garden of a monastery there is a rose that should not be there. Nobody touches it. Somebody goes to call the others, without running, and they all stand around it with their hoods full of snow.

Who plays, and why. Violins, violas and cellos: the three voices that Michael Praetorius wrote in 1609 under the tune, note for note. Clarinet, horn and bassoon: the same voices, when the others are only looking. Harp: the snow.
Double basses, plucked: the steps that do not run. Piano: everybody, the second time."""

from bt.band import legato

HALL = 2.6
LOUDNESS = -20
ROUND = (36, 2)
WHY = "It is a carol of many verses, and the rose is still there. The four bars after the last note are for the last time only."
CODA = "ours"

# The voices of Praetorius, a tone higher: the first two lines are the same, and then the rest
ALTO = (
    "r:2 ppp < b4:2 | pp b4:1 g4 g4 g4 | f#4:2 > e4 | pp < e4:2 d4:1 d4:1 | p > e4:1.5 b3:.5 d4:2 | d4:1.6 r:2.4",
    "r:3 pp < g4:1 | e4:1 d4 d4 > c#4 | d4:.5 e4 f#4:.6 r:1.4 pp < f#4:1 | a4:1 g4 g4 g4 | p f#4:2 e4 | e4:2 g4:1 e4 | > f#4:1 g4 a4 d4 | d4:{}",
)
TENOR = (
    "r:2 ppp < d4:2 | pp d4:1 b3 c4 b3 | a3:2 > g3 | pp < g3:2 b3:1 d4 | p > c4:1 b3:2 a3:1 | b3:1.6 r:2.4",
    "r:3 pp < d4:1 | c4:1 b3 b3 > a3 | a3:1.6 r:1.4 pp < a3:1 | a3:1 b3 c4 b3 | p a3:2 g#3 | a3:2 d4:1 c4 | > b3:2 a3 | b3:{}",
)
BASS = (
    "r:2 ppp < g3:2 | pp g3:1 g3 c4 g3 | d3:2 > e3 | pp < c3:2 g3:1 f#3 | p > e3:2 d3 | g2:1.6 r:2.4",
    "r:3 pp < g3:1 | a3:1 b3 g3 > a3 | d3:1.6 r:1.4 pp < d3:1 | f#3:1 g3 c3 g3 | p d3:2 e3 | a2:2 b2:1 c3 | > d3:4 | g2:{}",
)


def write(s, _):
    p = s.play

    def voices(a, k, who, level=None, end="1.6 r:2.4"):
        for inst, voice in zip(who, (ALTO, TENOR, BASS)):
            p(inst, legato(voice[k].format(end)), a, **({"level": level} if level else {}))

    bows, winds = ("violins", "violas", "cellos"), ("clarinet", "horn", "bassoon")

    # 0-1: it has snowed all night
    p("harp", "p g3:.5 d4 g4 b4 d5:2 | > d3:.5 a3 d4 f#4!:2.5", 0, level=0.4)

    # 1-18: the first verse
    voices(1, 0, bows)
    voices(6, 0, winds, 0.3)
    voices(11, 1, bows)
    p("harp", "r:3 p d5:1 | r:4 | r:3 d5:1", 11, level=0.24)

    # 18-35: everybody around it
    steps = "r:2 p g2:1. r | g2:1. r c3. g2. | d3:1. r e3. r | c3:1. r g2. f#2. | e2:1. r d2. r | g2:1. r:3"
    voices(18, 0, bows)
    p("basses_pizz", steps, 18, level=0.34)
    p("harp", "r:2 p g3:.5 b3 d4 g4 | b4:1 r c4:.5 e4 g4:1 | d4:.5 f#4 a4:1 e4:.5 g4 b4:1 | c4:.5 e4 g4:1 g3:.5 b3 d4:1 | r:2 d4:.5 f#4 a4:1 | g3:.5 b3 d4:1 r:2", 18, level=0.28)  # fmt: skip
    voices(23, 0, bows)
    voices(23, 0, winds, 0.24)
    p("basses_pizz", steps, 23, level=0.38)
    voices(28, 1, bows, end="3.6 r:.4")
    voices(28, 1, winds, 0.24)
    p("piano", "r:3 p [g2 g3]:1 | [a2 a3]:1 [b2 b3] [g2 g3] [a2 a3] | [d2 d3]!:3 [d2 d3]:1 | [f#2 f#3]:1 [g2 g3] [c3 c4] [g2 g3] | [d2 d3]!:2 [e2 e3]!:2 | [a2 a3]!:2 [b2 b3]:1 [c3 c4] | [d2 d3]!:4 | > [g2 d3 g3]!:3.5 r:.5", 28, level=0.34)  # fmt: skip

    # 36-39: nobody touches it
    p("harp", "p g3:.5 d4 g4 b4 d5:2 | r:4 | > g3:.5 d4 g4 b4 d5:2 | pp [g3 d4 g4]!:3.5 r:.5", 36, level=0.36)
    p("cellos", legato("ppp < g2:4~ | pp g2 | > g2~ | g2:3.4 r:.6"), 36)
    p("violas", legato("ppp < b3:4~ | pp b3 | > b3~ | b3:3.4 r:.6"), 36)

    s.trim |= {"harp": -4, "clarinet": -9, "horn": -4, "bassoon": -7, "violins": -2, "violas": 0, "cellos": 2, "basses_pizz": -4, "piano": -2}  # fmt: skip
    s.dynamics([(0, 1.1), (5, 1), (6, 1.15), (10, 1.15), (11, 0.95), (17, 0.95), (18, 0.84), (22, 0.82), (23, 0.72), (27, 0.7), (28, 0.64), (35, 0.64), (36, 1.1), (39, 1.1)])  # fmt: skip
